"""Diagnostic of Eq. (18), from the existing MTL solution. Does not re-solve an alternative projection."""
from paired_control import np,rec,db,ph,save,sys
from scipy.linalg import expm
from numpy.polynomial.legendre import leggauss
def diagnostic(mod,typ,f):
    trace={}
    def capture(frame,event,arg):
        if event=='return' and frame.f_code is mod.solve.__func__.__code__:
            for k in ('V','span_records','Zs_Lx','Zs_Rx','g_ids'):
                trace[k]=frame.f_locals[k]
    old=sys.getprofile()
    try:
        sys.setprofile(capture)
        val=mod.solve(typ,f)['CM']['vals']['NEXT_c']
    finally:
        sys.setprofile(old)
    v=trace['V']
    G=mod.ng
    v0=np.array([v[trace['g_ids'](m)] for m in range(mod.n_nodes)])
    avg=np.zeros_like(v0)
    length=np.zeros(mod.n_nodes)
    xg,wg=leggauss(3)
    worst=0.
    jw=2j*np.pi*f
    for m,kind,indices,ids,T in trace['span_records']:
        if kind=='bridge':continue
        Z,C=(jw*mod.L_all,mod.C_all) if kind=='all' else (jw*mod.L_gnd,mod.C_gnd)
        Z[-G:,-G:]+=np.diag(trace['Zs_Lx' if m<mod.idx_seam_L else 'Zs_Rx']/mod.strip_w)
        n=len(Z)
        O=np.zeros_like(Z)
        B=np.block([[O,-Z],[-jw*C,O]])
        x=np.r_[v[ids[:n]],(T@v[ids])[:n]]
        def at(u):return (expm(B*u)@x)[:n]
        l=mod.x_nodes[m+1]-mod.x_nodes[m]
        worst=max(worst,np.linalg.norm(at(l)-v[ids[n:]]))
        for a in [0,1]:
            avg[m+a]+=sum(w*at(l*(s+1+2*a)/4)[-G:] for s,w in zip(xg,wg))*l/4
            length[m+a]+=l/2
    assert worst<1e-8 and np.allclose(length,mod.dx_eff,rtol=1e-10,atol=1e-13)
    q=np.diff(v0,axis=1)
    r=q-np.diff(avg/length[:,None],axis=1)
    def rel(rows):return np.linalg.norm(r[rows])/np.linalg.norm(q[rows])
    return val,rel(slice(None)),rel([mod.idx_seam_L,mod.idx_seam_R]),worst
def main():
    rows=[];taps=[];red=[]
    for n in [8,16]:
        mod=rec.UnifiedSingleSeamModel(ng=48,n_sub_half=n)
        for c,typ in [('S1','edge2'),('S2','center1')]:
            for h in [10,100,300]:
                f=h*1e6
                v,a,b,err=diagnostic(mod,typ,f)
                rows.append([c,mod.n_nodes,h,100*a,100*b,err,db(v),ph(v)])
                print(rows[-1],flush=True)
                if n==8:
                    orig=mod.contact_strips
                    mod.contact_strips={i:np.argsort(abs(mod.strip_y-y))[:4] for i,y in enumerate([-.01,.01])}
                    w=mod.solve(typ,f)['CM']['vals']['NEXT_c']
                    mod.contact_strips=orig
                    taps.append([c,h,db(w/v),ph(w/v)])
        if n==8:
            for h in [.3,1,3,10,30,60,100,150,200,250,300]:
                def nxt(**kw):return mod.solve('edge2',h*1e6,**kw)['CM']['vals']['NEXT_c']
                base=nxt()
                sheet=nxt(sig_B=rec.SIG_RC500)
                lump=nxt(Zc_extra_per_fastener=.5)
                red.append([h,db(sheet/base),db(lump/base),db(sheet/lump),ph(sheet/lump)])
    save('projection.csv','case M MHz L2_all_percent L2_banks_percent max_endpoint_abs_norm_V CM_NEXT_dB CM_NEXT_deg',rows)
    save('tap.csv','case MHz tap10_vs_5_dB tap10_vs_5_deg',taps)
    save('contact.csv','MHz sheetVsAl_dB lumpVsAl_dB sheetVsLump_dB sheetVsLump_deg',red)
    print('tap',np.max(abs(np.array([r[2:] for r in taps])),axis=0),'sheet',red[0],np.max(abs(np.array(red)[:,3:]),axis=0))
if __name__=='__main__':main()

