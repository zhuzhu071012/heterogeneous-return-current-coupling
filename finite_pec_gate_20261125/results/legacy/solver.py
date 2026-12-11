"""Material/current co-solve with physical loads; optional same-system Schur."""
import numpy as np
import math
from scipy import linalg
from materials import material_matrix,server_only

def _two_product(a,b):
    """Dekker error-free product for finite, nonoverflowing float64 inputs."""
    p=a*b;split=134217729.
    ca=split*a;ah=ca-(ca-a);al=a-ah;cb=split*b;bh=cb-(cb-b);bl=b-bh
    err=((ah*bh-p)+ah*bl+al*bh)+al*bl
    return p,err

def accurate_residual(A,X,B):
    """Compensated complex B-A@X; no change to the matrix or physics.

    Windows NumPy longdouble may equal double. Error-free products plus fsum
    provide an accurate residual without relying on extended-precision BLAS.
    """
    server_only();vector=X.ndim==1
    if vector:X=X[:,None];B=B[:,None]
    out=np.empty(B.shape,complex)
    for i in range(len(A)):
        ar=A[i].real[:,None];ai=A[i].imag[:,None];xr=X.real;xi=X.imag
        rr,rrl=_two_product(ar,xr);ii,iil=_two_product(ai,xi)
        ri,ril=_two_product(ar,xi);ir,irl=_two_product(ai,xr)
        for j in range(X.shape[1]):
            re=math.fsum([float(B[i,j].real),*list(-rr[:,j]),*list(ii[:,j]),*list(-rrl[:,j]),*list(iil[:,j])])
            im=math.fsum([float(B[i,j].imag),*list(-ri[:,j]),*list(-ir[:,j]),*list(-ril[:,j]),*list(-irl[:,j])])
            out[i,j]=complex(re,im)
    return out[:,0] if vector else out

def scaled_solve(A,b):
    server_only();A=np.asarray(A,complex);b=np.asarray(b,complex)
    r=np.maximum(abs(A).max(axis=1),1e-300);ar=A/r[:,None];s=np.maximum(abs(ar).max(axis=0),1e-300)
    rhs=b/r[:,None] if b.ndim==2 else b/r;lu=linalg.lu_factor(ar/s[None,:])
    y=linalg.lu_solve(lu,rhs);x=y/s[:,None] if b.ndim==2 else y/s
    bn=max(linalg.norm(b),1e-300)
    for iteration in range(6):
        residual=accurate_residual(A,x,b)
        correction_rhs=residual/r[:,None] if b.ndim==2 else residual/r
        dy=linalg.lu_solve(lu,correction_rhs);dx=dy/s[:,None] if b.ndim==2 else dy/s
        x+=dx
        if linalg.norm(dx)<1e-13*max(linalg.norm(x),1e-300):break
    residual=accurate_residual(A,x,b)
    return x,float(linalg.norm(residual)/bn)

def solve_loaded(model,K,rad,kind,f,materials,schur_check=False):
    server_only();nb=model['nb'];nw=model['nw'];M=material_matrix(model,kind,f,materials);A=K+M
    P=np.zeros((nb,8));P[:8]=np.eye(8);loaded=A+50*(P@P.T)
    C,res=scaled_solve(loaded,P);Y=P.T@C;S=np.eye(8)-100*Y
    checks=dict(residual=res,reciprocity_relative=float(linalg.norm(A-A.T)/max(linalg.norm(A),1e-300)),
                max_S_singular=float(linalg.svdvals(S)[0]),material_min_Hermitian_eigenvalue=float(linalg.eigvalsh((M+M.conj().T)/2).min()))
    if schur_check:
        T,_=scaled_solve(A[nw:,nw:],A[nw:,:nw]);effective=accurate_residual(A[:nw,nw:],T,A[:nw,:nw])
        pw=P[:nw];W,_=scaled_solve(effective+50*pw@pw.T,pw);replay=np.vstack((W,-T@W))
        checks['full_vs_same_system_Schur_relative']=float(linalg.norm(C-replay)/linalg.norm(C))
    out=[];states={}
    for mode in ('DM','CM'):
        e=np.zeros(8);e[:2]=[-.5,.5] if mode=='DM' else [.5,.5]
        coeff=C@e;i=P.T@coeff;v=e-50*i;den=v[1]-v[0] if mode=='DM' else (v[0]+v[1])/2
        values=dict(drive_d=v[1]-v[0],drive_c=(v[0]+v[1])/2)
        for name,a in [('NEXT',4),('FEXT',6),('through',2)]:values.update({name+'_c':(v[a]+v[a+1])/(2*den),name+'_d':(v[a+1]-v[a])/den})
        values.update({f'port{k+1}':z for k,z in enumerate(v)})
        row=dict(method='Coupled-wire-volume-prototype',kind=kind,mode=mode,f_Hz=float(f))
        for name,z in values.items():row[name+'_real']=float(z.real);row[name+'_imag']=float(z.imag)
        psrc=float(.5*np.real(np.vdot(e,i)));pload=float(.5*50*np.vdot(i,i).real)
        prad=float(.5*np.vdot(coeff,rad@coeff).real);pmat=float(.5*np.vdot(coeff,M@coeff).real)
        row.update(source_power_W=psrc,load_power_W=pload,radiated_power_W=prad,material_power_W=pmat,
                   power_balance_relative=abs(psrc-pload-prad-pmat)/max(abs(psrc),1e-300))
        plate=model['plate_map']@coeff;foot=model['wire_foot']@coeff[:nw]
        row['junction_flux_relative']=float(np.linalg.norm(plate[model['contact_raw']]-foot)/max(np.linalg.norm(foot),1e-300))
        current=[];charge=[]
        for cell in model['cells']:
            jj=np.zeros(3,complex);div=0j;V=cell['volume']
            for rid,axis,side in cell['supports']:
                jj[axis]+=plate[rid]*cell['size'][axis]/(2*V)
                div+=(1 if side else -1)*plate[rid]/V
            current.append(jj);charge.append(-div/(1j*2*np.pi*f))
        out.append(row);states[mode]=dict(coefficients=coeff,plate_face_flux_A=plate,wire_foot_current_A=foot,port_current_A=i,port_voltage_V=v,
                                        plate_cell_center_J_A_m2=np.array(current),plate_cell_charge_density_C_m3=np.array(charge))
    return out,checks,states,dict(A=A,M=M,loaded=loaded,S=S)
