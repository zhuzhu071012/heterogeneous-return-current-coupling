"""Postprocess native fields and frozen-model ablations. No EM solves or fitting."""
from pathlib import Path
import csv,json,re,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
P=Path(__file__).resolve().parent;R=P/'results';F=P/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-16))
def phase(a):
    x=np.angle(a,deg=True);x[np.flatnonzero(abs(np.diff(x))>180)+1]=np.nan;return x
def finish(fig,name):
    for ext in ('png','pdf'):fig.savefig(F/(name+'.'+ext),bbox_inches='tight')
    plt.close(fig)
def table(text,marker,count,columns):
    lines=text.splitlines();start=next(i for i,l in enumerate(lines) if marker in l);rows=[]
    for line in lines[start+1:]:
        a=line.split()
        if len(a)==columns and a[0].isdigit():rows.append([float(x.replace('D','E')) for x in a])
        if len(rows)==count:break
    assert len(rows)==count,(marker,len(rows),count)
    a=np.array(rows);assert np.array_equal(a[:,0],np.arange(1,count+1));return a
def geometry(pre):
    points={};segments=[];label=None;radius=None
    for line in pre.splitlines():
        a=[x.strip() for x in line.split(':')]
        if a[0]=='DP':points[a[1]]=np.array(list(map(float,a[-3:])))
        elif a[0]=='IP':radius=float(a[-3])
        elif a[0]=='LA':label=int(a[1])
        elif a[0]=='BL':segments.append((points[a[1]],points[a[2]],label,radius))
    aa=np.array([s[0] for s in segments]);bb=np.array([s[1] for s in segments]);labels=np.array([s[2] for s in segments]);length=np.linalg.norm(bb-aa,axis=1)
    return aa,bb,labels,length
def plate():
    x=np.round(np.linspace(0,.24,61),12);y=np.round(np.linspace(-.06,.06,61),12);pts=np.array([(a,b) for a in x for b in y]);tri=[]
    for i in range(60):
        for j in range(60):
            a=i*61+j;b=(i+1)*61+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);vv=pts[tri];area=abs((vv[:,1,0]-vv[:,0,0])*(vv[:,2,1]-vv[:,0,1])-(vv[:,1,1]-vv[:,0,1])*(vv[:,2,0]-vv[:,0,0]))/2
    return pts,tri,vv,area
def main():
    manifest=json.loads((R/'manifest.json').read_text())
    for name,h in manifest.items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==h,name
    jobs=json.loads((R/'field_results.json').read_text());responses=pd.read_csv(R/'field_responses.csv');base=pd.read_csv(R/'baseline/feko_responses.csv');base=base[(base.kind=='AA')&(base.variant=='M2')]
    pts,tri,pv,area=plate();centres=pv.mean(axis=1);tmesh=mtri.Triangulation(pts[:,0]*1000,pts[:,1]*1000,tri)
    charge=[];profiles=[];surface=[];power=[];data_checks=[];maps={};cuts=[];replay=[]
    for job in jobs:
        name=job['name'];stem=R/'field'/name;text=stem.with_suffix('.out').read_text(errors='replace');f=job['f_Hz'];omega=2*np.pi*f
        aa,bb,labels,length=geometry(stem.with_suffix('.pre').read_text());n=len(labels)
        assert n==(292 if job['ground_segments']==3 else 304)
        iw=table(text,'VALUES OF THE CURRENT IN THE SEGMENTS in A',n,10)
        jt=table(text,'VALUES OF THE CURRENT DENSITY VECTOR ON TRIANGLES',7200,13)
        # The ASCII .out coordinates have six significant digits (up to 0.5 um
        # rounding here); geometry and all metrics use the full-precision PRE.
        assert np.max(abs((aa+bb)/2-iw[:,1:4]))<6e-7
        assert np.max(abs(centres-jt[:,1:3]))<6e-7
        wd=pd.read_csv(Path(str(stem)+'_wire_full.csv'));sd=pd.read_csv(Path(str(stem)+'_surface_full.csv'))
        assert np.array_equal(wd.mesh_index.to_numpy(),np.repeat(np.arange(1,n+1),2))
        assert np.array_equal(sd.mesh_index.to_numpy(),np.repeat(np.arange(1,7201),3))
        ic=(wd.current_real_A.to_numpy()+1j*wd.current_imag_A.to_numpy()).reshape(n,2)
        lam=(wd.charge_real_C_m.to_numpy()+1j*wd.charge_imag_C_m.to_numpy()).reshape(n,2)
        q=lam.mean(axis=1)*length
        continuity=ic[:,1]-ic[:,0]+1j*omega*q
        continuity_rel=float(np.linalg.norm(continuity)/max(np.linalg.norm(ic[:,1]-ic[:,0]),1e-30))
        assert continuity_rel<1e-8,continuity_rel
        dirs=(bb-aa)/length[:,None];ivector=iw[:,[4,6,8]]*np.exp(1j*np.deg2rad(iw[:,[5,7,9]]));native_i=np.sum(ivector*dirs,axis=1)
        native_i_relative=float(np.linalg.norm(ic.mean(axis=1)-native_i)/np.linalg.norm(native_i));assert native_i_relative<.001
        jx=(sd.Jx_real_A_m.to_numpy()+1j*sd.Jx_imag_A_m.to_numpy()).reshape(7200,3);jy=(sd.Jy_real_A_m.to_numpy()+1j*sd.Jy_imag_A_m.to_numpy()).reshape(7200,3)
        sigma=(sd.charge_real_C_m2.to_numpy()+1j*sd.charge_imag_C_m2.to_numpy()).reshape(7200,3)
        qboard=sigma.mean(axis=1)*area
        total_q=float(abs(q.sum()+qboard.sum())/max(np.sum(abs(q))+np.sum(abs(qboard)),1e-30))
        # POSTFEKO may cyclically reorder a triangle's vertices relative to the
        # input CFM. Means, integrated charge and the symmetric triangle mass
        # formula below are permutation-invariant; do not assign vertex values
        # to CFM coordinates or infer an exact edge/line current from them.
        native_jx=jt[:,4]*np.exp(1j*np.deg2rad(jt[:,5]));native_jy=jt[:,6]*np.exp(1j*np.deg2rad(jt[:,7]))
        centroid_relative=float(np.linalg.norm(np.r_[jx.mean(axis=1)-native_jx,jy.mean(axis=1)-native_jy])/np.linalg.norm(np.r_[native_jx,native_jy]))
        # A wire/triangle junction has strongly non-affine currents near the
        # contact. Averaging PF vertex values does NOT yield its centre value.
        # Use the explicitly reported native centre fields and centroid-area
        # quadrature; retain several contact exclusion radii for robustness.
        loads=sorted(csv.DictReader(Path(str(stem)+'_loads.csv').open()),key=lambda r:int(re.search(r'\d+$',r['label']).group()))
        il=np.array([complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in loads]);src=np.r_[.5,.5,np.zeros(6)];vp=src-50*il;Idrive=il[0]+il[1]
        for b in range(12):
            labs=(labels==b+1)|(labels==901+b) if b<8 else labels==700+b-8
            assert sum(labs)==(3 if b<8 else job['ground_segments'])
            Q=q[labs].sum();I=np.sum(ic.mean(axis=1)[labs]*length[labs])/sum(length[labs]);chargeI=1j*omega*Q
            charge.append(dict(name=name,index=job['index'],f_Hz=f,ground_segments=job['ground_segments'],branch=b,kind='arm' if b<8 else 'ground',Q_real_C=Q.real,Q_imag_C=Q.imag,Q_abs_C=abs(Q),displacement_abs_A=abs(chargeI),displacement_unsigned_A=omega*np.sum(abs(q[labs])),Imean_real_A=I.real,Imean_imag_A=I.imag,Imean_abs_A=abs(I),charge_current_over_branch_current=float(abs(chargeI)/max(abs(I),1e-30)),charge_current_over_drive_current=float(abs(chargeI)/max(abs(Idrive),1e-30)),centre_current_spread_relative=float(abs(ic.mean(axis=1)[labs][-1]-ic.mean(axis=1)[labs][0])/max(abs(ic.mean(axis=1)[labs]).max(),1e-30))))
            if b>=8:
                for k in np.flatnonzero(labs):profiles.append(dict(name=name,index=job['index'],f_Hz=f,ground_segments=job['ground_segments'],branch=b,z_mm=float(((aa[k]+bb[k])/2)[2]*1000),current_real_A=float(ic.mean(axis=1)[k].real),current_imag_A=float(ic.mean(axis=1)[k].imag),current_abs_A=float(abs(ic.mean(axis=1)[k]))))
        ex=area*abs(native_jx)**2;ey=area*abs(native_jy)**2
        rho=np.min(np.linalg.norm(centres[:,None,:]-np.array([[x,y] for x in (.02,.22) for y in (-.01,.01)])[None,:,:],axis=2),axis=1)
        for hole in (0.,.002,.004,.008):
            allowed=rho>=hole
            for region,mask in [('all',np.ones(7200,dtype=bool)),('central_40_to_200mm',(centres[:,0]>=.04)&(centres[:,0]<=.2)),('end_regions',(centres[:,0]<.04)|(centres[:,0]>.2))]:
                mm=allowed&mask;surface.append(dict(name=name,index=job['index'],f_Hz=f,ground_segments=job['ground_segments'],region=region,excluded_contact_radius_mm=hole*1000,transverse_spatial_L2_fraction=float(np.sqrt(ey[mm].sum()/max((ex[mm]+ey[mm]).sum(),1e-30))),transverse_L2_squared=float(ey[mm].sum()),longitudinal_L2_squared=float(ex[mm].sum())))
        # Area-averaged transverse current in a fixed |y|<2 mm strip. This
        # deliberately avoids unverified triangle-vertex coordinate ordering.
        line=[]
        for cell in range(60):
            mm=(centres[:,0]>=cell*.004)&(centres[:,0]<(cell+1)*.004)&(abs(centres[:,1])<.002)
            assert sum(mm)==4
            val=np.sum(native_jy[mm]*area[mm])/area[mm].sum();line.append(((cell+.5)*.004,val))
        assert len(line)==60
        for x,j in line:cuts.append(dict(name=name,index=job['index'],f_Hz=f,ground_segments=job['ground_segments'],x_mm=x*1000,Jy_real_A_m=j.real,Jy_imag_A_m=j.imag,Jy_abs_A_m=abs(j),normalized_Jy_abs_per_m=abs(j)/abs(Idrive),strip_half_width_mm=2.))
        ps=.5*np.real(np.sum(src*np.conj(il)));pl=.5*50*np.sum(abs(il)**2);pm=float(re.search(r'Total loss in triangles:\s*([\d.E+\-]+)',text).group(1));pr=ps-pl-pm
        eff=float(re.search(r'Efficiency of the antenna:\s*([\d.E+\-]+)',text).group(1))
        power.append(dict(name=name,index=job['index'],f_Hz=f,ground_segments=job['ground_segments'],source_supplied_W=ps,all_port_resistors_W=pl,plate_ohmic_W=pm,radiated_power_balance_W=pr,available_source_W=.00125,radiated_over_available=float(pr/.00125),ohmic_over_available=float(pm/.00125),native_efficiency_percent=eff,native_efficiency_radiation_W=ps*eff/100))
        if job['ground_segments']==3:
            row=responses[responses.name==name].iloc[0];ref=base[(base['mode']=='CM')&(base['index']==job['index'])].iloc[0]
            for channel in ('drive_c','NEXT_c','FEXT_c'):
                a=complex(row[channel+'_real'],row[channel+'_imag']);b=complex(ref[channel+'_real'],ref[channel+'_imag']);replay.append(dict(name=name,channel=channel,absolute_difference=abs(a-b)))
            maps[job['index']]=dict(Jx=native_jx,Jy=native_jy,sigma=sigma.mean(axis=1),Idrive=Idrive)
        data_checks.append(dict(name=name,wire_continuity_relative=continuity_rel,wire_current_native_roundoff_relative=native_i_relative,PF_vertex_mean_vs_native_centre_relative=centroid_relative,global_charge_balance_relative=total_q,triangle_vertex_coordinate_order_assumed=False,surface_metric_source='native centre values, centroid-area quadrature'))
    for name,data in [('endpoint_charge.csv',charge),('ground_current_profiles.csv',profiles),('surface_current_metrics.csv',surface),('midplane_band_transverse_current.csv',cuts),('power_split.csv',power),('dataset_checks.csv',data_checks),('direct_vs_frozen.csv',replay)]:pd.DataFrame(data).to_csv(P/name,index=False)
    ch=pd.DataFrame(charge);mesh=[]
    for i in (26,82):
        coarse=ch[(ch['index']==i)&(ch.ground_segments==3)];fine=ch[(ch['index']==i)&(ch.ground_segments==6)]
        for b in range(8,12):
            a=coarse[coarse.branch==b].iloc[0];bb=fine[fine.branch==b].iloc[0];qa=complex(a.Q_real_C,a.Q_imag_C);qb=complex(bb.Q_real_C,bb.Q_imag_C)
            mesh.append(dict(index=i,branch=b,quantity='total_ground_wire_charge',relative_difference=float(abs(qa-qb)/max(abs(qb),1e-30))))
    pd.DataFrame(mesh).to_csv(P/'charge_mesh_changes.csv',index=False)
    for method in ('DG-MTL','GI-MTL'):
        fig,axs=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
        fe=base[base['mode']=='CM'].sort_values('index');ab=pd.read_csv(R/'ablation_responses.csv');colors={'full_L':'#0072B2','no_cross_end_L':'#56B4E9','no_cross_pair_L':'#D55E00'}
        for col,channel in enumerate(('NEXT_c','FEXT_c')):
            ref=z(fe,channel);axs[0,col].plot(fe.f_Hz/1e9,db(ref),'k',lw=1.6,label='FEKO');axs[1,col].plot(fe.f_Hz/1e9,phase(ref),'k',lw=1.6)
            for variant,color in colors.items():
                d=ab[(ab.method==method)&(ab['mode']=='CM')&(ab.variant==variant)].sort_values('index');v=z(d,channel)
                axs[0,col].plot(d.f_Hz/1e9,db(v),color=color,ls='--',label=variant);axs[1,col].plot(d.f_Hz/1e9,phase(v),color=color,ls='--')
            axs[0,col].set_title(method+' | '+channel);axs[0,col].set_ylabel('Transfer (dB)');axs[1,col].set_ylabel('Phase (deg)');axs[1,col].set_xlabel('Frequency (GHz)')
            for row in (0,1):axs[row,col].grid(alpha=.25)
        axs[0,0].legend(fontsize=8);fig.tight_layout();finish(fig,method+'_mutual_ablation')
    # Statistics retain each channel's complex error, rather than averaging with through.
    ab=pd.read_csv(R/'ablation_responses.csv');metrics=[]
    for (method,mode,variant),d0 in ab.groupby(['method','mode','variant']):
        d=d0.sort_values('index');ref=base[base['mode']==mode].sort_values('index');full=ab[(ab.method==method)&(ab['mode']==mode)&(ab.variant=='full_L')].sort_values('index')
        for out in ('d','c'):
            for channel in ('NEXT_'+out,'FEXT_'+out):
                a=z(d,channel);b=z(ref,channel);c0=z(full,channel);ii=np.flatnonzero((d.f_Hz>.45e9)&(d.f_Hz<.9e9));k=int(ii[np.argmin(abs(a[ii]))])
                metrics.append(dict(method=method,mode=mode,variant=variant,channel=channel,relative_complex_L2_vs_FEKO=float(np.linalg.norm(a-b)/np.linalg.norm(b)),relative_complex_L2_vs_full=float(np.linalg.norm(a-c0)/np.linalg.norm(c0)),median_abs_dB=float(np.median(abs(db(a)-db(b)))),median_abs_phase_deg=float(np.median(abs(np.angle(a*np.conj(b),deg=True)))),first_sample_valley_MHz=float(d.f_Hz.iloc[k]/1e6)))
    pd.DataFrame(metrics).to_csv(P/'ablation_metrics.csv',index=False)
    fig,axs=plt.subplots(3,2,figsize=(11,8));show=(26,30,82)
    for row,i in enumerate(show):
        d=maps[i]
        for col,key in enumerate(('Jx','Jy')):
            value=np.log10(np.maximum(abs(d[key])/abs(d['Idrive']),1e-3));im=axs[row,col].tripcolor(tmesh,facecolors=value,cmap='viridis',vmin=-2,vmax=3,shading='flat')
            axs[row,col].set_aspect('equal');axs[row,col].set_title(f'{i}: {np.linspace(1e6,2.5e9,100)[i]/1e6:.1f} MHz | '+key);axs[row,col].set_ylabel('y (mm)');axs[row,col].scatter([20,220,20,220],[-10,-10,10,10],s=8,color='red')
            if row==2:axs[row,col].set_xlabel('x (mm)')
    fig.subplots_adjust(right=.87,hspace=.42,wspace=.23);cax=fig.add_axes([.89,.15,.02,.7]);fig.colorbar(im,cax=cax,label='log10(|J component| / |I drive|), 1/m');finish(fig,'board_current_components')
    fig,axs=plt.subplots(1,2,figsize=(10,3.5));pr=pd.DataFrame(profiles)
    for col,i in enumerate((26,82)):
        for b,label in [(8,'drive near'),(9,'drive far'),(10,'victim near'),(11,'victim far')]:
            for g,ls in [(3,'-'),(6,'--')]:
                d=pr[(pr['index']==i)&(pr.branch==b)&(pr.ground_segments==g)].sort_values('z_mm');axs[col].plot(d.z_mm,d.current_abs_A*1000,ls=ls,marker='o',ms=3,label=label+f', {g} seg')
        axs[col].set_title(f'{np.linspace(1e6,2.5e9,100)[i]/1e6:.1f} MHz');axs[col].set_xlabel('Height above plate (mm)');axs[col].set_ylabel('Ground wire current (mA)');axs[col].grid(alpha=.25)
    axs[0].legend(fontsize=6,ncol=2);fig.tight_layout();finish(fig,'ground_current_variation')
    fig,ax=plt.subplots(figsize=(8,3.5));cut=pd.DataFrame(cuts)
    for i in show:
        d=cut[(cut['index']==i)&(cut.ground_segments==3)].sort_values('x_mm');ax.plot(d.x_mm,d.normalized_Jy_abs_per_m,label=f'{d.f_Hz.iloc[0]/1e6:.1f} MHz')
    for x in (20,220):ax.axvline(x,color='gray',ls=':')
    ax.set_xlabel('x (mm)');ax.set_ylabel('|Mean Jy in |y|<2 mm| / |I drive| (1/m)');ax.grid(alpha=.25);ax.legend();fig.tight_layout();finish(fig,'midplane_transverse_current')
    checks=dict(manifest_items=len(manifest),all_hashes_valid=True,field_cases=len(jobs),warnings=sum(bool(j['warnings']) for j in jobs),max_direct_replay_absolute=max(r['absolute_difference'] for r in replay),max_wire_charge_continuity_relative=max(r['wire_continuity_relative'] for r in data_checks),max_global_charge_balance_relative=max(r['global_charge_balance_relative'] for r in data_checks),max_charge_mesh_relative=max(r['relative_difference'] for r in mesh),ablation=json.loads((R/'ablation_checks.json').read_text()))
    (P/'verification.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
