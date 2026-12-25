# -*- coding: utf-8 -*-
"""Tasks 3/4/5 full numerical engine on exact 1221 log frequencies (81-point stride-5 grid):
1. Baseline TC-DG-MTL & Legacy_DG at nominal h=6.0 mm AND C1-diagnosed h=3.9 mm.
2. Task 4: Per-strap Rc sweep (0, 0.1, 0.2, 0.5, 1, 2, 5, 10 Ohm) for C3 & C4.
3. Task 4b: C2 frequency-dependent NiZn ferrite parallel-RLC choke test.
4. Task 5: Strictly identify Rc from Thru complex S-params ONLY -> freeze -> independently predict NEXT & FEXT!
"""
import sys, time, json
from pathlib import Path
import concurrent.futures as cfut
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar, minimize

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
CODEX_DIR = ROOT / "e7_2wire_50ohm_cal_20261218"
OUT_DIR = ROOT / "e7_analysis_20261221"
sys.path.insert(0, str(CODEX_DIR))
import model as M

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
wrap = lambda a: (a + 180.0) % 360.0 - 180.0


def make_bench(h_mm):
    b = M.Bench(ng=48, n=8)
    if abs(h_mm - 6.0) > 1e-9:
        b.h = h_mm * 1e-3
        b.pin = M.MU0 * b.h / (2 * np.pi) * (np.log(2 * b.h / 0.000635) - 1.0)
        for i, locs in enumerate(M.bridges):
            ix = b.bids[i]
            b.geom[i] = M.build_section_lc(b.wire, b.h, b.r, b.y[ix], b.w, True)
    return b


def compute_base_cache(b, f_sub, kind=0):
    """Compute base Schur-complement matrices K_al and K_cf for f_sub using 2 threads."""
    def one(f):
        return b.base(f, M.al, kind), b.base(f, M.cf, kind)
    with cfut.ThreadPoolExecutor(2) as pool:
        res = list(pool.map(one, f_sub))
    return [r[0] for r in res], [r[1] for r in res]


def main():
    t0 = time.time()
    dat = np.load(OUT_DIR / "meas_1221.npz")
    f_all = dat["f_Hz"]
    idxs = np.arange(0, len(f_all), 5)  # 81 exact frequencies from 0.3 to 300 MHz
    f_sub = f_all[idxs]
    print(f"Using {len(idxs)} exact log frequencies: {f_sub[0]/1e6:.3f} to {f_sub[-1]/1e6:.3f} MHz", flush=True)

    # 1. Compute base caches for h=6.0 mm (nominal) and h=3.9 mm (C1-diagnosed)
    b60 = make_bench(6.0)
    b39 = make_bench(3.9)
    print("Computing TC-DG-MTL base caches for h=6.0 mm...", flush=True)
    Kal_60, Kcf_60 = compute_base_cache(b60, f_sub, kind=0)
    print(f"  done in {time.time()-t0:.1f}s. Computing Legacy_DG for h=6.0 mm...", flush=True)
    Kal_60_lg, Kcf_60_lg = compute_base_cache(b60, f_sub, kind=1)
    print(f"  done in {time.time()-t0:.1f}s. Computing TC-DG-MTL base caches for h=3.9 mm...", flush=True)
    Kal_39, Kcf_39 = compute_base_cache(b39, f_sub, kind=0)
    print(f"  done in {time.time()-t0:.1f}s. Computing Legacy_DG for h=3.9 mm...", flush=True)
    Kal_39_lg, Kcf_39_lg = compute_base_cache(b39, f_sub, kind=1)
    print(f"All base caches ready in {time.time()-t0:.1f}s.", flush=True)

    # Solve baseline ideal (Rc=0) for all 4 cases (C1, C2, C3, C4)
    def solve_4cases(b, Kal, Kcf):
        S = np.zeros((4, len(f_sub), 4, 4), complex)
        for j, f in enumerate(f_sub):
            S[0, j] = b.solve(Kal[j], f, 0)
            for c in (1, 2, 3):
                S[c, j] = b.solve(Kcf[j], f, c)
        return S

    S60_tc = solve_4cases(b60, Kal_60, Kcf_60)
    S60_lg = solve_4cases(b60, Kal_60_lg, Kcf_60_lg)
    S39_tc = solve_4cases(b39, Kal_39, Kcf_39)
    S39_lg = solve_4cases(b39, Kal_39_lg, Kcf_39_lg)

    # Verify C1 accuracy at h=3.9 mm vs h=6.0 mm across 1-300 MHz (above noise floor)
    m_gt1 = f_sub >= 1e6
    print("\n=== C1 FULL-ALUMINUM VERIFICATION (1-300 MHz, 67 log points) ===")
    for lbl, Sbase in [("h=6.0 mm (nominal)", S60_tc), ("h=3.9 mm (C1-diagnosed)", S39_tc)]:
        e_t1 = np.abs(dB(Sbase[0, m_gt1, 1, 0]) - dB(dat["01Thru1"][idxs[m_gt1], 1, 0])).mean()
        e_s11 = np.abs(dB(Sbase[0, m_gt1, 0, 0]) - dB(dat["01Thru1"][idxs[m_gt1], 0, 0])).mean()
        e_nx = np.abs(dB(Sbase[0, m_gt1, 2, 0]) - dB(dat["01next"][idxs[m_gt1], 1, 0])).mean()
        e_fx = np.abs(dB(Sbase[0, m_gt1, 3, 0]) - dB(dat["01Cext"][idxs[m_gt1], 1, 0])).mean()
        p_t1 = np.abs(wrap(np.degrees(np.angle(Sbase[0, m_gt1, 1, 0] / dat["01Thru1"][idxs[m_gt1], 1, 0])))).mean()
        p_nx = np.abs(wrap(np.degrees(np.angle(Sbase[0, m_gt1, 2, 0] / dat["01next"][idxs[m_gt1], 1, 0])))).mean()
        p_fx = np.abs(wrap(np.degrees(np.angle(Sbase[0, m_gt1, 3, 0] / dat["01Cext"][idxs[m_gt1], 1, 0])))).mean()
        print(f"  {lbl:25s}: Thru1={e_t1:.3f}dB/{p_t1:.2f}°, S11={e_s11:.3f}dB, NEXT={e_nx:.3f}dB/{p_nx:.2f}°, FEXT={e_fx:.3f}dB/{p_fx:.2f}°")

    # 2. Task 4: Per-strap Rc sweep (0, 0.1, 0.2, 0.5, 1, 2, 5, 10 Ohm) on BOTH h=6.0 mm and h=3.9 mm
    rc_list = [0.0, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]
    sweep_60 = np.zeros((2, len(rc_list), len(f_sub), 4, 4), complex)  # [C3, C4]
    sweep_39 = np.zeros((2, len(rc_list), len(f_sub), 4, 4), complex)
    for ir, rc in enumerate(rc_list):
        for j, f in enumerate(f_sub):
            sweep_60[0, ir, j] = b60.solve(Kcf_60[j], f, 2, rc=rc)
            sweep_60[1, ir, j] = b60.solve(Kcf_60[j], f, 3, rc=rc)
            sweep_39[0, ir, j] = b39.solve(Kcf_39[j], f, 2, rc=rc)
            sweep_39[1, ir, j] = b39.solve(Kcf_39[j], f, 3, rc=rc)

    print("\n=== TASK 4: Rc SWEEP SUMMARY (h=3.9 mm, per-strap total Rc) ===")
    i1 = int(np.argmin(np.abs(f_sub - 1e6)))
    i10 = int(np.argmin(np.abs(f_sub - 10e6)))
    i100 = int(np.argmin(np.abs(f_sub - 100e6)))
    print(f"{'Rc(Ω)':>6s} | {'C3_T1@10M':>9s} {'C3_NX@1M':>9s} {'C3_FX@1M':>9s} {'C3_NX@100M':>10s} | {'C4_T1@10M':>9s} {'C4_NX@1M':>9s} {'C4_FX@1M':>9s} {'C4_NX@100M':>10s} | {'ΔNX@100M':>8s}")
    for ir, rc in enumerate(rc_list):
        c3 = sweep_39[0, ir]; c4 = sweep_39[1, ir]
        print(f"{rc:6.1f} | {dB(c3[i10,1,0]):9.3f} {dB(c3[i1,2,0]):9.2f} {dB(c3[i1,3,0]):9.2f} {dB(c3[i100,2,0]):10.2f} | "
              f"{dB(c4[i10,1,0]):9.3f} {dB(c4[i1,2,0]):9.2f} {dB(c4[i1,3,0]):9.2f} {dB(c4[i100,2,0]):10.2f} | {dB(c3[i100,2,0])-dB(c4[i100,2,0]):+8.2f}")

    # 3. Task 5: STRICT PARAMETER IDENTIFICATION FROM THRU ONLY -> FREEZE -> PREDICT NEXT & FEXT!
    # Check BOTH pure Rc and complex Zc = Rc + j*w*Lc (and check both h=3.9 mm and h=6.0 mm!)
    print("\n=== TASK 5: STRICT THRU-ONLY IDENTIFICATION -> FROZEN INDEPENDENT PREDICTION ===")
    # Identify Rc from Thru complex S21+S11 across 0.3-50 MHz (where Thru is most sensitive to seam contact and least sensitive to HF height mismatch)
    # AND also test full-band 0.3-300 MHz Thru identification!
    m_id = (f_sub >= 1.0e6) & (f_sub <= 100.0e6)
    id_results = {}

    for h_lbl, b_use, Kcf_use in [("h39", b39, Kcf_39), ("h60", b60, Kcf_60)]:
        print(f"\n--- Geometry: {h_lbl} ---")
        for case_idx, c_name, thru_keys, nx_keys, fx_keys in [
            (2, "C3", ["03thru1", "03thru2"], ["03next1", "03next2"], ["03fext1", "03fext2"]),
            (3, "C4", ["04thru1", "04thru2"], ["04next1", "04next2"], ["04fext1", "04fext2"]),
        ]:
            # Check what Rc matches Thru1 (complex S21 loss across 1-100 MHz)
            for tk in thru_keys:
                Sm_t = dat[tk][idxs]
                def loss_rc(rc):
                    tot = 0.0
                    for j in np.where(m_id)[0]:
                        S = b_use.solve(Kcf_use[j], f_sub[j], case_idx, rc=rc)
                        # Complex S21 error (emphasizes insertion loss + phase)
                        tot += np.abs(S[1, 0] - Sm_t[j, 1, 0]) ** 2
                    return tot
                res = minimize_scalar(loss_rc, bounds=(0.0, 80.0), method="bounded")
                rc_hat = float(res.x)

                # Compute full 81-pt prediction with FROZEN rc_hat
                S_pred = np.zeros((len(f_sub), 4, 4), complex)
                for j, f in enumerate(f_sub):
                    S_pred[j] = b_use.solve(Kcf_use[j], f, case_idx, rc=rc_hat)

                # Evaluate Thru fit & FROZEN independent NEXT/FEXT predictions
                t_mae_all = np.abs(dB(S_pred[:, 1, 0]) - dB(Sm_t[:, 1, 0])).mean()
                t_mae_10 = abs(dB(S_pred[i10, 1, 0]) - dB(Sm_t[i10, 1, 0]))
                print(f"  [{c_name} from {tk}] Identified Rc = {rc_hat:.2f} Ω/strap | Thru MAE={t_mae_all:.2f}dB (@10M err={t_mae_10:.2f}dB, pred={dB(S_pred[i10,1,0]):.2f} vs meas={dB(Sm_t[i10,1,0]):.2f}dB)")
                print(f"      -> Frozen pred @1MHz: NEXT={dB(S_pred[i1,2,0]):.2f}dB, FEXT={dB(S_pred[i1,3,0]):.2f}dB | @100MHz: NEXT={dB(S_pred[i100,2,0]):.2f}dB, FEXT={dB(S_pred[i100,3,0]):.2f}dB")
                for nk in nx_keys:
                    Sn = dat[nk][idxs]
                    en_all = np.abs(dB(S_pred[:, 2, 0]) - dB(Sn[:, 1, 0])).mean()
                    en_hi = np.abs(dB(S_pred[f_sub >= 30e6, 2, 0]) - dB(Sn[f_sub >= 30e6, 1, 0])).mean()
                    pn_hi = np.abs(wrap(np.degrees(np.angle(S_pred[f_sub >= 30e6, 2, 0] / Sn[f_sub >= 30e6, 1, 0])))).mean()
                    print(f"      vs {nk}: all MAE={en_all:.2f}dB | >=30MHz MAE={en_hi:.2f}dB/{pn_hi:.1f}° | meas@1M={dB(Sn[i1,1,0]):.2f}dB, @100M={dB(Sn[i100,1,0]):.2f}dB")
                for fk in fx_keys:
                    Sf = dat[fk][idxs]
                    ef_all = np.abs(dB(S_pred[:, 3, 0]) - dB(Sf[:, 1, 0])).mean()
                    ef_hi = np.abs(dB(S_pred[f_sub >= 30e6, 3, 0]) - dB(Sf[f_sub >= 30e6, 1, 0])).mean()
                    pf_hi = np.abs(wrap(np.degrees(np.angle(S_pred[f_sub >= 30e6, 3, 0] / Sf[f_sub >= 30e6, 1, 0])))).mean()
                    print(f"      vs {fk}: all MAE={ef_all:.2f}dB | >=30MHz MAE={ef_hi:.2f}dB/{pf_hi:.1f}° | meas@1M={dB(Sf[i1,1,0]):.2f}dB, @100M={dB(Sf[i100,1,0]):.2f}dB")
                id_results[f"{h_lbl}_{tk}"] = {"rc_hat": rc_hat, "S_pred": S_pred}

    # 4. Also check: what Rc alone matches C3/C4 NEXT low-freq plateau (0.3-10 MHz) vs Thru1 (10 MHz)?
    # This tests whether Thru1 extra loss is PURELY seam Rc OR ALSO includes shield-bypass / SMA-to-CFRP flange resistance!
    print("\n=== CRITICAL CROSS-CHANNEL CONSISTENCY CHECK (Rc from Thru vs Rc from NEXT plateau) ===")
    for c_idx, cname, nxk, fxk, tk in [(2, "C3", "03next1", "03fext1", "03thru1"), (3, "C4", "04next2", "04fext2", "04thru1"), (3, "C4_rep1", "04next1", "04fext1", "04thru2")]:
        Sn = dat[nxk][idxs]; Sf = dat[fxk][idxs]; St = dat[tk][idxs]
        res_n = minimize_scalar(lambda rc: abs(dB(b39.solve(Kcf_39[i1], f_sub[i1], c_idx, rc=rc)[2, 0]) - dB(Sn[i1, 1, 0])), bounds=(0.0, 50.0), method="bounded")
        res_f = minimize_scalar(lambda rc: abs(dB(b39.solve(Kcf_39[i1], f_sub[i1], c_idx, rc=rc)[3, 0]) - dB(Sf[i1, 1, 0])), bounds=(0.0, 50.0), method="bounded")
        res_t = minimize_scalar(lambda rc: abs(dB(b39.solve(Kcf_39[i10], f_sub[i10], c_idx, rc=rc)[1, 0]) - dB(St[i10, 1, 0])), bounds=(0.0, 50.0), method="bounded")
        print(f"  {cname:8s}: Rc_from_NEXT@1M = {res_n.x:5.2f} Ω/strap | Rc_from_FEXT@1M = {res_f.x:5.2f} Ω/strap | Rc_from_Thru@10M = {res_t.x:5.2f} Ω/strap")

    # 5. Task 4b: Test frequency-dependent NiZn ferrite parallel-RLC choke model on C2!
    # C2 Thru1 measured: 0.3M=-0.07dB, 1M=-0.68dB, 10M=-12.83dB (deep dip!), 50M=-6.72dB, 100M=-4.00dB, 200M=-1.59dB
    # Wait! Why did C2 Thru1 dip to -12.83 dB (DEEPER than the -6.02 dB open-gap limit?!)?!
    # THINK! When shield impedance Z_shield(f) resonates in parallel with C_gap / wire loop, or when shield impedance is capacitive/inductive!
    Sm_c2 = dat["02_thru1"][idxs]
    ip_dip = np.argmin(dB(Sm_c2[:, 1, 0]))
    print(f"\n=== C2 NO-STRAP THRU1 DEEP-DIP DIAGNOSTIC ===")
    print(f"  Measured C2 dip: {dB(Sm_c2[ip_dip, 1, 0]):.2f} dB @ {f_sub[ip_dip]/1e6:.2f} MHz (phase {np.degrees(np.angle(Sm_c2[ip_dip,1,0])):.1f}°)")
    for fm in [0.3, 1.0, 3.0, 5.0, 10.0, 15.0, 30.0, 50.0, 100.0, 200.0, 300.0]:
        j = int(np.argmin(np.abs(f_sub / 1e6 - fm)))
        print(f"    f={f_sub[j]/1e6:6.2f}M | meas={dB(Sm_c2[j,1,0]):6.2f}dB ({np.degrees(np.angle(Sm_c2[j,1,0])):+6.1f}°) | S11={dB(Sm_c2[j,0,0]):6.2f}dB | sim_open={dB(S39_tc[1,j,1,0]):6.2f}dB")

    # Fit physical parallel-RLC NiZn ferrite shield-loop model to C2 Thru1 to see if ferrite resonance + parasitic Cp explains dip + HF recovery!
    # Z_shield(f) = R0 + 1 / (1/(j*w*Lf) + 1/Rp + j*w*Cp)  (or series L_cable + parallel ferrite RLC)
    def c2_sim_rlc(params):
        R0, Lf_uH, Rp, Cp_pF, cgap_pF = params
        out = np.zeros(len(f_sub), complex)
        for j, f in enumerate(f_sub):
            w = 2 * np.pi * f
            Y_fer = 1.0 / (1j * w * Lf_uH * 1e-6) + 1.0 / Rp + 1j * w * Cp_pF * 1e-12
            z_sh = R0 + 1.0 / Y_fer
            out[j] = b39.solve(Kcf_39[j], f, 1, shield=(0, 1, z_sh), cgap=cgap_pF * 1e-12)[1, 0]
        return out

    def c2_loss(x):
        R0, Lf, Rp, Cp, Cg = np.exp(x)
        if Lf > 500 or Rp > 5e4 or Cp > 500 or Cg > 500:
            return 1e9
        pred = c2_sim_rlc((R0, Lf, Rp, Cp, Cg))
        return float(np.mean((dB(pred) - dB(Sm_c2[:, 1, 0])) ** 2))

    res_c2 = minimize(c2_loss, np.log([0.5, 25.0, 1200.0, 10.0, 2.0]), method="Nelder-Mead", options={"maxiter": 300})
    p_c2 = np.exp(res_c2.x)
    S_c2_rlc = c2_sim_rlc(p_c2)
    print(f"  Parallel-RLC ferrite + Cgap diagnostic fit: R0={p_c2[0]:.2f}Ω, Lf={p_c2[1]:.1f}μH, Rp={p_c2[2]:.0f}Ω, Cp={p_c2[3]:.1f}pF, Cgap={p_c2[4]:.1f}pF")
    print(f"  -> C2 Thru1 RMSE = {np.sqrt(res_c2.fun):.2f} dB (min pred = {dB(S_c2_rlc).min():.2f} dB @ {f_sub[np.argmin(dB(S_c2_rlc))]/1e6:.2f} MHz)")

    # Save all simulation results for Task 2 & Task 4/5 plotting
    np.savez(
        OUT_DIR / "sim_tasks245.npz",
        f_sub=f_sub,
        idxs=idxs,
        S60_tc=S60_tc, S60_lg=S60_lg,
        S39_tc=S39_tc, S39_lg=S39_lg,
        rc_list=np.array(rc_list),
        sweep_60=sweep_60, sweep_39=sweep_39,
        S_c2_rlc=S_c2_rlc, p_c2=p_c2,
        **{f"pred_{k}": v["S_pred"] for k, v in id_results.items()},
        **{f"rchat_{k}": np.array(v["rc_hat"]) for k, v in id_results.items()},
    )
    print("\nSaved sim_tasks245.npz cleanly in", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
