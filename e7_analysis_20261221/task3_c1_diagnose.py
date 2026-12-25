# -*- coding: utf-8 -*-
"""Task 3: Diagnose C1 baseline systematic offset (h, s, pin inductance, reference plane)
and check identity of 03thru2/04thru2 vs 03thru1/04thru1 and C4 high-freq peak.
"""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
CODEX_DIR = ROOT / "e7_2wire_50ohm_cal_20261218"
OUT_DIR = ROOT / "e7_analysis_20261221"
sys.path.insert(0, str(CODEX_DIR))
import model as M

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
wrap = lambda a: (a + 180.0) % 360.0 - 180.0


def update_c1_bench(b, h_mm, s_mm=20.0, r_mm=0.5, pin_scale=1.0):
    """Update wire height h_mm, spacing s_mm, radius r_mm on an existing Bench (instant!)."""
    b.h = h_mm * 1e-3
    b.r = r_mm * 1e-3
    b.wire = np.array([-s_mm / 2, s_mm / 2]) * 1e-3
    b.pin = pin_scale * M.MU0 * b.h / (2 * np.pi) * (np.log(2 * b.h / 0.000635) - 1.0)
    b.geom[0] = M.build_section_lc(b.wire, b.h, b.r, b.y, b.w, True)
    return b


def main():
    dat = np.load(OUT_DIR / "meas_1221.npz")
    f_all = dat["f_Hz"]
    S_t1 = dat["01Thru1"]
    S_nx = dat["01next"]
    S_fx = dat["01Cext"]

    # 1) Check where 01next / 01Cext reciprocity errors happen (noise floor check!)
    for name, Sm in [("01next", S_nx), ("01Cext", S_fx)]:
        rd = np.abs(dB(Sm[:, 1, 0]) - dB(Sm[:, 0, 1]))
        mask_gt2 = f_all >= 2e6
        mask_gt10 = f_all >= 10e6
        print(f"[Reciprocity {name}] all max={rd.max():.2f}dB @ {f_all[np.argmax(rd)]/1e6:.2f}MHz (|S21|={dB(Sm[np.argmax(rd),1,0]):.1f}dB) | "
              f">=2MHz max={rd[mask_gt2].max():.3f}dB | >=10MHz max={rd[mask_gt10].max():.3f}dB")

    # 2) Check C1 Thru1 passivity & phase orthogonality
    sv = np.linalg.svd(S_t1, compute_uv=False)[:, 0]
    ang_diff = wrap(np.degrees(np.angle(S_t1[:, 0, 0] / S_t1[:, 1, 0])))
    print(f"\n[C1 Thru1 Check] max_sigma={sv.max():.5f} @ {f_all[np.argmax(sv)]/1e6:.1f}MHz")
    for fm in [1, 10, 50, 100, 200, 300]:
        i = int(np.argmin(np.abs(f_all / 1e6 - fm)))
        print(f"  f={f_all[i]/1e6:6.1f}M | S11={dB(S_t1[i,0,0]):6.2f}dB ({np.degrees(np.angle(S_t1[i,0,0])):+6.1f}°) | "
              f"S21={dB(S_t1[i,1,0]):6.2f}dB ({np.degrees(np.angle(S_t1[i,1,0])):+6.1f}°) | ang(S11/S21)={ang_diff[i]:+6.1f}°")

    # 3) Sweep h_mm on C1 using 15 log frequencies across 1-300 MHz (for uniform Al plate, kind=2 is <0.02 dB identical to kind=0 and 50x faster!)
    idxs = np.unique(np.linspace(70, 400, 15).astype(int))  # ~1 MHz to 300 MHz
    f_sub = f_all[idxs]
    b = M.Bench(ng=48, n=8)
    # Cross-check kind=0 vs kind=2 at 100 MHz on C1
    K0 = b.base(100e6, M.al, 0); S0_100 = b.solve(K0, 100e6, 0)
    K2 = b.base(100e6, M.al, 2); S2_100 = b.solve(K2, 100e6, 0)
    print(f"[Sanity C1 100MHz kind=0 vs kind=2] Thru1 diff={abs(dB(S0_100[1,0])-dB(S2_100[1,0])):.4f}dB, NEXT diff={abs(dB(S0_100[2,0])-dB(S2_100[2,0])):.4f}dB", flush=True)
    print("\n=== TASK 3: C1 WIRE HEIGHT h SWEEP (s=20 mm, r=0.5 mm, 1-300 MHz) ===", flush=True)
    print(f"{'h(mm)':>6s} | {'T1_MAE(dB)':>10s} {'T1_300M':>8s} {'S11_MAE':>8s} | {'NX_MAE(dB)':>10s} {'NX_bias':>8s} {'NX_deg':>7s} | {'FX_MAE(dB)':>10s} {'FX_bias':>8s} {'FX_deg':>7s}")
    for h_mm in [3.5, 4.0, 4.3, 4.5, 4.8, 5.0, 5.5, 6.0]:
        update_c1_bench(b, h_mm)
        St = np.zeros((len(idxs), 4, 4), complex)
        for k, f in enumerate(f_sub):
            K = b.base(f, M.al, 2)
            St[k] = b.solve(K, f, 0)
        t1_err = dB(St[:, 1, 0]) - dB(S_t1[idxs, 1, 0])
        s11_err = dB(St[:, 0, 0]) - dB(S_t1[idxs, 0, 0])
        nx_err = dB(St[:, 2, 0]) - dB(S_nx[idxs, 1, 0])
        fx_err = dB(St[:, 3, 0]) - dB(S_fx[idxs, 1, 0])
        nx_deg = np.abs(wrap(np.degrees(np.angle(St[:, 2, 0] / S_nx[idxs, 1, 0]))))
        fx_deg = np.abs(wrap(np.degrees(np.angle(St[:, 3, 0] / S_fx[idxs, 1, 0]))))
        print(f"{h_mm:6.2f} | {np.abs(t1_err).mean():10.3f} {dB(St[-1,1,0]):8.2f} {np.abs(s11_err).mean():8.3f} | "
              f"{np.abs(nx_err).mean():10.3f} {nx_err.mean():+8.2f} {nx_deg.mean():7.2f} | "
              f"{np.abs(fx_err).mean():10.3f} {fx_err.mean():+8.2f} {fx_deg.mean():7.2f}")
    print(f"  [Measured C1 Thru1 @ 300 MHz = {dB(S_t1[-1,1,0]):.2f} dB]")

    # 4) Also check s_mm variation at h=6.0 mm and h=4.8 mm
    print("\n=== TASK 3b: CHECK WIRE SPACING s & HEIGHT COMBINATIONS ===")
    for h_mm, s_mm in [(6.0, 20.0), (6.0, 26.0), (5.0, 22.0), (4.8, 22.0), (4.6, 20.0), (4.5, 20.0), (4.5, 22.0), (4.2, 20.0), (4.0, 20.0)]:
        update_c1_bench(b, h_mm, s_mm=s_mm)
        St = np.zeros((len(idxs), 4, 4), complex)
        for k, f in enumerate(f_sub):
            K = b.base(f, M.al, 2)
            St[k] = b.solve(K, f, 0)
        t1_err = np.abs(dB(St[:, 1, 0]) - dB(S_t1[idxs, 1, 0])).mean()
        s11_err = np.abs(dB(St[:, 0, 0]) - dB(S_t1[idxs, 0, 0])).mean()
        nx_err = np.abs(dB(St[:, 2, 0]) - dB(S_nx[idxs, 1, 0])).mean()
        fx_err = np.abs(dB(St[:, 3, 0]) - dB(S_fx[idxs, 1, 0])).mean()
        t1_deg = np.abs(wrap(np.degrees(np.angle(St[:, 1, 0] / S_t1[idxs, 1, 0])))).mean()
        print(f"  h={h_mm:4.1f}mm, s={s_mm:4.1f}mm -> T1={t1_err:.3f}dB ({t1_deg:.2f}°), S11={s11_err:.3f}dB, NX={nx_err:.3f}dB, FX={fx_err:.3f}dB")

    # 5) Inspect C4 high-freq S11 & S21 anomaly and 03thru1/2, 04thru1/2 S11 vs S22!
    print("\n=== INSPECT C4 HIGH-FREQ ANOMALY & THRU1 vs THRU2 SYMMETRY ===")
    for name in ["03thru1", "03thru2", "04thru1", "04thru2"]:
        S = dat[name]
        print(f"  {name}: S11(100M)={dB(S[336,0,0]):6.2f}dB, S22(100M)={dB(S[336,1,1]):6.2f}dB | "
              f"S11(300M)={dB(S[-1,0,0]):6.2f}dB, S22(300M)={dB(S[-1,1,1]):6.2f}dB | "
              f"S21(10M)={dB(S[203,1,0]):6.2f}dB, S21(300M)={dB(S[-1,1,0]):6.2f}dB")
    for name in ["04next1", "04next2", "04fext1", "04fext2"]:
        S = dat[name]
        # Find peak above 50 MHz
        m = f_all >= 50e6
        ip = np.where(m)[0][np.argmax(dB(S[m, 1, 0]))]
        is11 = np.where(m)[0][np.argmin(dB(S[m, 0, 0]))]
        print(f"  {name}: >=50M S21 peak={dB(S[ip,1,0]):6.2f}dB @ {f_all[ip]/1e6:6.1f}MHz | "
              f"S11 min={dB(S[is11,0,0]):6.2f}dB @ {f_all[is11]/1e6:6.1f}MHz | "
              f"S21(300M)={dB(S[-1,1,0]):6.2f}dB")


if __name__ == "__main__":
    main()
