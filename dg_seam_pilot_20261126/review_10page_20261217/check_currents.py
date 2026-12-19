"""100 MHz bridge currents and loaded CM voltages from LZ output vs saved curves."""
from test_discretization import C, HERE, ref, z, db, csv, np, r, centroid_L, CausalMultiSeamModel
from analyze_golden_ld50 import parse_feko_ld50_out
defs={
    'AC_continuous':[],
    'AC_edge2':[(120,-40),(120,40)],
    'AC_asym3':[(120,-45),(120,10),(120,45)],
    'ACA_double_stagger':[(80,-40),(80,40),(160,0)],
    'ACA_double_edge2':[(80,-40),(80,40),(160,-40),(160,40)],
    'ACA_double_shift2':[(80,-40),(80,40),(160,-10),(160,10)]}
ans={}
a=r.UnifiedSingleSeamModel(mode_trans='noLy')
a.mode_trans='full'
a.Ly=centroid_L(a,[a.idx_seam_L])
for case,tag in [('AC_edge2','edge2'),('AC_asym3','asym3')]:
    ans[case]=a.solve(tag,100e6,extract_currents=True)['CM']['currents']
al=(r.SIG_AL,)*2
cf=(r.SIG_CF,)*2
m=CausalMultiSeamModel([(0.079,0.081,'edge2',r.SIG_AL),(0.159,0.161,'center1',r.SIG_AL)],[al,cf,al],include_transverse=False)
m.include_transverse=True
m.Ly=centroid_L(m,m.seam_left_indices)
for case,tag in [('ACA_double_stagger','center1'),('ACA_double_edge2','edge2'),('ACA_double_shift2','inner2')]:
    m.seams[-1]=(*m.seams[-1][:2],tag,r.SIG_AL)
    m._seam_map[m.seam_left_indices[-1]]=m.seams[-1]
    ans[case]=m.solve(100e6,extract_currents=True)['CM']['current_map']
rows=[]
for case,bridges in defs.items():
    pre=case+'_100M_'
    raw=parse_feko_ld50_out(C/(pre+'LD50.out'))
    ip=raw['load_I']
    assert len(ip)==8 and np.allclose(raw['load_Z'],50)
    v=np.r_[.5,.5,np.zeros(6)]-50*ip
    ne,fe=sum(v[4:6])/sum(v[:2]),sum(v[6:])/sum(v[:2])
    zin=.5*sum(v[:2])/sum(ip[:2])
    ratios=np.array([ne,fe,zin])/[z(ref[case,1e8],key) for key in ('NEXT_c','FEXT_c','Zin')]
    print(case,'LZ-vs-SP abs maxima dB and deg',max(abs(db(ratios))),max(abs(np.angle(ratios,deg=True))))
    if not bridges:
        continue
    fname=('current_maps' if case.startswith('AC_') else 'e6_current_maps' if 'stagger' in case else 'causal_m2m4_cur')
    tc=np.load(C/('dg_1p5mm_'+fname+'.npz'))
    for x,y in bridges:
        sel=(abs(raw['tri_x']*1e3-x)<1)&(abs(raw['tri_y']*1e3-y)<2.5)
        assert sel.sum()==8
        # 2 x 2 equal rectangular cells with two equal triangles each.
        fk=raw['tri_Jx'][sel].mean()*.005
        row=dict(case=case,x_mm=x,y_mm=y,FEKO_mA=abs(fk)*1e3)
        for label,d in [('original',{k:tc[pre+k] for k in ['x_mid','strip_y','Jx']}),('centroid',ans[case])]:
            ix=np.argmin(abs(d['x_mid']*1e3-x))
            sel=abs(d['strip_y']*1e3-y)<2.5
            assert sel.sum()==2
            q=d['Jx'][ix,sel].sum()*.0025
            row[label+'_mA']=abs(q)*1e3
            row[label+'_phase_error_deg']=np.angle(q/fk,deg=True)
            row[label+'_complex_error_pct']=100*abs(q/fk-1)
        rows.append(row)
with (HERE/'bridge_currents.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
