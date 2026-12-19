"""Mesh, port, and magnetic-energy controls, evaluated without editing the archived solver."""
from test_discretization import r, np, HERE, csv, z, ref, data, db
from functools import partial
def energy(m):
    f=100e6
    cm=m.solve('edge2',f,extract_currents=True)['CM']
    j=cm['currents']['Jy_nodes']
    i=(-j*m.dx_eff[:,None]).ravel()
    den=abs(cm['vals']['drive_c']/cm['vals']['Zin'])**2
    b=(np.arange(len(i))//(m.ng-1))<=m.idx_seam_L
    for tag,mat in [('diag',np.diag(np.diag(m.Ly))),('same bank',m.Ly*(b[None,:]==b[:,None])),('full',m.Ly)]:
        print(tag,'nH at fixed full-model i',np.vdot(i,mat@i).real*1e9/den)
    for tag in ['full','diagLy']:
        q=r.UnifiedSingleSeamModel(shared_Ly=m.Ly,mode_trans=tag)
        v=q.solve('edge2',f)['CM']['vals']
        print(tag,'X_in and NEXT dB',v['Zin'].imag,db(v['NEXT_c']))
    orig=r.build_section_lc
    try:
        for dist in [1,100,1e5]:
            r.build_section_lc=partial(orig,dummy_z=-dist)
            n=r.UnifiedSingleSeamModel(shared_Ly=m.Ly)
            a=n.solve('edge2',300e6,extract_currents=True)['CM']['vals']
            print('reference z =',-dist,'m',db(a['NEXT_c']),np.angle(a['NEXT_c'],deg=True))
    finally:
        r.build_section_lc=orig

def test(m,name):
    ix=m.bridge_indices('edge2')
    print(name, 'ng, M, min mm, bridge edges mm, termination width mm',m.ng,m.n_nodes,min(m.strip_w)*1e3,
          np.round(m.strip_edges[np.r_[min(ix),max(ix[ix<m.ng//2])+1,min(ix[ix>=m.ng//2]),max(ix)+1]]*1e3,4),
          np.round(sum(m.strip_w[m.contact_strips[0]])*1e3,4),flush=True)
    for i in data('dg_1p5mm_nonunif_responses.csv'):
        case=i['case']
        f=float(i['f_Hz'])
        a,b=[r.SIG_AL if s=='A' else r.SIG_CF for s in case[:2]]
        v=m.solve(i['seam'],f,sig_L_xy=(a,a),sig_R_xy=(b,b))['CM']['vals']
        if name=='archive_graded':
            assert np.isclose(v['NEXT_c'],z(i,'NEXT_c'),rtol=1e-6,atol=1e-10)
        out=dict(test=name,case=case,f_MHz=f/1e6)
        for p in ['NEXT','FEXT']:
            ratio=v[p+'_c']/z(ref[case,f],p+'_c')
            out.update({p+'_dB':db(v[p+'_c']),p+'_deg':np.angle(v[p+'_c'],deg=True),
                        p+'_vs_M1_dB':db(ratio),p+'_vs_M1_deg':np.angle(ratio,deg=True)})
        rows.append(out)
        m._ytrans_cache.clear()
    with (HERE/'grid_controls.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for case in ['all','AC_edge2','AC_center1']:
        sel=[d for d in rows if d['test']==name and (case=='all' or d['case']==case)]
        print(name,case,len(sel),'mean NEXT abs dB, deg',*[np.mean([abs(y['NEXT_vs_M1_'+u]) for y in sel]) for u in ['dB','deg']],flush=True)

if __name__=='__main__':
    rows=[]
    base=r.UnifiedSingleSeamModel()
    energy(base)
    test(base,'primary')
    e=r.build_nonunif64_edges()
    test(r.UnifiedSingleSeamModel(strip_edges=e,n_sub_half=10),'archive_graded')
    e2=np.sort(np.r_[e,-.0425,-.0375,.0375,.0425])
    m=r.UnifiedSingleSeamModel(strip_edges=e2,n_sub_half=8)
    test(m,'64_two_strips')
    for k,y in enumerate([-.01,.01]):
        m.contact_strips[k]=np.where(abs(m.strip_y-y)<.0025)[0]
        assert np.isclose(m.strip_w[m.contact_strips[k]].sum(),.005)
    test(m,'64_fixed_width')
