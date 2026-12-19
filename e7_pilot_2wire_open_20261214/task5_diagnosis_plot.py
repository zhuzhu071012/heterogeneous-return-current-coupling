# -*- coding: utf-8 -*-
"""Generate 3-panel mechanism diagnosis figure and copy all key figures to Artifact directory."""
from pathlib import Path
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from task1_audit import parse_s2p, DATA_DIR, OUT_DIR
from tc_dg_mtl_2wire_open import TwoWireSeamTCDGModel, z4_to_s2_terminated

ART_DIR = Path(r"C:\Users\DELL\.gemini\antigravity\brain\34f3cddc-da1b-4202-8b1d-416b39f952fd")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))


def main():
    c1_nx_exp = parse_s2p(DATA_DIR / "C1_AlFull_NEXT_Open_Raw.s2p")
    c3_nx_exp = parse_s2p(DATA_DIR / "C3_AC_Edge2_NEXT_Open_Raw.s2p")
    c1_fx_exp = parse_s2p(DATA_DIR / "C1_AlFull_FEXT_Open_Raw.s2p")
    f_exp = c1_nx_exp["freq"]
    f_mhz = f_exp / 1e6

    sim = np.load(OUT_DIR / "tc_dg_2wire_baseline.npz")

    # Compute ng=24 sensitivity traces at 61 points for C_open=1.3 pF (SMA datasheet range 1-1.5 pF)
    f_idx = np.linspace(0, len(f_exp) - 1, 61, dtype=int)
    f_sub = f_exp[f_idx]
    f_sub_mhz = f_sub / 1e6
    m24 = TwoWireSeamTCDGModel(ng=24, n_sub_half=6, wire_h=0.0045, include_pin_L=True)

    C_op = 1.3e-12
    c1_nx_cop, c1_fx_cop = [], []
    c3_nx_rc0, c3_nx_rc5, c3_nx_rc20 = [], [], []
    for f in f_sub:
        yu = 1j * 2.0 * np.pi * f * C_op
        z1 = m24.solve_z4("continuous", f, 2.0e7, 2.0e7)
        c1_nx_cop.append(z4_to_s2_terminated(z1, (0, 2), Y_unused=yu)[1, 0])
        c1_fx_cop.append(z4_to_s2_terminated(z1, (0, 3), Y_unused=yu)[1, 0])
        for rc, arr in [(0.0, c3_nx_rc0), (5.0, c3_nx_rc5), (20.0, c3_nx_rc20)]:
            z3 = m24.solve_z4("edge2", f, 2.0e7, 16500.0, Rc_per_fastener=rc)
            arr.append(z4_to_s2_terminated(z3, (0, 2), Y_unused=yu)[1, 0])

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), dpi=220)
    fig.suptitle("机制诊断总结：223.6 MHz 深谷起源、接触电阻阻尼效应与 50 Ω 端接必要性",
                 fontsize=13.2, fontweight="bold", y=0.99)

    # (a) C1 NEXT null & FEXT peak explained by unmated SMA C_open ~ 1.3 pF
    ax = axes[0]
    ax.plot(f_mhz, c1_nx_exp["s21_db"], "#1D4ED8", lw=2.0, label="实测 C1 NEXT (深谷 223.6 MHz)")
    ax.plot(f_mhz, c1_fx_exp["s21_db"], "#059669", lw=1.8, ls="--", label="实测 C1 FEXT (峰值 273.0 MHz)")
    ax.plot(f_sub_mhz, dB(c1_nx_cop), "#60A5FA", lw=1.8, ls=":", label="仿真 C1 NEXT (计入 SMA C_open=1.3 pF)")
    ax.plot(f_sub_mhz, dB(c1_fx_cop), "#34D399", lw=1.6, ls="-.", label="仿真 C1 FEXT (计入 SMA C_open=1.3 pF)")
    ax.set_title("(a) C1 深谷与 273 MHz 峰值物理验证\n（未校准线损偏移未作人为归一化）", fontsize=10, fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(50, 300)
    ax.set_ylim(-75, -8)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="lower left")

    # (b) C3 NEXT damping by dry-sanded contact resistance Rc (with C_open=1.3 pF)
    ax = axes[1]
    ax.plot(f_mhz, c3_nx_exp["s21_db"], "#DC2626", lw=2.1, label="实测 C3 NEXT (无深谷, 274.5M 峰 -14.6 dB)")
    ax.plot(f_sub_mhz, dB(c3_nx_rc0), "#94A3B8", lw=1.6, ls=":", label="仿真 C3 NEXT (C_open=1.3pF, Rc=0 Ω)")
    ax.plot(f_sub_mhz, dB(c3_nx_rc5), "#F59E0B", lw=1.7, ls="--", label="仿真 C3 NEXT (C_open=1.3pF, Rc=5 Ω)")
    ax.plot(f_sub_mhz, dB(c3_nx_rc20), "#7C3AED", lw=1.7, ls="-.", label="仿真 C3 NEXT (C_open=1.3pF, Rc=20 Ω)")
    ax.set_title("(b) 干磨 CFRP 接触电阻 Rc 对 C3 NEXT 深谷的阻尼\n（与 ΔThru 指示的 ~8–12 Ω 损耗相互印证）", fontsize=10, fontweight="bold")
    ax.set_xlabel("频率 (MHz)")
    ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(50, 300)
    ax.set_ylim(-75, -5)
    ax.grid(True, ls=":", alpha=0.6)
    ax.legend(fontsize=7.6, loc="lower right")

    # (c) Identifiability: OPEN vs 50-OHM matched (log-f across full 0.3-300 MHz!)
    ax = axes[2]
    ax.semilogx(f_mhz, dB(sim["C3_50ohm_NEXT"]) - dB(sim["C1_50ohm_NEXT"]),
                "#047857", lw=2.2, label="仿真 50Ω 匹配 ΔNEXT（全频段 +7.6~+16.6 dB!）")
    ax.semilogx(f_mhz, dB(sim["C3_AlOnlyEdge2_50ohm_NEXT"]) - dB(sim["C1_50ohm_NEXT"]),
                "#10B981", lw=1.5, ls="--", label="仿真 50Ω 仅拼缝几何 ΔNEXT（占主体 +7.4~+8.3 dB）")
    ax.semilogx(f_mhz, dB(sim["C3_open_NEXT"]) - dB(sim["C1_open_NEXT"]),
                "#1D4ED8", lw=1.7, ls="-.", label="仿真 开路 ΔNEXT（<100 MHz 仅 <0.5 dB）")
    ax.semilogx(f_mhz, c3_nx_exp["s21_db"] - c1_nx_exp["s21_db"],
                "#DC2626", lw=1.6, alpha=0.85, label="实测 开路 ΔNEXT（<100 MHz 仅 -0.5 dB）")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(c) 核心辨识力对比：开路端接 vs 50Ω 匹配端接\n（为何下一轮必须加 50Ω 负载 + 校准 + 磁环）", fontsize=10, fontweight="bold")
    ax.set_xlabel("频率 (MHz, 对数轴)")
    ax.set_ylabel("ΔNEXT = C3 − C1 (dB)")
    ax.set_xlim(0.3, 300)
    ax.set_ylim(-20, 28)
    ax.grid(True, which="both", ls=":", alpha=0.55)
    ax.legend(fontsize=7.4, loc="upper left")

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    out_p = OUT_DIR / "fig_task5_mechanism_diagnosis.png"
    fig.savefig(out_p, dpi=220)
    plt.close(fig)

    # Copy all 4 figures into Artifact directory for clean report embedding
    for fn in [
        "fig_task2_thru_comparison.png",
        "fig_task2_crosstalk_comparison.png",
        "fig_task5_zerofit_comparison.png",
        "fig_task4_nonidealities.png",
        "fig_task5_mechanism_diagnosis.png",
    ]:
        shutil.copy2(OUT_DIR / fn, ART_DIR / fn)
    print("Generated diagnosis plot and synced 5 figures to artifact dir.")


if __name__ == "__main__":
    main()
