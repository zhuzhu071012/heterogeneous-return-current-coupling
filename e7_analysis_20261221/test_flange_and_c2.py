# -*- coding: utf-8 -*-
"""Verify two key physical hypotheses uncovered in Tasks 4-5:
1. Why Thru requires Rc~18-30 Ohm/strap while NEXT/FEXT require only Rc~1.5-2.0 Ohm/strap:
   Test CFRP-side SMA flange contact resistance (fl) + silver-paste seam Rc (+ ferrite shield loop).
2. Why C2 Thru1 dips to -13.95 dB @ 17.4 MHz (deeper than -6.02 dB 50-ohm Wire-2 shunt limit):
   Test open idle ports (no 50-ohm loads on Ports 3/4 during C2) + parallel-RLC NiZn ferrite shield loop!
"""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
CODEX_DIR = ROOT / "e7_2wire_50ohm_cal_20261218"
OUT_DIR = ROOT / "e7_analysis_20261221"
sys.path.insert(0, str(CODEX_DIR))
import model as M

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
wrap = lambda a: (a + 180.0) % 360.0 - 180.0


def main():
    dat = np.load(OUT_DIR / "meas_1221.npz")
    sim = np.load(OUT_DIR / "sim_tasks245.npz")
    f_all = dat["f_Hz"]
    idxs = sim["idxs"]
    f_sub = sim["f_sub"]

    # Build fast h=3.9 mm bench (need Kcf at selected frequencies only — 15 log freqs takes ~3s!)
    b = M.Bench(ng=48, n=8)
    b.h = 3.9e-3
    b.pin = M.MU0 * b.h / (2 * np.pi) * (np.log(2 * b.h / 0.000635) - 1.0)
    for i in range(4):
        b.geom[i] = M.build_section_lc(b.wire, b.h, b.r, b.y[b.bids[i]], b.w, True)

    sel = np.unique(np.linspace(0, len(f_sub) - 1, 21).astype(int))
    f_s = f_sub[sel]
    idx_m = idxs[sel]
    Kcf = [b.base(f, M.cf, 0) for f in f_s]

    # 1. Inspect 03thru1/2 and 04thru1/2 S11 vs S22 across low-to-mid freq!
    # If CFRP side (Port 2) has flange resistance fl > 0, then at LOW frequency (0.3-10 MHz),
    # S11 and S22 are BOTH elevated, and Thru drops; let's check |S11| vs |S22|!
    print("=== CHECK S11 (Al side) vs S22 (CFRP side) AT LOW FREQ ===")
    for name in ["01Thru1", "02_thru1", "03thru1", "03thru2", "04thru1", "04thru2"]:
        S = dat[name]
        for fm in [0.3, 1.0, 10.0]:
            i = int(np.argmin(np.abs(f_all / 1e6 - fm)))
            print(f"  {name:8s} @ {fm:4.1f}M: S11={dB(S[i,0,0]):6.2f}dB ({np.degrees(np.angle(S[i,0,0])):+6.1f}°) | "
                  f"S22={dB(S[i,1,1]):6.2f}dB ({np.degrees(np.angle(S[i,1,1])):+6.1f}°) | "
                  f"S21={dB(S[i,1,0]):6.2f}dB | |S11|^2+|S21|^2={abs(S[i,0,0])**2+abs(S[i,1,0])**2:.4f}")

    # 2. Test Hypothesis 1: CFRP SMA flange resistance `fl` + silver-paste seam `Rc` (with & without ferrite shield)
    # Wait: in model.py line 111: y = 1 / (50 + j*w*pin + [0, fl, 0, fl]) -> fl adds series resistance at Ports 2 & 4 (CFRP side)!
    # Notice: if fl is in series with the SMA port on the CFRP side, S21 is reduced AND FEXT is reduced slightly, while NEXT is UNCHANGED!
    print("\n=== HYPOTHESIS 1 TEST: CFRP SMA FLANGE RESISTANCE `fl` + STRAP `Rc` ===")
    for c_idx, cname, tk, nk, fk in [(2, "C3", "03thru1", "03next1", "03fext1"), (3, "C4", "04thru1", "04next2", "04fext2")]:
        # Test a grid of (rc_strap, fl_cfrp) at f=1M, 10M, 100M
        i1 = int(np.argmin(np.abs(f_s - 1e6)))
        i10 = int(np.argmin(np.abs(f_s - 10e6)))
        i100 = int(np.argmin(np.abs(f_s - 100e6)))
        mt10 = dB(dat[tk][idx_m[i10], 1, 0])
        mn1 = dB(dat[nk][idx_m[i1], 1, 0]); mn100 = dB(dat[nk][idx_m[i100], 1, 0])
        mf1 = dB(dat[fk][idx_m[i1], 1, 0]); mf100 = dB(dat[fk][idx_m[i100], 1, 0])
        print(f"\n  [{cname}] MEASURED: Thru@10M={mt10:.2f}dB | NEXT@1M={mn1:.2f}dB, @100M={mn100:.2f}dB | FEXT@1M={mf1:.2f}dB, @100M={mf100:.2f}dB")
        for rc, fl in [(1.8, 0.0), (1.8, 8.0), (1.8, 12.0), (2.2, 8.0), (2.2, 14.0), (1.5, 10.0)]:
            S1 = b.solve(Kcf[i1], f_s[i1], c_idx, rc=rc, fl=fl)
            S10 = b.solve(Kcf[i10], f_s[i10], c_idx, rc=rc, fl=fl)
            S100 = b.solve(Kcf[i100], f_s[i100], c_idx, rc=rc, fl=fl)
            print(f"    rc={rc:4.1f}Ω, fl={fl:4.1f}Ω -> Thru@10M={dB(S10[1,0]):6.2f}dB | "
                  f"NEXT@1M={dB(S1[2,0]):6.2f}dB, @100M={dB(S100[2,0]):6.2f}dB | "
                  f"FEXT@1M={dB(S1[3,0]):6.2f}dB, @100M={dB(S100[3,0]):6.2f}dB")

    # 3. Also test: what if BOTH C3 and C4 have a ferrite shield loop (Z_shield) in parallel with seam + flange?
    # Check 03thru1 low-freq drop: 0.3M=-0.43dB -> 1M=-0.68dB -> 10M=-0.80dB!
    # Wait: a pure resistance `fl` gives CONSTANT loss from 0.3M to 10M (-0.80 dB at 0.3M too!),
    # UNLESS there is a low-freq shield bypass (Lf ~ 5-10 uH) shunting the seam/flange at 0.3 MHz!
    print("\n=== CHECK LOW-FREQ THRU DISPERSION (0.3 MHz -> 10 MHz) ===")
    for tk in ["03thru1", "03thru2", "04thru1", "04thru2"]:
        S = dat[tk]
        vals = [f"{fm}M:{dB(S[int(np.argmin(np.abs(f_all/1e6-fm))),1,0]):.2f}dB" for fm in [0.3, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]]
        print(f"  {tk}: " + " | ".join(vals))

    # 4. Test Hypothesis 2 on C2:
    # Why did C2 Thru1 drop to -13.95 dB @ 17.4 MHz?
    # Case A: Ports 3 & 4 terminated in 50 Ohm (standard) -> can ANY shield impedance drop Thru1 below -6.02 dB?!
    # Case B: Ports 3 & 4 OPEN (if loads were NOT installed during the quick 30-sec C2 check!) + ferrite parallel-RLC shield!
    print("\n=== HYPOTHESIS 2 TEST ON C2 (-13.95 dB @ 17.4 MHz) ===")
    # Convert 4-port S to 2-port S with Ports 2,3 (0-indexed: 2=SMA3, 3=SMA4) OPEN (Gamma = +1)!
    def open_ports_34(S4):
        Spp = S4[:2, :2]; Spo = S4[:2, 2:]; Sop = S4[2:, :2]; Soo = S4[2:, 2:]
        return Spp + Spo @ np.linalg.inv(np.eye(2) - Soo) @ Sop

    i17 = int(np.argmin(np.abs(f_s - 17.4e6)))
    S4_open_50 = b.solve(Kcf[i17], f_s[i17], 1, shield=(0, 1, 400.0))
    S2_open_no_loads = open_ports_34(S4_open_50)
    print(f"  At 17.4 MHz with Z_shield=400Ω:")
    print(f"    With 50Ω loads on Ports 3&4: Thru1 = {dB(S4_open_50[1,0]):6.2f} dB, S11 = {dB(S4_open_50[0,0]):6.2f} dB")
    print(f"    With OPEN Ports 3&4 (no loads): Thru1 = {dB(S2_open_no_loads[1,0]):6.2f} dB, S11 = {dB(S2_open_no_loads[0,0]):6.2f} dB")
    print(f"    MEASURED 02-thru1 @ 17.4 MHz:   Thru1 = {dB(dat['02_thru1'][idx_m[i17],1,0]):6.2f} dB, S11 = {dB(dat['02_thru1'][idx_m[i17],0,0]):6.2f} dB")

    # Fit parallel-RLC ferrite impedance to C2 assuming Ports 3&4 were OPEN!
    Sm_c2 = dat["02_thru1"][idx_m]
    def c2_open_rlc(params):
        R0, Lf_uH, Rp, Cp_pF = params
        out = np.zeros(len(f_s), complex)
        for j, f in enumerate(f_s):
            w = 2 * np.pi * f
            Y_fer = 1.0 / (1j * w * Lf_uH * 1e-6) + 1.0 / Rp + 1j * w * Cp_pF * 1e-12
            z_sh = R0 + 1.0 / Y_fer
            S4 = b.solve(Kcf[j], f, 1, shield=(0, 1, z_sh))
            out[j] = open_ports_34(S4)[1, 0]
        return out

    res_c2o = minimize(lambda x: float(np.mean((dB(c2_open_rlc(np.exp(x))) - dB(Sm_c2[:, 1, 0])) ** 2)),
                       np.log([1.0, 10.0, 420.0, 8.0]), method="Nelder-Mead", options={"maxiter": 400})
    p_o = np.exp(res_c2o.x)
    pred_o = c2_open_rlc(p_o)
    print(f"\n  [C2 with OPEN Ports 3&4 + parallel-RLC ferrite]:")
    print(f"    R0={p_o[0]:.2f}Ω, Lf={p_o[1]:.2f}μH, Rp={p_o[2]:.1f}Ω, Cp={p_o[3]:.2f}pF -> RMSE = {np.sqrt(res_c2o.fun):.2f} dB!")
    for fm in [0.3, 1.0, 5.0, 17.4, 50.0, 100.0, 200.0, 300.0]:
        j = int(np.argmin(np.abs(f_s / 1e6 - fm)))
        print(f"    f={f_s[j]/1e6:6.1f}M: meas={dB(Sm_c2[j,1,0]):6.2f}dB vs pred_open_RLC={dB(pred_o[j]):6.2f}dB")


if __name__ == "__main__":
    main()
