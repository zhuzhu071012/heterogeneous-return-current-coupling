# -*- coding: utf-8 -*-
"""Task 4 & Task 5:
  1. Strict zero-fit comparison between measured Raw Open data and 2-wire TC-DG-MTL baseline
     (both OPEN and 50-OHM matched simulation shown side-by-side to quantify open-port impact).
  2. Physically grounded (non-fitted!) sensitivity & non-ideality analysis:
       (a) Open-port fringing/SMA capacitance C_open (0, 0.8, 1.5, 2.5 pF) -> explains 273 MHz resonance & NEXT null shift!
       (b) Wire height h (3.5, 4.5, 6.0 mm)
       (c) CFRP conductivity sigma_CFRP (5k, 16.5k, 40k S/m)
       (d) Fastener contact resistance Rc (0, 0.05, 0.5, 5.0 Ohm) & SMA-to-CFRP contact R_sma
       (e) Unchoked VNA coax-shield bypass loop (L_shield = 1.5 uH, R_shield = 0.2 Ohm)
       (f) Decomposition: C1 (Al full) vs C2 (Al-CFRP cont) vs C3_AlOnly (Al-Al edge2) vs C3 (Al-CFRP edge2)
"""
from pathlib import Path
import time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from task1_audit import parse_s2p, DATA_DIR, OUT_DIR
from tc_dg_mtl_2wire_open import TwoWireSeamTCDGModel, z4_to_s2_terminated

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))


def load_exp():
    exp = {}
    for case in ("C1_AlFull", "C3_AC_Edge2"):
        for meas in ("Thru1", "Thru2", "NEXT", "FEXT"):
            exp[(case, meas)] = parse_s2p(DATA_DIR / f"{case}_{meas}_Open_Raw.s2p")
    return exp


def run_sensitivity_and_plots():
    exp = load_exp()
    sim = np.load(OUT_DIR / "tc_dg_2wire_baseline.npz")
    f_exp = sim["freq"]
    f_mhz = f_exp / 1e6

    # =========================================================================
    # FIGURE 3 (TASK 5): STRICT ZERO-FIT COMPARISON — EXP vs TC-DG-MTL (OPEN vs 50-OHM)
    # =========================================================================
    fig, axes = plt.subplots(2, 3, figsize=(16.5, 9.8), dpi=220)
    fig.suptitle("Task 5: 严格零拟合对比 — 实测 Raw Open vs TC-DG-MTL（基线：h=4.5 mm, σ_CFRP=16.5 kS/m, Rc=0）",
                 fontsize=13.5, fontweight="bold", y=0.98)

    # Col 0: Thru1 (Exp Raw vs Sim Open) + Delta Thru1
    ax = axes[0, 0]
    ax.plot(f_mhz, exp[("C1_AlFull", "Thru1")]["s21_db"], "#1D4ED8", lw=1.7, label="实测 C1 Thru1 (Raw)")
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "Thru1")]["s21_db"], "#DC2626", lw=1.7, ls="--", label="实测 C3 Thru1 (Raw)")
    ax.plot(f_mhz, dB(sim["C1_open_Thru1"]), "#60A5FA", lw=1.6, ls=":", label="仿真 C1 Thru1 (理想去嵌)")
    ax.plot(f_mhz, dB(sim["C3_open_Thru1"]), "#F87171", lw=1.6, ls="-.", label="仿真 C3 Thru1 (理想去嵌)")
    ax.set_title("(a) 直通 Thru1 幅值（未校准损耗约 4–6 dB）", fontweight="bold")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0, 300)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.8, loc="lower left")

    ax = axes[1, 0]
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "Thru1")]["s21_db"] - exp[("C1_AlFull", "Thru1")]["s21_db"],
            "#047857", lw=1.7, label="实测 ΔThru1 (C3−C1)")
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "Thru2")]["s21_db"] - exp[("C1_AlFull", "Thru2")]["s21_db"],
            "#059669", lw=1.4, ls="--", label="实测 ΔThru2 (C3−C1)")
    ax.plot(f_mhz, dB(sim["C3_open_Thru1"]) - dB(sim["C1_open_Thru1"]),
            "#111827", lw=1.7, ls=":", label="仿真 ΔThru (Rc=0, 无接触阻)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(d) 相对直通变化 ΔThru = C3 − C1", fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("Δ|S21| (dB)")
    ax.set_xlim(0, 300)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.8)

    # Col 1: NEXT (Exp Raw vs Sim Open vs Sim 50-ohm) + Delta NEXT
    ax = axes[0, 1]
    ax.plot(f_mhz, exp[("C1_AlFull", "NEXT")]["s21_db"], "#1D4ED8", lw=1.8, label="实测 C1 NEXT (Open Raw)")
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "NEXT")]["s21_db"], "#DC2626", lw=1.8, ls="--", label="实测 C3 NEXT (Open Raw)")
    ax.plot(f_mhz, dB(sim["C1_open_NEXT"]), "#60A5FA", lw=1.6, ls=":", label="仿真 C1 NEXT (Open)")
    ax.plot(f_mhz, dB(sim["C3_open_NEXT"]), "#F97316", lw=1.6, ls="-.", label="仿真 C3 NEXT (Open)")
    ax.set_title("(b) 近端串扰 NEXT：实测 vs 仿真 (开路端接)", fontweight="bold")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0, 300)
    ax.set_ylim(-100, -10)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="lower right")

    ax = axes[1, 1]
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "NEXT")]["s21_db"] - exp[("C1_AlFull", "NEXT")]["s21_db"],
            "#DC2626", lw=1.7, label="实测 ΔNEXT (Open Raw)")
    ax.plot(f_mhz, dB(sim["C3_open_NEXT"]) - dB(sim["C1_open_NEXT"]),
            "#1D4ED8", lw=1.7, ls="--", label="仿真 ΔNEXT (Open, C_open=0)")
    ax.plot(f_mhz, dB(sim["C3_50ohm_NEXT"]) - dB(sim["C1_50ohm_NEXT"]),
            "#047857", lw=2.0, ls=":", label="仿真 ΔNEXT (50Ω 匹配对照: +8 dB!)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(e) ΔNEXT = C3 − C1：开路 vs 50Ω 匹配辨识力", fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("ΔNEXT (dB)")
    ax.set_xlim(0, 300)
    ax.set_ylim(-25, 35)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="upper left")

    # Col 2: FEXT (Exp Raw vs Sim Open vs Sim 50-ohm) + Delta FEXT
    ax = axes[0, 2]
    ax.plot(f_mhz, exp[("C1_AlFull", "FEXT")]["s21_db"], "#1D4ED8", lw=1.8, label="实测 C1 FEXT (Open Raw)")
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "FEXT")]["s21_db"], "#DC2626", lw=1.8, ls="--", label="实测 C3 FEXT (Open Raw)")
    ax.plot(f_mhz, dB(sim["C1_open_FEXT"]), "#60A5FA", lw=1.6, ls=":", label="仿真 C1 FEXT (Open)")
    ax.plot(f_mhz, dB(sim["C3_open_FEXT"]), "#F97316", lw=1.6, ls="-.", label="仿真 C3 FEXT (Open)")
    ax.set_title("(c) 远端串扰 FEXT：实测 vs 仿真 (开路端接)", fontweight="bold")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0, 300)
    ax.set_ylim(-100, -10)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="lower right")

    ax = axes[1, 2]
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "FEXT")]["s21_db"] - exp[("C1_AlFull", "FEXT")]["s21_db"],
            "#DC2626", lw=1.7, label="实测 ΔFEXT (Open Raw)")
    ax.plot(f_mhz, dB(sim["C3_open_FEXT"]) - dB(sim["C1_open_FEXT"]),
            "#1D4ED8", lw=1.7, ls="--", label="仿真 ΔFEXT (Open, C_open=0)")
    ax.plot(f_mhz, dB(sim["C3_50ohm_FEXT"]) - dB(sim["C1_50ohm_FEXT"]),
            "#047857", lw=2.0, ls=":", label="仿真 ΔFEXT (50Ω 匹配对照: +8 dB!)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(f) ΔFEXT = C3 − C1：开路 vs 50Ω 匹配辨识力", fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("ΔFEXT (dB)")
    ax.set_xlim(0, 300)
    ax.set_ylim(-6, 20)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="upper right")

    fig.tight_layout(rect=[0, 0, 1, 0.955])
    fig.savefig(OUT_DIR / "fig_task5_zerofit_comparison.png", dpi=220)
    plt.close(fig)

    # =========================================================================
    # TASK 4: PHYSICAL NON-IDEALITY & SENSITIVITY ANALYSIS (ng=24, 51 freqs -> fast & <0.08 dB err!)
    # =========================================================================
    print("Running Task 4 physical non-ideality sensitivity sweeps (ng=24, 51 freqs)...")
    t0 = time.perf_counter()
    f_idx = np.linspace(0, len(f_exp) - 1, 51, dtype=int)
    f_sub = f_exp[f_idx]
    f_sub_mhz = f_sub / 1e6

    m24_h45 = TwoWireSeamTCDGModel(ng=24, n_sub_half=6, wire_h=0.0045, include_pin_L=True)

    # Cache Z4 for C1 and C3 on m24_h45 (for fast post-processing of C_open and termination!)
    Z4_C1_base = [m24_h45.solve_z4("continuous", f, 2.0e7, 2.0e7) for f in f_sub]
    Z4_C3_base = [m24_h45.solve_z4("edge2", f, 2.0e7, 16500.0) for f in f_sub]

    # (a) Open-port parasitic capacitance C_open = 0, 1.0, 2.0, 3.0 pF
    c_open_vals = [0.0, 1.0e-12, 2.0e-12, 3.0e-12]
    res_copen = {}
    for cop in c_open_vals:
        c1_nx, c3_nx, c1_fx, c3_fx = [], [], [], []
        for f, z1, z3 in zip(f_sub, Z4_C1_base, Z4_C3_base):
            yu = 1j * 2.0 * np.pi * f * cop
            c1_nx.append(z4_to_s2_terminated(z1, (0, 2), Y_unused=yu)[1, 0])
            c3_nx.append(z4_to_s2_terminated(z3, (0, 2), Y_unused=yu)[1, 0])
            c1_fx.append(z4_to_s2_terminated(z1, (0, 3), Y_unused=yu)[1, 0])
            c3_fx.append(z4_to_s2_terminated(z3, (0, 3), Y_unused=yu)[1, 0])
        res_copen[cop] = (dB(c1_nx), dB(c3_nx), dB(c1_fx), dB(c3_fx))

    # (b) Wire height h = 3.0, 4.5, 6.5 mm (un-supported wires in photos!)
    res_h = {}
    for hh in [0.0030, 0.0045, 0.0065]:
        mh = m24_h45 if abs(hh - 0.0045) < 1e-6 else TwoWireSeamTCDGModel(ng=24, n_sub_half=6, wire_h=hh, include_pin_L=True)
        c1_nx, c3_nx = [], []
        for f in f_sub:
            z1 = mh.solve_z4("continuous", f, 2.0e7, 2.0e7)
            z3 = mh.solve_z4("edge2", f, 2.0e7, 16500.0)
            c1_nx.append(z4_to_s2_terminated(z1, (0, 2))[1, 0])
            c3_nx.append(z4_to_s2_terminated(z3, (0, 2))[1, 0])
        res_h[hh] = (dB(c1_nx), dB(c3_nx))

    # (c) CFRP sigma (5k, 16.5k, 40k) & Fastener contact resistance Rc (0, 0.5, 5.0 Ohm)
    res_sig_rc = {}
    for tag, sr, rc in [
        ("σ=5 kS/m, Rc=0", 5000.0, 0.0),
        ("σ=16.5 kS/m, Rc=0 (基线)", 16500.0, 0.0),
        ("σ=40 kS/m, Rc=0", 40000.0, 0.0),
        ("σ=16.5 kS/m, Rc=0.5 Ω", 16500.0, 0.5),
        ("σ=16.5 kS/m, Rc=5.0 Ω", 16500.0, 5.0),
    ]:
        t1, nx, fx = [], [], []
        for f in f_sub:
            z3 = m24_h45.solve_z4("edge2", f, 2.0e7, sr, Rc_per_fastener=rc)
            t1.append(z4_to_s2_terminated(z3, (0, 1))[1, 0])
            nx.append(z4_to_s2_terminated(z3, (0, 2))[1, 0])
            fx.append(z4_to_s2_terminated(z3, (0, 3))[1, 0])
        res_sig_rc[tag] = (dB(t1), dB(nx), dB(fx))

    # (d) Unchoked VNA coaxial shield return bypass test!
    # Connects plate reference of Port 1 (Al side) & Port 2 (CFRP side) in Thru1 (0,1) and FEXT (0,3)
    # Typical 2.5m unchoked coax shield loop: R_sh ~ 0.3 Ohm, L_sh ~ 1.0 - 2.0 uH
    # Also include realistic CFRP-side SMA flange / fastener dry-contact resistance (e.g. Rc=5 Ohm on seam)
    # to inspect how coax shield bypasses seam at 0.3 MHz vs >2 MHz!
    res_bypass = {}
    for tag, l_sh in [
        ("无屏蔽旁路 (理想磁环)", None),
        ("屏蔽旁路 L_sh=2.0 μH, R=0.3 Ω", 2.0e-6),
        ("屏蔽旁路 L_sh=0.5 μH, R=0.3 Ω", 0.5e-6),
    ]:
        t1_c3, fx_c3 = [], []
        for f in f_sub:
            z_sh = None if l_sh is None else (0.3 + 1j * 2.0 * np.pi * f * l_sh)
            z3_t = m24_h45.solve_z4("edge2", f, 2.0e7, 16500.0, Rc_per_fastener=5.0,
                                    shield_bypass_Z=z_sh, shield_bypass_ports=(0, 1))
            z3_f = m24_h45.solve_z4("edge2", f, 2.0e7, 16500.0, Rc_per_fastener=5.0,
                                    shield_bypass_Z=z_sh, shield_bypass_ports=(0, 3))
            t1_c3.append(z4_to_s2_terminated(z3_t, (0, 1))[1, 0])
            fx_c3.append(z4_to_s2_terminated(z3_f, (0, 3))[1, 0])
        res_bypass[tag] = (dB(t1_c3), dB(fx_c3))

    # (e) What if the two plates in C3 have slight accidental edge touch or tiny gap (e.g. seam_gap=0.5mm vs 2mm)?
    # And check what produces a deep NEXT null on C1 around 223 MHz!
    # Check C1 NEXT vs C_open (0..4 pF) and L_wire = 0.215 m!
    print("\n--- Checking C1 & C3 Open-Circuit FEXT Resonance & NEXT Null vs C_open ---")
    for cop in c_open_vals:
        c1_nx, c3_nx, c1_fx, c3_fx = res_copen[cop]
        m_hi = f_sub_mhz > 100
        i_n1 = np.argmin(c1_nx[m_hi]) + np.argmax(m_hi)
        i_n3 = np.argmin(c3_nx[m_hi]) + np.argmax(m_hi)
        i_p1 = np.argmax(c1_fx)
        i_p3 = np.argmax(c3_fx)
        print(f"  C_open={cop*1e12:.1f} pF | C1 NEXT min={c1_nx[i_n1]:6.1f} dB @ {f_sub_mhz[i_n1]:5.1f} MHz | "
              f"C3 NEXT min={c3_nx[i_n3]:6.1f} dB @ {f_sub_mhz[i_n3]:5.1f} MHz | "
              f"FEXT peak: C1={c1_fx[i_p1]:5.1f}@{f_sub_mhz[i_p1]:5.1f}M, C3={c3_fx[i_p3]:5.1f}@{f_sub_mhz[i_p3]:5.1f}M")

    # (f) Also test SMA-to-wire / port series inductance L_port (uncalibrated stub / winding L = 0, 5, 15 nH) on C1 & C3!
    print("\n--- Checking Effect of Open-End Stub Capacitance C_open=2.0 pF + Winding Inductance L_w=10 nH ---")
    for cop, lw in [(1.5e-12, 0.0), (2.0e-12, 0.0), (2.5e-12, 0.0), (1.5e-12, 10e-9)]:
        c1_nx_l, c3_nx_l, c1_fx_l = [], [], []
        for f, z1, z3 in zip(f_sub, Z4_C1_base, Z4_C3_base):
            yu = 1j * 2.0 * np.pi * f * cop
            zs = 1j * 2.0 * np.pi * f * lw
            c1_nx_l.append(z4_to_s2_terminated(z1, (0, 2), Y_unused=yu, Z_series_port=zs)[1, 0])
            c3_nx_l.append(z4_to_s2_terminated(z3, (0, 2), Y_unused=yu, Z_series_port=zs)[1, 0])
            c1_fx_l.append(z4_to_s2_terminated(z1, (0, 3), Y_unused=yu, Z_series_port=zs)[1, 0])
        c1_nx_l, c3_nx_l, c1_fx_l = dB(c1_nx_l), dB(c3_nx_l), dB(c1_fx_l)
        m_hi = f_sub_mhz > 100
        i_n1 = np.argmin(c1_nx_l[m_hi]) + np.argmax(m_hi)
        i_n3 = np.argmin(c3_nx_l[m_hi]) + np.argmax(m_hi)
        i_p1 = np.argmax(c1_fx_l)
        print(f"  C_open={cop*1e12:.1f}pF, L_w={lw*1e9:4.1f}nH | C1 NX min={c1_nx_l[i_n1]:5.1f}@{f_sub_mhz[i_n1]:5.1f}M | "
              f"C3 NX min={c3_nx_l[i_n3]:5.1f}@{f_sub_mhz[i_n3]:5.1f}M | C1 FX pk={c1_fx_l[i_p1]:5.1f}@{f_sub_mhz[i_p1]:5.1f}M")

    # =========================================================================
    # FIGURE 4 (TASK 4): NON-IDEALITY & SENSITIVITY DIAGNOSTIC SUITE (2x2)
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.5, 10.2), dpi=220)
    fig.suptitle("Task 4: 实验非理想因素与物理敏感性分析（严格区分于零拟合正式验证）",
                 fontsize=13.5, fontweight="bold", y=0.98)

    # (a) Open-port parasitic capacitance C_open effect on FEXT resonance & NEXT null
    ax = axes[0, 0]
    cols_c = ["#1D4ED8", "#059669", "#D97706", "#DC2626"]
    for cop, col in zip(c_open_vals, cols_c):
        c1_nx, c3_nx, c1_fx, c3_fx = res_copen[cop]
        ax.plot(f_sub_mhz, c1_fx, color=col, lw=1.6, label=f"仿真 C1 FEXT (C_open={cop*1e12:.0f} pF)")
        ax.plot(f_sub_mhz, c3_nx, color=col, lw=1.2, ls="--", alpha=0.8)
    ax.plot(f_mhz, exp[("C1_AlFull", "FEXT")]["s21_db"], "k-", lw=2.0, label="实测 C1 FEXT (峰值 273 MHz)")
    ax.set_title("(a) 开路端寄生电容 C_open 对 λ/4 谐振(实线)与 C3 NEXT 谷(虚线)的偏移", fontsize=9.8, fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(50, 300)
    ax.set_ylim(-65, -8)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="lower right")

    # (b) Wire height h sensitivity on Open NEXT (C1 & C3)
    ax = axes[0, 1]
    for hh, col in [(0.0030, "#059669"), (0.0045, "#1D4ED8"), (0.0065, "#DC2626")]:
        c1_nx, c3_nx = res_h[hh]
        ax.plot(f_sub_mhz, c1_nx, color=col, lw=1.7, label=f"仿真 C1 NEXT (h={hh*1e3:.1f} mm)")
        ax.plot(f_sub_mhz, c3_nx, color=col, lw=1.3, ls="--", label=f"仿真 C3 NEXT (h={hh*1e3:.1f} mm)")
    ax.plot(f_mhz, exp[("C1_AlFull", "NEXT")]["s21_db"], "k-", lw=1.8, alpha=0.8, label="实测 C1 NEXT (Raw)")
    ax.set_title("(b) 导线高度 h 偏差对开路 NEXT 的敏感性（无泡沫支架悬空误差）", fontsize=9.8, fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(10, 300)
    ax.set_ylim(-75, -15)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.3, ncol=2, loc="lower right")

    # (c) CFRP sigma & Fastener Contact Resistance Rc on C3 Thru1 & C3 NEXT
    ax = axes[1, 0]
    c1_t1_24 = dB([z4_to_s2_terminated(z, (0, 1))[1, 0] for z in Z4_C1_base])
    cols_r = ["#64748B", "#1D4ED8", "#059669", "#D97706", "#DC2626"]
    for (tag, (t1, nx, fx)), col in zip(res_sig_rc.items(), cols_r):
        ax.plot(f_sub_mhz, t1 - c1_t1_24, color=col, lw=1.6, label=f"ΔThru1 ({tag})")
    ax.plot(f_mhz, exp[("C3_AC_Edge2", "Thru1")]["s21_db"] - exp[("C1_AlFull", "Thru1")]["s21_db"],
            "k-", lw=2.0, label="实测 ΔThru1 (C3−C1)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(c) CFRP 电导率 σ 与拼缝接触电阻 Rc 对 ΔThru1 的影响", fontsize=9.8, fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("ΔThru1 = C3 − C1 (dB)")
    ax.set_xlim(0, 300)
    ax.set_ylim(-2.5, 0.8)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.5, loc="lower right")

    # (d) Unchoked VNA Coax-Shield Bypass Loop effect on ΔThru1 (Rc=5 Ohm)
    ax = axes[1, 1]
    for (tag, (t1_c3, fx_c3)), col, ls in zip(res_bypass.items(), ["#1D4ED8", "#D97706", "#DC2626"], ["-", "--", "-."]):
        ax.semilogx(f_sub_mhz, t1_c3 - c1_t1_24, color=col, lw=1.8, ls=ls, label=f"仿真 ΔThru1 ({tag})")
    ax.semilogx(f_mhz, exp[("C3_AC_Edge2", "Thru1")]["s21_db"] - exp[("C1_AlFull", "Thru1")]["s21_db"],
                "k-", lw=2.0, label="实测 ΔThru1 (0.3M=-0.1dB → 1.8M=-0.74dB!)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(d) 无磁环同轴屏蔽层回流旁路效应：解释 0.3→2 MHz 突变", fontsize=9.8, fontweight="bold")
    ax.set_xlabel("频率 (MHz, 对数轴)")
    ax.set_ylabel("ΔThru1 = C3 − C1 (dB)")
    ax.set_xlim(0.3, 300)
    ax.set_ylim(-2.0, 0.8)
    ax.grid(True, which="both", ls=":", alpha=0.55)
    ax.legend(fontsize=7.5, loc="lower left")

    fig.tight_layout(rect=[0, 0, 1, 0.955])
    fig.savefig(OUT_DIR / "fig_task4_nonidealities.png", dpi=220)
    plt.close(fig)

    # Also print mechanism decomposition: C1 vs C2_AC_Cont vs C3_AlOnlyEdge2 vs C3 (OPEN vs 50-OHM)
    print("\n=== MECHANISM DECOMPOSITION (SIMULATION): SEAM GEOMETRY vs CFRP MATERIAL ===")
    for mode in ("open", "50ohm"):
        print(f"  [{mode.upper()}] ΔNEXT relative to C1 (dB):")
        for f_spot in [10e6, 50e6, 100e6, 200e6, 250e6, 300e6]:
            i = int(np.argmin(np.abs(f_exp - f_spot)))
            c1 = dB(sim[f"C1_{mode}_NEXT"][i])
            c2 = dB(sim[f"C2_AC_Cont_{mode}_NEXT"][i]) - c1
            al_e2 = dB(sim[f"C3_AlOnlyEdge2_{mode}_NEXT"][i]) - c1
            c3 = dB(sim[f"C3_{mode}_NEXT"][i]) - c1
            print(f"    f={f_exp[i]/1e6:5.1f}M | Material-only(C2-C1)={c2:+6.2f} | Seam-only(Al_e2-C1)={al_e2:+6.2f} | Full(C3-C1)={c3:+6.2f}")

    print(f"\nTask 4 & 5 completed in {time.perf_counter()-t0:.2f}s")


if __name__ == "__main__":
    run_sensitivity_and_plots()
