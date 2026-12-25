# -*- coding: utf-8 -*-
"""Task 1: Complete data quality audit of all 17 S2P files in 1221/."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
DATA_DIR = ROOT / "1221"
OUT_DIR = ROOT / "e7_analysis_20261221"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_s2p(path: Path):
    headers = []
    rows = []
    fmt = None
    unit = None
    z0 = None
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("!"):
                headers.append(s)
            elif s.startswith("#"):
                parts = s[1:].split()
                unit = parts[0].upper()
                fmt = parts[2].upper()
                z0 = float(parts[4]) if len(parts) >= 5 else 50.0
            else:
                vals = [float(x) for x in s.split()]
                if len(vals) == 9:
                    rows.append(vals)
    arr = np.array(rows, dtype=float)
    mult = {"HZ": 1.0, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}[unit]
    f_hz = arr[:, 0] * mult
    S = np.zeros((len(f_hz), 2, 2), dtype=complex)
    def to_c(a, b):
        if fmt == "DB":
            return (10.0 ** (a / 20.0)) * np.exp(1j * np.deg2rad(b))
        elif fmt == "MA":
            return a * np.exp(1j * np.deg2rad(b))
        elif fmt == "RI":
            return a + 1j * b
        raise ValueError(fmt)
    S[:, 0, 0] = to_c(arr[:, 1], arr[:, 2])
    S[:, 1, 0] = to_c(arr[:, 3], arr[:, 4])
    S[:, 0, 1] = to_c(arr[:, 5], arr[:, 6])
    S[:, 1, 1] = to_c(arr[:, 7], arr[:, 8])
    return f_hz, S, {"unit": unit, "fmt": fmt, "z0": z0, "headers": headers}


dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
wrap_deg = lambda a: (a + 180.0) % 360.0 - 180.0


def main():
    files = sorted(DATA_DIR.glob("*.s2p"))
    print(f"Found {len(files)} S2P files in {DATA_DIR}")
    ref_f = None
    data = {}
    records = []

    for p in files:
        f_hz, S, meta = load_s2p(p)
        data[p.name] = (f_hz, S, meta)
        if ref_f is None:
            ref_f = f_hz
        f_match = (len(f_hz) == len(ref_f)) and np.allclose(f_hz, ref_f, rtol=1e-9, atol=1e-3)

        sv = np.linalg.svd(S, compute_uv=False)[:, 0]
        p1 = np.abs(S[:, 0, 0]) ** 2 + np.abs(S[:, 1, 0]) ** 2
        p2 = np.abs(S[:, 0, 1]) ** 2 + np.abs(S[:, 1, 1]) ** 2

        rec_lin = np.abs(S[:, 1, 0] - S[:, 0, 1])
        rec_db = np.abs(dB(S[:, 1, 0]) - dB(S[:, 0, 1]))
        rec_deg = np.abs(wrap_deg(np.degrees(np.angle(S[:, 1, 0])) - np.degrees(np.angle(S[:, 0, 1]))))

        # Phase continuity of S21 (unwrapped diff)
        ph21 = np.degrees(np.unwrap(np.angle(S[:, 1, 0])))
        max_ph_step = float(np.max(np.abs(np.diff(ph21))))
        max_mag_step = float(np.max(np.abs(np.diff(dB(S[:, 1, 0])))))

        # Representative spot dB values
        spots = {}
        for fm in [0.3, 1.0, 10.0, 50.0, 100.0, 200.0, 300.0]:
            idx = int(np.argmin(np.abs(f_hz / 1e6 - fm)))
            spots[f"s21_{fm:g}M"] = float(dB(S[idx, 1, 0]))

        cal_line = [h for h in meta["headers"] if "Calibration" in h]
        rec = {
            "file": p.name,
            "n_pts": len(f_hz),
            "f_min_MHz": f_hz[0] / 1e6,
            "f_max_MHz": f_hz[-1] / 1e6,
            "f_match": f_match,
            "cal": cal_line[0] if cal_line else "",
            "max_sigma": float(sv.max()),
            "sigma_peak_MHz": float(f_hz[np.argmax(sv)] / 1e6),
            "viol_1p000": int((sv > 1.0).sum()),
            "viol_1p005": int((sv > 1.005).sum()),
            "max_p1": float(p1.max()),
            "max_p2": float(p2.max()),
            "rec_max_dB": float(rec_db.max()),
            "rec_med_dB": float(np.median(rec_db)),
            "rec_max_deg": float(rec_deg.max()),
            "rec_max_lin": float(rec_lin.max()),
            "max_ph_step_deg": max_ph_step,
            "max_mag_step_dB": max_mag_step,
            "s21_300M_deg": float(np.degrees(np.angle(S[-1, 1, 0]))),
            **spots,
        }
        records.append(rec)

    df = pd.DataFrame(records)
    df.to_csv(OUT_DIR / "task1_audit_table.csv", index=False)

    print("\n=== TASK 1 SUMMARY: PASSIVITY & RECIPROCITY ===")
    cols = ["file", "n_pts", "f_match", "max_sigma", "viol_1p005", "max_p1", "rec_med_dB", "rec_max_dB", "rec_max_deg", "max_mag_step_dB"]
    print(df[cols].to_string(index=False))

    print("\n=== SPOT |S21| (dB) AT KEY FREQUENCIES ===")
    scols = ["file", "s21_0.3M", "s21_1M", "s21_10M", "s21_50M", "s21_100M", "s21_200M", "s21_300M", "s21_300M_deg"]
    print(df[scols].to_string(index=False))

    # Inspect 00_cal_thru in detail
    f0, S0, _ = data["00_cal_thru.s2p"]
    print("\n=== 00_cal_thru.s2p DETAIL ===")
    for fm in [0.3, 1, 10, 50, 100, 200, 300]:
        i = int(np.argmin(np.abs(f0 / 1e6 - fm)))
        print(f"  f={f0[i]/1e6:6.2f}M | S11={dB(S0[i,0,0]):6.2f}dB | S21={dB(S0[i,1,0]):+7.4f}dB ({np.degrees(np.angle(S0[i,1,0])):+6.2f}deg) | S12={dB(S0[i,0,1]):+7.4f}dB | S22={dB(S0[i,1,1]):6.2f}dB")

    # Check repeatability pairs (and Thru1 vs Thru2!)
    pairs = [
        ("03next1.s2p", "03next2.s2p"),
        ("03fext1.s2p", "03fext2.s2p"),
        ("03thru1.s2p", "03thru2.s2p"),
        ("04next1.s2p", "04next2.s2p"),
        ("04fext1.s2p", "04fext2.s2p"),
        ("04thru1.s2p", "04thru2.s2p"),
    ]
    print("\n=== PAIRWISE REPEATABILITY / DIFFERENCE CHECK ===")
    pair_rows = []
    for a, b in pairs:
        fa, Sa, _ = data[a]
        fb, Sb, _ = data[b]
        diff_db = np.abs(dB(Sa[:, 1, 0]) - dB(Sb[:, 1, 0]))
        signed_db = dB(Sa[:, 1, 0]) - dB(Sb[:, 1, 0])
        diff_deg = np.abs(wrap_deg(np.degrees(np.angle(Sa[:, 1, 0])) - np.degrees(np.angle(Sb[:, 1, 0]))))
        rel_l2 = np.linalg.norm(Sa[:, 1, 0] - Sb[:, 1, 0]) / np.linalg.norm(0.5 * (Sa[:, 1, 0] + Sb[:, 1, 0]))
        s11_diff_db = np.abs(dB(Sa[:, 0, 0]) - dB(Sb[:, 0, 0]))
        s22_diff_db = np.abs(dB(Sa[:, 1, 1]) - dB(Sb[:, 1, 1]))
        # Check bands
        m_low = fa <= 10e6
        m_mid = (fa > 10e6) & (fa <= 150e6)
        m_hi = fa > 150e6
        row = {
            "pair": f"{a} vs {b}",
            "mae_all_dB": float(diff_db.mean()),
            "max_all_dB": float(diff_db.max()),
            "mae_low_dB": float(diff_db[m_low].mean()),
            "mae_mid_dB": float(diff_db[m_mid].mean()),
            "mae_hi_dB": float(diff_db[m_hi].mean()),
            "bias_low_dB": float(signed_db[m_low].mean()),
            "mae_deg": float(diff_deg.mean()),
            "max_deg": float(diff_deg.max()),
            "rel_L2": float(rel_l2),
            "S11_mae_dB": float(s11_diff_db.mean()),
            "S22_mae_dB": float(s22_diff_db.mean()),
        }
        pair_rows.append(row)
    pdf = pd.DataFrame(pair_rows)
    pdf.to_csv(OUT_DIR / "task1_repeatability.csv", index=False)
    print(pdf.to_string(index=False))

    # Compare 1221 C1 vs 1218 C1!
    m18 = np.load(ROOT / "e7_2wire_50ohm_cal_20261218" / "measured.npz")
    f18 = m18["f_Hz"]
    S18_c1 = m18["S"][0]  # (4 paths [Thru1, Thru2, NEXT, FEXT], 201, 2, 2)
    print("\n=== 1221 C1 vs 1218 C1 DIRECT COMPARISON ===")
    for name21, p_idx, lbl in [("01Thru1.s2p", 0, "C1 Thru1"), ("01next.s2p", 2, "C1 NEXT"), ("01Cext.s2p", 3, "C1 FEXT (01Cext)")]:
        f21, S21_m, _ = data[name21]
        print(f"  -- {lbl} ({name21}) --")
        for fm in [1.8, 10.8, 49.8, 100.7, 150.2, 200.0, 300.0]:
            i21 = int(np.argmin(np.abs(f21 / 1e6 - fm)))
            i18 = int(np.argmin(np.abs(f18 / 1e6 - fm)))
            m21 = dB(S21_m[i21, 1, 0])
            m18v = dB(S18_c1[p_idx, i18, 1, 0])
            p21 = np.degrees(np.angle(S21_m[i21, 1, 0]))
            p18v = np.degrees(np.angle(S18_c1[p_idx, i18, 1, 0]))
            s11_21 = dB(S21_m[i21, 0, 0])
            s11_18 = dB(S18_c1[p_idx, i18, 0, 0])
            print(f"    f={fm:5.1f}M | 1221={m21:6.2f}dB ({p21:+6.1f}°) vs 1218={m18v:6.2f}dB ({p18v:+6.1f}°) | diff={m21-m18v:+6.2f}dB | S11: {s11_21:6.2f} vs {s11_18:6.2f}dB")

    # Save packaged npz for downstream scripts
    np.savez(OUT_DIR / "meas_1221.npz", f_Hz=ref_f, **{k.replace(".s2p", "").replace("-", "_"): v[1] for k, v in data.items()})
    print("\nSaved task1 outputs to", OUT_DIR)


if __name__ == "__main__":
    main()
