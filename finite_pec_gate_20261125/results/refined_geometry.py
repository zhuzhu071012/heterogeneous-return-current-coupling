"""Finite-volume RT0 current basis and conforming thin-wire junction map.

Physical material interfaces use independent half-face fluxes and retain the
resulting surface charge. Only identical-material mesh faces share flux DOFs.
The seam is always split in this prototype so changing labels only changes M.
"""
import itertools
import numpy as np
from materials import server_only
from wire_basis import build_wire_basis

def midpoint_box(lo,hi,subdivisions):
    d=np.asarray(hi)-lo;active=np.flatnonzero(d>0);q=int(subdivisions)
    if q<1:raise ValueError('subdivisions must be >=1')
    axes=[lo[a]+(np.arange(q)+.5)*d[a]/q if d[a]>0 else np.array([lo[a]]) for a in range(3)]
    xyz=np.array(list(itertools.product(*axes)))
    weight=float(np.prod(d[active]))/len(xyz)
    return xyz,weight,d/q

def build_model(config):
    server_only();geo=config['geometry'];mesh=config['mesh'];w=build_wire_basis(**config['wire'])
    if not mesh.get('duplicate_material_interface',True):
        raise ValueError('Use split traces at the true material interface; no forced conduction-current continuity')
    a=np.sqrt(np.pi)*geo['contact_wire_radius_m'];half=a/2
    ex=np.unique(np.round(np.r_[np.linspace(0,geo['length_m'],mesh['nx']+1),geo['interface_x_m'],.02-half,.02+half,.22-half,.22+half],12))
    ey=np.unique(np.round(np.r_[np.linspace(-geo['width_m']/2,geo['width_m']/2,mesh['ny']+1),-.01-half,-.01+half,.01-half,.01+half],12))
    u=np.linspace(0,1,mesh['nz']+1)
    if mesh.get('z_grading','cosine')=='cosine':u=(1-np.cos(np.pi*u))/2
    ez=geo['thickness_m']*(u-1)
    ex=np.unique(np.r_[ex,mesh.get('extra_x_edges_m',[])])
    ey=np.unique(np.r_[ey,mesh.get('extra_y_edges_m',[])])
    ez=np.array(mesh.get('z_edges_m',ez),float)
    assert ex[0]==0 and ex[-1]==geo['length_m'] and ey[0]==-geo['width_m']/2 and ey[-1]==geo['width_m']/2
    assert abs(ez[0]+geo['thickness_m'])<1e-14 and ez[-1]==0 and np.all(np.diff(ez)>0)
    edges=[ex,ey,ez];n=np.array([len(e)-1 for e in edges]);cells=[];cell_ids={}
    for ijk in itertools.product(*(range(int(v)) for v in n)):
        lo=np.array([edges[d][ijk[d]] for d in range(3)]);hi=np.array([edges[d][ijk[d]+1] for d in range(3)])
        cid=len(cells);cell_ids[ijk]=cid
        cells.append(dict(lo=lo,hi=hi,size=hi-lo,volume=float(np.prod(hi-lo)),region=int((lo[0]+hi[0])/2>geo['interface_x_m']),supports=[]))
    faces=[];nf=0
    for axis in range(3):
        dims=n.copy();dims[axis]+=1
        for ijk in itertools.product(*(range(int(v)) for v in dims)):
            lo=np.array([edges[d][ijk[d]] for d in range(3)]);hi=lo.copy()
            for d in range(3):
                if d!=axis:hi[d]=edges[d][ijk[d]+1]
            support=[]
            if ijk[axis]>0:
                kk=list(ijk);kk[axis]-=1;support.append((cell_ids[tuple(kk)],1))
            if ijk[axis]<n[axis]:support.append((cell_ids[ijk],0))
            split=len(support)==2 and cells[support[0][0]]['region']!=cells[support[1][0]]['region']
            ids=[]
            if split:
                for cid,side in support:
                    ids.append(nf);cells[cid]['supports'].append((nf,axis,side));nf+=1
            else:
                ids=[nf]*len(support)
                for cid,side in support:cells[cid]['supports'].append((nf,axis,side))
                nf+=1
            area=float(np.prod((hi-lo)[np.arange(3)!=axis]))
            faces.append(dict(lo=lo,hi=hi,axis=axis,area=area,supports=[(rid,cid,side) for rid,(cid,side) in zip(ids,support)]))
    contacts=[]
    for xyz in w['foot_xyz']:
        found=[(fi,f) for fi,f in enumerate(faces) if f['axis']==2 and len(f['supports'])==1 and abs(f['lo'][2])<1e-14 and np.linalg.norm((f['lo']+f['hi'])/2-xyz)<1e-10]
        if len(found)!=1:raise ValueError('Contact must coincide with a unique finite-area top face')
        fi,face=found[0];contacts.append(dict(face=fi,raw_id=face['supports'][0][0],xyz=xyz,area=face['area']))
    cids=[v['raw_id'] for v in contacts];free=[i for i in range(nf) if i not in cids];nw=w['nb'];nb=nw+len(free)
    B=np.zeros((nf,nb))
    B[free,nw+np.arange(len(free))]=1.
    for g,contact in enumerate(contacts):B[contact['raw_id'],:nw]=w['foot'][g]
    Fx=[w['xyz']];FF=[np.pad(w['F'],((0,0),(0,0),(0,nb-nw)))];Fr=[w['radii']];Fs=[np.zeros_like(w['xyz'])]
    Qx=[w['xyz']];QQ=[np.pad(w['Q'],((0,0),(0,nb-nw)))];Qr=[w['radii']];Qs=[np.zeros_like(w['xyz'])]
    # Geometry tensors produce exact RT0 material mass, independently of field quadrature.
    estimated_bytes=18*nf*nf*8+12*nb*nb*16+(len(cells)*mesh['volume_subdivisions']**3+len(faces)*mesh['face_subdivisions']**2+len(w['xyz']))*nb*8*6
    if nb>config.get('max_unknowns',3000) or estimated_bytes>config.get('max_memory_gib',8.)*2**30:
        raise MemoryError(f'Dense prototype resource guard: {nb} unknowns, rough working estimate {estimated_bytes/2**30:.2f} GiB; use smaller mesh or an explicitly reviewed limit')
    mass=np.zeros((2,3,3,nf,nf))
    for cell in cells:
        lo,hi,size,V=cell['lo'],cell['hi'],cell['size'],cell['volume']
        pts,weight,shape=midpoint_box(lo,hi,mesh['volume_subdivisions']);loc=(pts-lo)/size
        F=np.zeros((len(pts),3,nb));D=np.zeros(nb)
        for rid,axis,side in cell['supports']:
            area=V/size[axis];v=loc[:,axis] if side else 1-loc[:,axis]
            F[:,axis]+=weight*v[:,None]/area*B[rid]
            D+=(1 if side else -1)*B[rid]/V
        Fx.append(pts);FF.append(F);Fr.append(np.zeros(len(pts)));Fs.append(np.tile(shape,(len(pts),1)))
        Qx.append(pts);QQ.append(np.tile(weight*D,(len(pts),1)));Qr.append(np.zeros(len(pts)));Qs.append(np.tile(shape,(len(pts),1)))
        for ra,da,sa in cell['supports']:
            aa=V/size[da]
            for rb,db,sb in cell['supports']:
                ab=V/size[db];moment=V*((1/3 if sa==sb else 1/6) if da==db else 1/4)
                mass[cell['region'],da,db,ra,rb]+=moment/(aa*ab)
    contact_by_face={v['face']:i for i,v in enumerate(contacts)};contact_trace_error=0.;outer_charge_faces=0
    for fi,face in enumerate(faces):
        D=np.zeros(nb)
        for rid,cid,side in face['supports']:D-=(1 if side else -1)*B[rid]/face['area']
        if fi in contact_by_face:
            # The wire-foot endpoint trace is spread over the same contact face.
            g=contact_by_face[fi];D[:nw]+=w['foot'][g]/face['area']
            contact_trace_error=max(contact_trace_error,float(abs(D).max()*face['area']))
        if not np.any(abs(D)>1e-12):continue
        outer_charge_faces+=1;pts,weight,shape=midpoint_box(face['lo'],face['hi'],mesh['face_subdivisions'])
        Qx.append(pts);QQ.append(np.tile(weight*D,(len(pts),1)));Qr.append(np.zeros(len(pts)));Qs.append(np.tile(shape,(len(pts),1)))
    Fxyz=np.vstack(Fx);F=np.concatenate(FF);Qxyz=np.vstack(Qx);Q=np.vstack(QQ)
    keep=np.max(abs(Q),axis=1)>0;Qxyz=Qxyz[keep];Q=Q[keep];qrad=np.concatenate(Qr)[keep];qsh=np.vstack(Qs)[keep]
    net=Q.sum(axis=0);moment=Qxyz.T@Q+F.sum(axis=0)
    # Exact basis continuity identities up to controllable line quadrature error.
    charge_error=float(np.linalg.norm(net)/max(np.linalg.norm(Q,ord=1),1e-30))
    moment_error=float(np.linalg.norm(moment)/max(np.linalg.norm(F.sum(axis=0)),1e-30))
    raw_faces=[]
    for face in faces:
        for rid,cid,side in face['supports']:
            if not any(v['raw_id']==rid for v in raw_faces):raw_faces.append(dict(raw_id=rid,axis=face['axis'],center_m=((face['lo']+face['hi'])/2).tolist(),area_m2=face['area']))
    raw_faces.sort(key=lambda v:v['raw_id'])
    return dict(nb=nb,nw=nw,plate_faces=nf,plate_map=B,wire_foot=w['foot'],contact_raw=np.array(cids),mass_geometry=mass,cells=cells,
                Fxyz=Fxyz,F=F,Fradii=np.concatenate(Fr),Fshapes=np.vstack(Fs),Qxyz=Qxyz,Q=Q,Qradii=qrad,Qshapes=qsh,
                metadata=dict(unknowns=nb,wire_unknowns=nw,independent_plate_unknowns=len(free),raw_plate_faces=nf,cells=len(cells),current_quadrature_points=len(Fxyz),charge_quadrature_points=len(Qxyz),
                    grid_edges_m=[v.tolist() for v in edges],cell_centers_m=[((v['lo']+v['hi'])/2).tolist() for v in cells],raw_face_metadata=raw_faces,estimated_dense_memory_gib=estimated_bytes/2**30,
                    contact_trace_relative=contact_trace_error,net_divergence_relative=charge_error,divergence_first_moment_relative=moment_error,
                    contacts=[dict(xyz_m=v['xyz'].tolist(),area_m2=v['area'],equivalent_radius_m=float(np.sqrt(v['area']/np.pi))) for v in contacts],
                    contact_model='thin-wire trace averaged over equal-area square pi*r^2; not an exact resolved circular wire-cylinder/plate junction',
                    approximation='RT0 volume basis; independent half traces at true seam; composite midpoint field quadrature, analytic constitutive mass; no PEC image/MTL port increment'))
