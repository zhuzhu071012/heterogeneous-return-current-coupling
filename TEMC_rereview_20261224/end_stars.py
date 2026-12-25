"""Double-seam sign check retaining both 1-milliohm end-star ties."""
from paired_control import rec,CausalMultiSeamModel,sys,db,ph,save,data,np
def tied(mod,f):
    t={}
    def capture(frame,event,arg):
        if event=='return' and frame.f_code is mod.solve.__func__.__code__:
            for key in ['Y_glob','g_ids','port_meta','Y_arm','e','rhs','mode','R_load']:t[key]=frame.f_locals[key]
    old=sys.getprofile()
    try:
        sys.setprofile(capture)
        normal=mod.solve(float(f))['CM']['vals']['NEXT_c']
    finally:sys.setprofile(old)
    assert t['mode']=='CM'
    Y=t['Y_glob'].copy()
    def solve():
        s=np.sqrt(abs(Y.diagonal()))
        v=np.linalg.solve(Y/s[:,None]/s[None,:],t['rhs']/s)/s
        e=t['e']
        vp=e-t['R_load']*np.array([(e[p]+v[n]-v[w])*t['Y_arm'] for p,n,w in t['port_meta']])
        return (vp[4]+vp[5])/(vp[0]+vp[1])
    assert abs(solve()/normal-1)<1e-6
    for m in [0,mod.n_nodes-1]:
        g=t['g_ids'](m)
        Y[np.ix_(g,g)]+=(np.eye(mod.ng)-np.ones((mod.ng,mod.ng))/mod.ng)/.001
    return normal,solve()
def main():
    A=rec.SIG_AL;C=rec.SIG_CF
    z=data('feko_1p5mm_responses_dense')
    z.update(data('feko_1p5mm_causal_m4_sp'))
    z.update(data('dg_1p5mm_causal_m2m4'))
    freq=[10,30,60,100,150,200,250,300]
    results=[]
    for typ,c in [('edge2','ACA_double_edge2'),('inner2','ACA_double_shift2')]:
        mod=CausalMultiSeamModel([(.079,.081,'edge2',A),(.159,.161,typ,A)],[(A,A),(C,C),(A,A)],ng=48,target_dx=.014,include_transverse=True)
        res=[]
        for h in freq:
            f=h*1e6
            a,b=tied(mod,f)
            assert abs(a/z[c,'TC_DG_MTL',f][0]-1)<1e-6
            res.append([z[c,'FEKO_SK',f][0],z[c,'Legacy_DG',f][0],a,b])
        results.append(res)
    v=np.array(results)
    changes=db(v[1]/v[0])
    rows=[]
    for i,h in enumerate(freq):
        rows.append([h,*changes[i],*db(v[:,i,3]/v[:,i,2]),*ph(v[:,i,3]/v[:,i,2])])
    save('end_stars.csv','MHz delta_FEKO_dB delta_Seg_dB delta_Full_dB delta_Full_stars_dB end_effect_M2_dB end_effect_M4_dB end_effect_M2_deg end_effect_M4_deg',rows)
    print(np.round(changes,6))
    print('peak on delta, on magnitude and phase',abs(changes[:,2]-changes[:,3]).max(),abs(db(v[:,:,3]/v[:,:,2])).max(),abs(ph(v[:,:,3]/v[:,:,2])).max())
if __name__=='__main__':main()

