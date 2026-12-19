"""Sensitivity tests for 10-page TC-DG-MTL. No change to source data or solver files."""
import csv, os, sys
from pathlib import Path
for k in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
    os.environ[k] = "1"
import numpy as np
from scipy.linalg import expm, solve, norm
HERE = Path(__file__).resolve().parent
C = HERE.parent / "campaign_1p5mm_al6061"
sys.path.insert(0, str(C))
import recompute_all_unified_sk3 as r
from run_tc_causal_m2m4 import CausalMultiSeamModel

def data(file):
    with (C / file).open(encoding="utf-8-sig") as f:
        return [i for i in csv.DictReader(f) if i["mode"]=="CM" and i.get("level","M1")=="M1"]
ref = {(i["case"],float(i["f_Hz"])):i for fn in ("feko_1p5mm_responses_dense.csv","feko_1p5mm_causal_m4_sp.csv") for i in data(fn)}
saved = {(i["case"],float(i["f_Hz"])):i for fn in ("dg_1p5mm_e6_responses.csv","dg_1p5mm_causal_m2m4.csv","dg_1p5mm_fig2_responses.csv") for i in data(fn) if i["method"]=="TC_DG_MTL"}
def z(i,k):
    return complex(float(i[k+"_real"]),float(i[k+"_imag"]))
def db(q):
    return 20*np.log10(abs(q))

def state_space_check(m):
    for f in [3e5,1e7,1e8,3e8]:
        w = 2*np.pi*f
        Z = 1j*w*m.L_all+np.diag(np.r_[np.zeros(4),r.sheet_surface_impedance(f,r.SIG_CF,r.T_G)/m.strip_w])
        Y = 1j*w*m.C_all
        n = len(Z)
        D = np.zeros_like(Z)
        ell = np.diff(m.x_nodes)[2]
        T = expm(np.block([[D,-Z],[-Y,D]])*ell)
        a,b,c,d = T[:n,:n],T[:n,n:],T[n:,:n],T[n:,n:]
        I_left = solve(b, np.column_stack((-a,np.eye(n))))
        I_right = -np.column_stack((c,D))-d@I_left
        y = np.vstack((I_left,I_right))
        ym = r.terminal_admittance_mtl(Z,Y,ell)
        print(f"span {f/1e6} MHz: relative Frobenius error vs expm = {norm(ym-y)/norm(y):.3g}")
def centroid_L(m,seams):
    # Voronoi cells clipped at each bank. Identical branch widths and materials.
    x = m.x_nodes
    edges = (x[1:]+x[:-1])/2
    l, h = np.r_[x[0],edges], np.r_[edges,x[-1]]
    for i in seams:
        h[i] = x[i]
        l[i+1] = x[i+1]
    assert np.allclose(h-l,m.dx_eff)
    y = (m.strip_y[:-1]+m.strip_y[1:])/2
    locations = np.array([(xc,yc) for xc in (l+h)/2 for yc in y])
    widths = np.array([(dx,s) for dx in m.dx_eff for s in np.diff(m.strip_y)])
    return r.partial_inductance_y_patches(locations,widths)
def run(m,case_map,single=True,refinement=False):
    if single:
        seams=[m.idx_seam_L]
    else:
        seams=m.seam_left_indices
    ly=m.Ly
    corrected=centroid_L(m,seams)
    print(m.n_nodes,'stations, relative change in Ly vs centroid norm',norm(ly-corrected)/norm(corrected),flush=True)
    v = np.arange(len(ly))//(m.ng-1)
    options = [('original',ly),('centroid',corrected)]
    if not refinement:
        options.extend([('station_only',ly*(v[:,None]==v[None,:])),('centroid_station_only',corrected*(v[:,None]==v[None,:]))])
    for label,mat in options:
        m.Ly=mat
        for f in sorted({f for k,f in ref if k in case_map and f<=3e8}):
            if refinement and f not in [10e6,100e6,300e6]:
                continue
            for case,typ in case_map.items():
                if (case,f) not in ref:
                    continue
                if single:
                    ans = m.solve(typ, f)
                else:
                    m.seams[-1] = (*m.seams[-1][:2],typ,r.SIG_AL)
                    m._seam_map[seams[-1]] = m.seams[-1]
                    ans = m.solve(f)
                row = dict(case=case, M=m.n_nodes, variant=label, f_MHz=f/1e6)
                for p in ("NEXT","FEXT"):
                    key=p+"_c"
                    q=ans["CM"]["vals"][key]
                    base=z(saved[case,f],key)
                    fk=z(ref[case,f],key)
                    row.update({p+"_dB":db(q),p+"_deg":np.angle(q,deg=True),p+"_vs_saved_dB":db(q/base),
                                p+"_vs_saved_deg":np.angle(q/base,deg=True),p+"_vs_M1_dB":db(q/fk),
                                p+"_vs_M1_deg":np.angle(q/fk,deg=True)})
                    if label=="original" and not refinement:
                        assert np.isclose(q,base,rtol=1e-6,atol=2e-10),(case,f,p,q,base)
                output.append(row)
            if single:
                m._ytrans_cache.clear()
        print('done',list(case_map),label,flush=True)
        save()
def save():
    with (HERE/"discretization.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=output[0].keys())
        w.writeheader()
        w.writerows(output)

if __name__=="__main__":
    output=[]
    tests={"AC_edge2":"edge2","AC_center1":"center1"}
    m=r.UnifiedSingleSeamModel()
    state_space_check(m)
    run(m,tests)
    al=(r.SIG_AL,)*2
    cf=(r.SIG_CF,)*2
    m=CausalMultiSeamModel([(0.079,0.081,'edge2',r.SIG_AL),(0.159,0.161,'center1',r.SIG_AL)],[al,cf,al])
    run(m,{"ACA_double_stagger":"center1","ACA_double_edge2":"edge2","ACA_double_shift2":"inner2"},single=False)
    for n in [12,16]:
        run(r.UnifiedSingleSeamModel(n_sub_half=n),tests,refinement=True)
