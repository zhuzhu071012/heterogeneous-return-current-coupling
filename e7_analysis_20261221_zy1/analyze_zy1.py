# -*- coding: utf-8 -*-
"""Full Task 1-5 audit & TC-DG-MTL comparison for Round 4 (2026-12-21 Evening, ZY1/).
Uses cached h=3.9 mm & h=6.0 mm TC-DG-MTL simulations from e7_analysis_20261221/sim_tasks245.npz
plus fresh exact Thru-only contact impedance identification.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
ZY1_DIR = ROOT / "ZY1"
PREV_DIR = ROOT / "e7_analysis_20261221"
CODEX_DIR = ROOT / "e7_2wire_50ohm_cal_20261218"
OUT_DIR = ROOT / "e7_analysis_20261221_zy1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PREV_DIR))
sys.path.insert(0, str(CODEX_DIR))
from task1_audit import load_s2p
import model as M

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
wrap = lambda a: (a + 180.0) % 360.0 - 180.0


def main():
    files = sorted(ZY1_DIR.glob("*.s2p"))
    print(f"Found {len(files)} S2P files in {ZY1_DIR}")
    ref_f = None
    data = {}
    rows = []

    for p in files:
        f_hz, S, meta = load_s2p(p)
        data[p.name] = (f_hz, S, meta)
        if ref_f is None:
            ref_f = f_hz
        f_match = (len(f_hz) == len(ref_f)) and np.allclose(f_hz, ref_f, rtol=1e-9, atol=1e-3)
        sv = np.linalg.svd(S, compute_uv=False)[:, 0]
        p1 = np.abs(S[:, 0, 0]) ** 2 + np.abs(S[:, 1, 0]) ** 2
        m10 = f_hz >= 10e6
        rec_db = np.abs(dB(S[:, 1, 0]) - dB(S[:, 0, 1]))
        rec_deg = np.abs(wrap(np.degrees(np.angle(S[:, 1, 0])) - np.degrees(np.angle(S[:, 0, 1]))))

        spots = {}
        for fm in [0.3, 1.0, 10.0, 50.0, 100.0, 200.0, 300.0]:
            idx = int(np.argmin(np.abs(f_hz / 1e6 - fm)))
            spots[f"s21_{fm:g}M"] = float(dB(S[idx, 1, 0]))
        rows.append({
            "file": p.name,
            "n_pts": len(f_hz),
            "f_match": f_match,
            "max_sigma": float(sv.max()),
            "viol_1p005": int((sv > 1.005).sum()),
            "max_p1": float(p1.max()),
            "rec_all_dB": float(rec_db.max()),
            "rec_ge10_dB": float(rec_db[m10].max()),
            "rec_ge10_deg": float(rec_deg[m10].max()),
            "s21_300M_deg": float(np.degrees(np.angle(S[-1, 1, 0]))),
            **spots,
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "zy1_audit_table.csv", index=False)
    print("\n=== ZY1 TASK 1 QUALITY SUMMARY ===")
    print(df[["file", "n_pts", "f_match", "max_sigma", "viol_1p005", "max_p1", "rec_all_dB", "rec_ge10_dB", "rec_ge10_deg"]].to_string(index=False))

    print("\n=== ZY1 SPOT |S21| (dB) AT KEY FREQUENCIES ===")
    print(df[["file", "s21_0.3M", "s21_1M", "s21_10M", "s21_50M", "s21_100M", "s21_200M", "s21_300M", "s21_300M_deg"]].to_string(index=False))

    # 00_Thru detail
    f0, S0, m0 = data["00_Thru.s2p"]
    print("\n=== 00_Thru.s2p DETAIL ===")
    print("  Headers:", m0["headers"])
    for fm in [0.3, 1, 10, 50, 100, 200, 300]:
        i = int(np.argmin(np.abs(f0 / 1e6 - fm)))
        print(f"  f={f0[i]/1e6:6.2f}M | S11={dB(S0[i,0,0]):6.2f}dB | S21={dB(S0[i,1,0]):+7.4f}dB ({np.degrees(np.angle(S0[i,1,0])):+6.2f}°) | S22={dB(S0[i,1,1]):6.2f}dB")

    # Pairwise repeatability
    print("\n=== ZY1 REPEATABILITY CHECK ===")
    for a, b in [("03_Next1.s2p", "03_Next2.s2p"), ("03_Fext1.s2p", "03_Fext2.s2p"),
                 ("04_Next1.s2p", "04_Next2.s2p"), ("04_Fext1.s2p", "04_Fext2.s2p")]:
        fa, Sa, _ = data[a]; fb, Sb, _ = data[b]
        dd = np.abs(dB(Sa[:, 1, 0]) - dB(Sb[:, 1, 0]))
        dp = np.abs(wrap(np.degrees(np.angle(Sa[:, 1, 0])) - np.degrees(np.angle(Sb[:, 1, 0]))))
        print(f"  {a} vs {b}: all MAE={dd.mean():.3f}dB (max {dd.max():.3f}dB), deg MAE={dp.mean():.2f}° | low(<10M)={dd[fa<10e6].mean():.3f}dB, hi(>50M)={dd[fa>=50e6].mean():.3f}dB")

    # Compare ZY1 vs 1221 PM & vs TC-DG-MTL (h=3.9 mm)!
    prev = np.load(PREV_DIR / "meas_1221.npz")
    sim = np.load(PREV_DIR / "sim_tasks245.npz")
    idxs = sim["idxs"]
    f_sub = sim["f_sub"]
    S39 = sim["S39_tc"]  # (4 cases, 81, 4, 4)
    S39_lg = sim["S39_lg"]
    assert np.allclose(ref_f, prev["f_Hz"], rtol=1e-9)

    print("\n=== ROUND 4 (ZY1) vs ROUND 3 (1221 PM) vs IDEAL TC-DG-MTL (h=3.9 mm, Rc=0) ===")
    comparisons = [
        ("C3 Thru",  "03_Thru.s2p",  "03thru1", 2, (1, 0)),
        ("C3 NEXT1", "03_Next1.s2p", "03next1", 2, (2, 0)),
        ("C3 FEXT1", "03_Fext1.s2p", "03fext1", 2, (3, 0)),
        ("C4 Thru",  "04_Thru.s2p",  "04thru1", 3, (1, 0)),
        ("C4 NEXT1", "04_Next1.s2p", "04next2", 3, (2, 0)),
        ("C4 FEXT1", "04_Fext1.s2p", "04fext2", 3, (3, 0)),
    ]
    for lbl, k4, k3, c_idx, (r, c) in comparisons:
        S4 = data[k4][1][idxs, 1, 0]
        S3 = prev[k3][idxs, 1, 0]
        St = S39[c_idx, :, r, c]
        m_hi = f_sub >= 30e6
        m_all = f_sub >= 1e6
        e4_all = np.abs(dB(S4[m_all]) - dB(St[m_all])).mean()
        e4_hi = np.abs(dB(S4[m_hi]) - dB(St[m_hi])).mean()
        p4_hi = np.abs(wrap(np.degrees(np.angle(S4[m_hi] / St[m_hi])))).mean()
        e3_hi = np.abs(dB(S3[m_hi]) - dB(St[m_hi])).mean()
        print(f"  {lbl:9s}: ZY1 vs Ideal(Rc=0) -> 1-300M MAE={e4_all:5.2f}dB | >=30M MAE={e4_hi:5.2f}dB / {p4_hi:5.1f}° (1221 PM >=30M was {e3_hi:5.2f}dB)")
        for fm in [0.3, 1.0, 10.0, 50.0, 100.0, 200.0, 300.0]:
            j = int(np.argmin(np.abs(f_sub / 1e6 - fm)))
            print(f"      @{fm:5.1f}M: ZY1={dB(S4[j]):6.2f} | 1221PM={dB(S3[j]):6.2f} | Ideal_h39={dB(St[j]):6.2f} | ZY1-Ideal={dB(S4[j])-dB(St[j]):+6.2f}dB")

    # C3 - C4 Topology Contrast!
    print("\n=== CORE TOPOLOGY CONTRAST: C3 - C4 (ZY1 vs TC-DG-MTL vs Legacy_DG, h=3.9 mm) ===")
    dn_m = dB(data["03_Next1.s2p"][1][idxs, 1, 0]) - dB(data["04_Next1.s2p"][1][idxs, 1, 0])
    df_m = dB(data["03_Fext1.s2p"][1][idxs, 1, 0]) - dB(data["04_Fext1.s2p"][1][idxs, 1, 0])
    dn_tc = dB(S39[2, :, 2, 0]) - dB(S39[3, :, 2, 0])
    df_tc = dB(S39[2, :, 3, 0]) - dB(S39[3, :, 3, 0])
    dn_lg = dB(S39_lg[2, :, 2, 0]) - dB(S39_lg[3, :, 2, 0])
    df_lg = dB(S39_lg[2, :, 3, 0]) - dB(S39_lg[3, :, 3, 0])
    for fm in [1.0, 10.0, 30.0, 50.0, 100.0, 150.0, 200.0, 300.0]:
        j = int(np.argmin(np.abs(f_sub / 1e6 - fm)))
        print(f"  @{fm:5.1f}M | ΔNEXT: ZY1={dn_m[j]:+5.2f}, TC={dn_tc[j]:+5.2f}, LG={dn_lg[j]:+5.2f} | ΔFEXT: ZY1={df_m[j]:+5.2f}, TC={df_tc[j]:+5.2f}, LG={df_lg[j]:+5.2f}")

    # Check low-freq Thru dispersion & S11/S22 energy dissipation
    print("\n=== ZY1 THRU LOW-FREQ DISPERSION & ENERGY DISSIPATION ===")
    for k in ["03_Thru.s2p", "04_Thru.s2p"]:
        S = data[k][1]
        vals = [f"{fm}M:{dB(S[int(np.argmin(np.abs(ref_f/1e6-fm))),1,0]):.2f}dB" for fm in [0.3, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0, 100.0, 300.0]]
        i10 = int(np.argmin(np.abs(ref_f - 10e6)))
        p10 = abs(S[i10, 0, 0]) ** 2 + abs(S[i10, 1, 0]) ** 2
        print(f"  {k}: " + " | ".join(vals))
        print(f"      @10M: S11={dB(S[i10,0,0]):.2f}dB, S22={dB(S[i10,1,1]):.2f}dB, |S11|^2+|S21|^2={p10:.4f} (dissipated={(1-p10)*100:.1f}%)")

    # Save packaged npz
    np.savez(OUT_DIR / "meas_zy1.npz", f_Hz=ref_f, **{k.replace(".s2p", ""): v[1] for k, v in data.items()})
    print("\nSaved meas_zy1.npz and zy1_audit_table.csv to", OUT_DIR)


if __name__ == "__main__":
    main()
