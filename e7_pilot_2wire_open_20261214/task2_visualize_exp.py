# -*- coding: utf-8 -*-
"""Task 2: Experimental visualization — C1 vs C3 (Thru1, Thru2, NEXT, FEXT) in magnitude, phase, and delta."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from task1_audit import parse_s2p, DATA_DIR, OUT_DIR

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

C1_COL = "#1D4ED8"
C3_COL = "#DC2626"
DIFF_COL = "#047857"
BAND_COL = "#FEF3C7"
NULL_COL = "#FEE2E2"


def load_all():
    out = {}
    for case in ("C1_AlFull", "C3_AC_Edge2"):
        for meas in ("Thru1", "Thru2", "NEXT", "FEXT"):
            out[(case, meas)] = parse_s2p(DATA_DIR / f"{case}_{meas}_Open_Raw.s2p")
    return out


def unwrap_above_switch(freq_mhz, deg):
    """Unwrap phase cleanly above the ~9 MHz VNA band-switch boundary so curves are readable."""
    rad = np.deg2rad(deg)
    unw = np.empty_like(rad)
    m_lo = freq_mhz < 8.5
    m_hi = ~m_lo
    unw[m_lo] = np.unwrap(rad[m_lo])
    unw[m_hi] = np.unwrap(rad[m_hi])
    return np.rad2deg(unw)


def main():
    d = load_all()
    f_mhz = d[("C1_AlFull", "Thru1")]["freq"] / 1e6

    # -------------------------------------------------------------------------
    # FIG 1: Thru1 & Thru2 (Magnitude, Phase, and C3 - C1 Delta)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(3, 2, figsize=(13.5, 10.5), dpi=220, sharex="col")
    fig.suptitle("Task 2 (1/2): 实验实测直通对比 — C1 (全铝整板) vs C3 (Al–CFRP 边缘双短接条, Raw Open)",
                 fontsize=13, fontweight="bold", y=0.98)

    for col_i, meas in enumerate(("Thru1", "Thru2")):
        c1 = d[("C1_AlFull", meas)]
        c3 = d[("C3_AC_Edge2", meas)]

        # Row 0: Magnitude (dB)
        ax = axes[0, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.75, label="VNA ~9 MHz 波段切换(未校准)")
        ax.plot(f_mhz, c1["s21_db"], color=C1_COL, lw=1.7, label=f"C1 全铝整板 ({meas})")
        ax.plot(f_mhz, c3["s21_db"], color=C3_COL, lw=1.7, ls="--", label=f"C3 Al–CFRP 边缘双条 ({meas})")
        ax.set_ylabel("|S21| (dB)")
        ax.set_title(f"{meas} 幅值对比（{'主扰线 SMA1→SMA2' if meas=='Thru1' else '受扰线 SMA3→SMA4'}）", fontweight="bold")
        ax.grid(True, ls=":", alpha=0.6)
        ax.legend(fontsize=8.5, loc="lower left")

        # Row 1: Phase difference (C3 - C1) and wrapped phase
        ax = axes[1, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.75)
        # Wrapped phase difference (removes 13 ns common cable delay!)
        ph_diff = np.angle(c3["s21_cplx"] / c1["s21_cplx"], deg=True)
        ax.plot(f_mhz, ph_diff, color="#7C3AED", lw=1.6, label="相对相位差 ∠S21(C3) − ∠S21(C1)")
        ax.axhline(0, color="gray", lw=0.8, ls="--")
        ax.set_ylabel("相对相位差 (°)")
        ax.set_title(f"{meas} 相对相位差（抵消约 13 ns 公共同轴线时延）", fontsize=10)
        ax.grid(True, ls=":", alpha=0.6)
        ax.legend(fontsize=8.5, loc="best")

        # Row 2: Magnitude Delta (C3 - C1)
        ax = axes[2, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.75)
        delta = c3["s21_db"] - c1["s21_db"]
        ax.plot(f_mhz, delta, color=DIFF_COL, lw=1.7, label=f"Δ{meas} = C3 − C1 (dB)")
        ax.axhline(0, color="gray", lw=0.9, ls="--")
        ax.set_xlabel("频率 (MHz)")
        ax.set_ylabel("Δ|S21| (dB)")
        ax.set_title(f"{meas} 幅值变化量 Δ{meas} = C3 − C1", fontsize=10)
        ax.grid(True, ls=":", alpha=0.6)
        ax.legend(fontsize=8.5, loc="best")

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(OUT_DIR / "fig_task2_thru_comparison.png", dpi=220)
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 2: NEXT & FEXT (Magnitude on Log-f and Linear-f + Relative Phase + Delta)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(3, 2, figsize=(14.0, 11.2), dpi=220)
    fig.suptitle("Task 2 (2/2): 实验实测串扰对比 — C1 (全铝) vs C3 (Al–CFRP 边缘双短接条, Raw Open)",
                 fontsize=13, fontweight="bold", y=0.985)

    for col_i, meas in enumerate(("NEXT", "FEXT")):
        c1 = d[("C1_AlFull", meas)]
        c3 = d[("C3_AC_Edge2", meas)]
        delta = c3["s21_db"] - c1["s21_db"]
        ph_diff = np.angle(c3["s21_cplx"] / c1["s21_cplx"], deg=True)

        # Identify deep-null or near-noise-floor regions
        low_snr = (c1["s21_db"] < -80.0) | (c3["s21_db"] < -80.0)
        # Find local deep null in C1 NEXT around 200-260 MHz
        m_null_c1 = (f_mhz > 180) & (c1["s21_db"] < -40.0)

        # Row 0: Magnitude (log-x for broadband visibility)
        ax = axes[0, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.7, label="VNA ~9 MHz 切换")
        ax.axvspan(0.3, 2.5, color="#E5E7EB", alpha=0.65, label="近噪底区 (<-80 dB)")
        if meas == "NEXT":
            ax.axvspan(195, 255, color=NULL_COL, alpha=0.55, label="C1 深谷区 (相消干涉)")
        ax.semilogx(f_mhz, c1["s21_db"], color=C1_COL, lw=1.8, label=f"C1 全铝 ({meas})")
        ax.semilogx(f_mhz, c3["s21_db"], color=C3_COL, lw=1.8, ls="--", label=f"C3 Al–CFRP ({meas})")
        ax.set_xlim(0.3, 300)
        ax.set_ylabel("|S21| (dB)")
        ax.set_title(f"{meas} 幅值对比（对数频率轴）", fontweight="bold")
        ax.grid(True, which="both", ls=":", alpha=0.55)
        ax.legend(fontsize=8.0, loc="lower right")

        # Row 1: Magnitude (linear-x to clearly inspect 100-300 MHz resonance & null!)
        ax = axes[1, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.7)
        if meas == "NEXT":
            ax.axvspan(195, 255, color=NULL_COL, alpha=0.55)
        ax.plot(f_mhz, c1["s21_db"], color=C1_COL, lw=1.8, label=f"C1 全铝 ({meas})")
        ax.plot(f_mhz, c3["s21_db"], color=C3_COL, lw=1.8, ls="--", label=f"C3 Al–CFRP ({meas})")
        ax.set_xlim(0, 300)
        ax.set_ylabel("|S21| (dB)")
        ax.set_title(f"{meas} 幅值对比（线性频率轴，聚焦 100–300 MHz 谐振与深谷）", fontsize=10)
        ax.grid(True, ls=":", alpha=0.6)
        ax.legend(fontsize=8.2, loc="lower right")

        # Row 2: Delta (C3 - C1) + Relative Phase on twin axis
        ax = axes[2, col_i]
        ax.axvspan(7.5, 10.0, color=BAND_COL, alpha=0.7)
        ax.axvspan(0.3, 2.5, color="#E5E7EB", alpha=0.65)
        if meas == "NEXT":
            ax.axvspan(195, 255, color=NULL_COL, alpha=0.55)
        l1 = ax.plot(f_mhz, delta, color=DIFF_COL, lw=1.8, label=f"Δ{meas} = C3 − C1 (dB)")
        ax.axhline(0, color="gray", lw=0.9, ls="--")
        ax.set_xlim(0, 300)
        ax.set_xlabel("频率 (MHz)")
        ax.set_ylabel(f"Δ{meas} (dB)", color=DIFF_COL)
        ax.tick_params(axis="y", labelcolor=DIFF_COL)
        ax.grid(True, ls=":", alpha=0.6)

        ax2 = ax.twinx()
        l2 = ax2.plot(f_mhz, ph_diff, color="#7C3AED", lw=1.2, alpha=0.8, ls="-.", label="相对相位差 (°)")
        ax2.set_ylabel("∠S21(C3) − ∠S21(C1) (°)", color="#7C3AED")
        ax2.tick_params(axis="y", labelcolor="#7C3AED")
        ax2.set_ylim(-185, 185)
        lines = l1 + l2
        ax.legend(lines, [l.get_label() for l in lines], fontsize=8.0, loc="upper left")
        ax.set_title(f"Δ{meas} = C3 − C1 与相对相位差（阴影区含深谷/噪底，慎直接解读 dB 差）", fontsize=9.8)

    fig.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(OUT_DIR / "fig_task2_crosstalk_comparison.png", dpi=220)
    plt.close(fig)

    # Print detailed high-frequency scan around 150-300 MHz for NEXT & FEXT
    print("=== DETAILED NEXT/FEXT FEATURES (100 - 300 MHz) ===")
    c1_nx = d[("C1_AlFull", "NEXT")]["s21_db"]
    c3_nx = d[("C3_AC_Edge2", "NEXT")]["s21_db"]
    c1_fx = d[("C1_AlFull", "FEXT")]["s21_db"]
    c3_fx = d[("C3_AC_Edge2", "FEXT")]["s21_db"]
    idx_null = np.argmin(c1_nx[f_mhz > 150]) + np.argmax(f_mhz > 150)
    print(f"C1 NEXT local deep null (>150 MHz): {c1_nx[idx_null]:.2f} dB @ {f_mhz[idx_null]:.2f} MHz (C3={c3_nx[idx_null]:.2f} dB, Δ={c3_nx[idx_null]-c1_nx[idx_null]:+.2f} dB)")
    idx_pk_c3_nx = np.argmax(c3_nx)
    idx_pk_c1_fx = np.argmax(c1_fx)
    idx_pk_c3_fx = np.argmax(c3_fx)
    print(f"C3 NEXT max: {c3_nx[idx_pk_c3_nx]:.2f} dB @ {f_mhz[idx_pk_c3_nx]:.2f} MHz (C1={c1_nx[idx_pk_c3_nx]:.2f} dB, Δ={c3_nx[idx_pk_c3_nx]-c1_nx[idx_pk_c3_nx]:+.2f} dB)")
    print(f"C1 FEXT max: {c1_fx[idx_pk_c1_fx]:.2f} dB @ {f_mhz[idx_pk_c1_fx]:.2f} MHz")
    print(f"C3 FEXT max: {c3_fx[idx_pk_c3_fx]:.2f} dB @ {f_mhz[idx_pk_c3_fx]:.2f} MHz")
    print("\nFrequency bands summary (median Δ = C3 - C1 in dB):")
    for f1, f2 in [(2, 8), (10, 50), (50, 100), (100, 150), (150, 200), (200, 250), (250, 300)]:
        m = (f_mhz >= f1) & (f_mhz <= f2)
        print(f"  {f1:3d}-{f2:3d} MHz | ΔThru1={np.median((d[('C3_AC_Edge2','Thru1')]['s21_db']-d[('C1_AlFull','Thru1')]['s21_db'])[m]):+6.2f} | "
              f"ΔThru2={np.median((d[('C3_AC_Edge2','Thru2')]['s21_db']-d[('C1_AlFull','Thru2')]['s21_db'])[m]):+6.2f} | "
              f"ΔNEXT={np.median((c3_nx-c1_nx)[m]):+6.2f} (range [{np.min((c3_nx-c1_nx)[m]):+.1f}, {np.max((c3_nx-c1_nx)[m]):+.1f}]) | "
              f"ΔFEXT={np.median((c3_fx-c1_fx)[m]):+6.2f} (range [{np.min((c3_fx-c1_fx)[m]):+.1f}, {np.max((c3_fx-c1_fx)[m]):+.1f}])")


if __name__ == "__main__":
    main()
