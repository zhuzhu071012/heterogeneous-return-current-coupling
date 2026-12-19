# -*- coding: utf-8 -*-
"""Task 1: Comprehensive audit of all 8 Touchstone (.s2p) measurement files in ZY20261214/."""
from pathlib import Path
import json
import numpy as np

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
DATA_DIR = ROOT / "ZY20261214"
OUT_DIR = ROOT / "e7_pilot_2wire_open_20261214"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FILES = [
    "C1_AlFull_Thru1_Open_Raw.s2p",
    "C1_AlFull_Thru2_Open_Raw.s2p",
    "C1_AlFull_NEXT_Open_Raw.s2p",
    "C1_AlFull_FEXT_Open_Raw.s2p",
    "C3_AC_Edge2_Thru1_Open_Raw.s2p",
    "C3_AC_Edge2_Thru2_Open_Raw.s2p",
    "C3_AC_Edge2_NEXT_Open_Raw.s2p",
    "C3_AC_Edge2_FEXT_Open_Raw.s2p",
]


def parse_s2p(path: Path):
    comments = []
    option_line = None
    rows = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("!"):
                comments.append(s)
            elif s.startswith("#"):
                option_line = s
            else:
                parts = [float(x) for x in s.split()]
                if len(parts) == 9:
                    rows.append(parts)
    arr = np.array(rows, dtype=float)
    freq = arr[:, 0]
    # Format check: # Hz S dB R 50.000
    s11_db, s11_deg = arr[:, 1], arr[:, 2]
    s21_db, s21_deg = arr[:, 3], arr[:, 4]
    s12_db, s12_deg = arr[:, 5], arr[:, 6]
    s22_db, s22_deg = arr[:, 7], arr[:, 8]
    s21_cplx = 10.0 ** (s21_db / 20.0) * np.exp(1j * np.deg2rad(s21_deg))
    return {
        "comments": comments,
        "option_line": option_line,
        "freq": freq,
        "s11_raw": arr[:, 1:3],
        "s21_db": s21_db,
        "s21_deg": s21_deg,
        "s21_cplx": s21_cplx,
        "s12_raw": arr[:, 5:7],
        "s22_raw": arr[:, 7:9],
    }


def main():
    audit = {}
    parsed = {}
    print("=" * 96)
    print("TASK 1: COMPREHENSIVE TOUCHSTONE (.s2p) DATA AUDIT")
    print("=" * 96)
    for fn in FILES:
        d = parse_s2p(DATA_DIR / fn)
        parsed[fn] = d
        f = d["freq"]
        df = np.diff(f)
        ratios = f[1:] / f[:-1]
        is_linear = bool(np.max(np.abs(df - df[0])) < 1e-3 * df[0])
        is_log = bool(np.max(np.abs(ratios - ratios[0])) < 1e-3)
        s11_nonzero = int(np.count_nonzero(d["s11_raw"]))
        s12_nonzero = int(np.count_nonzero(d["s12_raw"]))
        s22_nonzero = int(np.count_nonzero(d["s22_raw"]))
        s21_db = d["s21_db"]
        s21_deg = d["s21_deg"]
        passive_s21 = bool(np.all(s21_db <= 0.0 + 1e-9))
        max_db = float(np.max(s21_db))
        min_db = float(np.min(s21_db))
        f_max_db = float(f[int(np.argmax(s21_db))] / 1e6)
        f_min_db = float(f[int(np.argmin(s21_db))] / 1e6)

        # Detect abrupt jumps in |S21| (dB) or unwrapped phase
        ddb = np.diff(s21_db)
        jump_idx = np.where(np.abs(ddb) > 2.5)[0]
        jumps = [
            {
                "idx": int(i),
                "f1_MHz": round(float(f[i] / 1e6), 4),
                "f2_MHz": round(float(f[i + 1] / 1e6), 4),
                "dB1": round(float(s21_db[i]), 3),
                "dB2": round(float(s21_db[i + 1]), 3),
                "delta_dB": round(float(ddb[i]), 3),
                "deg1": round(float(s21_deg[i]), 2),
                "deg2": round(float(s21_deg[i + 1]), 2),
            }
            for i in jump_idx
        ]

        # Estimate group delay above 15 MHz for Thru files
        m_hi = (f >= 15e6) & (f <= 250e6)
        ph_unwrap = np.unwrap(np.deg2rad(s21_deg[m_hi]))
        slope_rad_per_hz = np.polyfit(f[m_hi], ph_unwrap, 1)[0]
        tau_ns = float(-slope_rad_per_hz / (2.0 * np.pi) * 1e9)

        # Band averages (dB)
        def band_med(f1, f2):
            m = (f >= f1) & (f <= f2)
            return round(float(np.median(s21_db[m])), 2) if np.any(m) else None

        rec = {
            "comments": d["comments"],
            "option_line": d["option_line"],
            "n_points": int(len(f)),
            "f_start_MHz": round(float(f[0] / 1e6), 6),
            "f_stop_MHz": round(float(f[-1] / 1e6), 6),
            "df_MHz": round(float(df[0] / 1e6), 6),
            "sweep_type": "LINEAR" if is_linear else ("LOG" if is_log else "IRREGULAR"),
            "nonzero_counts": {"S11": s11_nonzero, "S12": s12_nonzero, "S22": s22_nonzero},
            "s21_passive_le_0dB": passive_s21,
            "s21_max_dB": round(max_db, 3),
            "f_at_max_MHz": round(f_max_db, 3),
            "s21_min_dB": round(min_db, 3),
            "f_at_min_MHz": round(f_min_db, 3),
            "s21_at_0p3MHz_dB": round(float(s21_db[0]), 3),
            "s21_at_10MHz_dB": round(float(s21_db[int(np.argmin(np.abs(f - 10e6)))]), 3),
            "s21_at_50MHz_dB": round(float(s21_db[int(np.argmin(np.abs(f - 50e6)))]), 3),
            "s21_at_100MHz_dB": round(float(s21_db[int(np.argmin(np.abs(f - 100e6)))]), 3),
            "s21_at_200MHz_dB": round(float(s21_db[int(np.argmin(np.abs(f - 200e6)))]), 3),
            "s21_at_300MHz_dB": round(float(s21_db[-1]), 3),
            "group_delay_15_250MHz_ns": round(tau_ns, 3),
            "jumps_gt_2p5dB": jumps[:10],
            "n_jumps_gt_2p5dB": len(jumps),
        }
        audit[fn] = rec
        print(f"\n[{fn}]")
        print(f"  Header: {' | '.join(d['comments'])}  ||  {d['option_line']}")
        print(f"  Freq: {rec['f_start_MHz']} - {rec['f_stop_MHz']} MHz, N={rec['n_points']}, sweep={rec['sweep_type']}, df={rec['df_MHz']} MHz")
        print(f"  Nonzero dummy check: S11={s11_nonzero}, S12={s12_nonzero}, S22={s22_nonzero}  |  |S21|<=0dB: {passive_s21}")
        print(f"  |S21| range: [{rec['s21_min_dB']} dB @ {rec['f_at_min_MHz']} MHz, {rec['s21_max_dB']} dB @ {rec['f_at_max_MHz']} MHz]")
        print(f"  Spot |S21|: 0.3M={rec['s21_at_0p3MHz_dB']}, 10M={rec['s21_at_10MHz_dB']}, 50M={rec['s21_at_50MHz_dB']}, 100M={rec['s21_at_100MHz_dB']}, 200M={rec['s21_at_200MHz_dB']}, 300M={rec['s21_at_300MHz_dB']} dB")
        print(f"  Est. group delay (15-250 MHz): {rec['group_delay_15_250MHz_ns']} ns | Jumps (>2.5 dB): {rec['n_jumps_gt_2p5dB']}")
        for j in rec["jumps_gt_2p5dB"][:5]:
            print(f"    Jump {j['f1_MHz']}->{j['f2_MHz']} MHz: {j['dB1']}->{j['dB2']} dB (Δ={j['delta_dB']} dB), phase {j['deg1']}°->{j['deg2']}°")

    # Cross-file consistency checks
    f0 = parsed[FILES[0]]["freq"]
    all_same_freq = all(np.allclose(parsed[fn]["freq"], f0) for fn in FILES)
    print("\n" + "=" * 96)
    print(f"All 8 files identical frequency grid: {all_same_freq}")

    # Thru1 vs Thru2 symmetry check (C1 and C3)
    for case in ("C1_AlFull", "C3_AC_Edge2"):
        t1 = parsed[f"{case}_Thru1_Open_Raw.s2p"]["s21_db"]
        t2 = parsed[f"{case}_Thru2_Open_Raw.s2p"]["s21_db"]
        diff = t1 - t2
        print(f"{case} Thru1 - Thru2 (dB): mean={np.mean(diff):+.3f}, median={np.median(diff):+.3f}, max|diff|={np.max(np.abs(diff)):.3f} @ {f0[np.argmax(np.abs(diff))]/1e6:.2f} MHz")

    # C3 - C1 quick delta summary
    for meas in ("Thru1", "Thru2", "NEXT", "FEXT"):
        c1 = parsed[f"C1_AlFull_{meas}_Open_Raw.s2p"]["s21_db"]
        c3 = parsed[f"C3_AC_Edge2_{meas}_Open_Raw.s2p"]["s21_db"]
        d_db = c3 - c1
        print(f"C3 - C1 {meas:5s} (dB): 0.3M={d_db[0]:+.2f}, 10M={d_db[int(np.argmin(np.abs(f0-10e6)))]:+.2f}, "
              f"30M={d_db[int(np.argmin(np.abs(f0-30e6)))]:+.2f}, 50M={d_db[int(np.argmin(np.abs(f0-50e6)))]:+.2f}, "
              f"100M={d_db[int(np.argmin(np.abs(f0-100e6)))]:+.2f}, 150M={d_db[int(np.argmin(np.abs(f0-150e6)))]:+.2f}, "
              f"200M={d_db[int(np.argmin(np.abs(f0-200e6)))]:+.2f}, 300M={d_db[-1]:+.2f}")

    # Print first 15 frequency points of C1 & C3 Thru1 and NEXT to inspect low-freq band switch carefully
    print("\n--- LOW-FREQ DETAIL (0.3 to 25 MHz) ---")
    print(f"{'f(MHz)':>8s} | {'C1_T1':>7s} {'C1_T1ph':>8s} | {'C3_T1':>7s} {'C3_T1ph':>8s} | {'C1_NX':>7s} {'C3_NX':>7s} {'dNX':>6s} | {'C1_FX':>7s} {'C3_FX':>7s} {'dFX':>6s}")
    for i in range(18):
        print(f"{f0[i]/1e6:8.3f} | "
              f"{parsed['C1_AlFull_Thru1_Open_Raw.s2p']['s21_db'][i]:7.2f} {parsed['C1_AlFull_Thru1_Open_Raw.s2p']['s21_deg'][i]:8.1f} | "
              f"{parsed['C3_AC_Edge2_Thru1_Open_Raw.s2p']['s21_db'][i]:7.2f} {parsed['C3_AC_Edge2_Thru1_Open_Raw.s2p']['s21_deg'][i]:8.1f} | "
              f"{parsed['C1_AlFull_NEXT_Open_Raw.s2p']['s21_db'][i]:7.2f} {parsed['C3_AC_Edge2_NEXT_Open_Raw.s2p']['s21_db'][i]:7.2f} "
              f"{parsed['C3_AC_Edge2_NEXT_Open_Raw.s2p']['s21_db'][i]-parsed['C1_AlFull_NEXT_Open_Raw.s2p']['s21_db'][i]:+6.2f} | "
              f"{parsed['C1_AlFull_FEXT_Open_Raw.s2p']['s21_db'][i]:7.2f} {parsed['C3_AC_Edge2_FEXT_Open_Raw.s2p']['s21_db'][i]:7.2f} "
              f"{parsed['C3_AC_Edge2_FEXT_Open_Raw.s2p']['s21_db'][i]-parsed['C1_AlFull_FEXT_Open_Raw.s2p']['s21_db'][i]:+6.2f}")

    (OUT_DIR / "task1_audit_summary.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
