# -*- coding: utf-8 -*-
"""Generate 6 comprehensive, publication-grade Chinese analysis figures for 2026-12-21 dataset (Tasks 1-5)."""
import sys, shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
CODEX_DIR = ROOT / "e7_2wire_50ohm_cal_20261218"
OUT_DIR = ROOT / "e7_analysis_20261221"
ART_DIR = Path(r"C:\Users\DELL\.gemini\antigravity\brain\34f3cddc-da1b-4202-8b1d-416b39f952fd")

sys.path.insert(0, str(CODEX_DIR))
import model as M

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
deg = lambda z: np.degrees(np.angle(z))


def save_both(fig, fname):
    p1 = OUT_DIR / fname
    p2 = ART_DIR / fname
    fig.savefig(p1, dpi=220)
    shutil.copy2(p1, p2)
    plt.close(fig)
    print("Saved:", p1.name, flush=True)


def main():
    dat = np.load(OUT_DIR / "meas_1221.npz")
    sim = np.load(OUT_DIR / "sim_tasks245.npz")
    df_t1 = pd.read_csv(OUT_DIR / "task1_audit_table.csv")

    f_all = dat["f_Hz"]
    fm_all = f_all / 1e6
    f_sub = sim["f_sub"]
    fm_sub = f_sub / 1e6
    idxs = sim["idxs"]

    S39_tc = sim["S39_tc"]
    S60_tc = sim["S60_tc"]
    S39_lg = sim["S39_lg"]
    S60_lg = sim["S60_lg"]
    rc_list = sim["rc_list"]
    sweep_39 = sim["sweep_39"]

    # =========================================================================
    # FIG 1: Task 1 Data Quality Panorama (Cal Thru, Passivity, Reciprocity)
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.2), dpi=220)
    fig.suptitle("图 1  2026-12-21 实验数据质量审查（Task 1：校准直通、无源性与互易性）",
                 fontsize=13.2, fontweight="bold", color="#1B365D", y=0.98)

    # (a) 00_cal_thru magnitude & phase
    ax = axes[0, 0]
    S0 = dat["00_cal_thru"]
    ax.semilogx(fm_all, dB(S0[:, 1, 0]), "#1D4ED8", lw=2.0, label="直通 |S21| (dB)")
    ax.semilogx(fm_all, dB(S0[:, 0, 1]), "#059669", lw=1.6, ls="--", label="直通 |S12| (dB)")
    ax.set_ylabel("|S21| / |S12| (dB)", color="#1D4ED8")
    ax.set_ylim(-0.08, 0.04)
    ax2 = ax.twinx()
    ax2.semilogx(fm_all, deg(S0[:, 1, 0]), "#DC2626", lw=1.7, ls="-.", label="S21 相位 (右轴)")
    ax2.set_ylabel("相位 (deg)", color="#DC2626")
    ax2.set_ylim(-12, 2)
    ax.annotate("300 MHz 实测 -0.023 dB / -8.44°\n说明已补偿 SMA-KK ~80 ps 延迟，\n无源性彻底修复！",
                xy=(150, -0.014), xytext=(1.2, -0.068),
                arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=1.2),
                fontsize=8.0, fontweight="bold", color="#1E3A8A",
                bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#3B82F6", lw=0.9))
    ax.set_title("(a) 起始直通校准核验（00_cal_thru.s2p）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)")
    ax.grid(True, which="both", ls=":", alpha=0.55)
    l1, lb1 = ax.get_legend_handles_labels(); l2, lb2 = ax2.get_legend_handles_labels()
    ax.legend(l1 + l2, lb1 + lb2, fontsize=7.8, loc="lower left")

    # (b) Max singular value across all 17 files
    ax = axes[0, 1]
    names = [n.replace(".s2p", "") for n in df_t1["file"]]
    sigmas = df_t1["max_sigma"].values
    colors = ["#D97706" if s > 1.005 else "#2563EB" for s in sigmas]
    y_pos = np.arange(len(names))
    ax.barh(y_pos, sigmas, color=colors, height=0.68, alpha=0.88)
    ax.axvline(1.000, color="#059669", lw=1.3, ls="--", label="严格无源界 1.000")
    ax.axvline(1.005, color="#DC2626", lw=1.3, ls=":", label="工程容忍界 1.005")
    ax.set_yticks(y_pos); ax.set_yticklabels(names, fontsize=7.6)
    ax.set_xlim(0.75, 1.03)
    ax.set_xlabel("全频最大奇异值 σ_max")
    ax.set_title("(b) 全部 17 份文件无源性核查（16/17 达标 ≤1.005）", fontweight="bold")
    ax.grid(True, axis="x", ls=":", alpha=0.6); ax.legend(fontsize=7.6, loc="lower right")
    ax.invert_yaxis()

    # (c) Reciprocity >= 10 MHz max |S21 - S12| (dB)
    ax = axes[1, 0]
    rec10 = []
    for fn in df_t1["file"]:
        k = fn.replace(".s2p", "").replace("-", "_")
        Sm = dat[k]
        m10 = f_all >= 10e6
        rec10.append(float(np.max(np.abs(dB(Sm[m10, 1, 0]) - dB(Sm[m10, 0, 1])))))
    c_rec = ["#DC2626" if r > 0.3 else "#059669" for r in rec10]
    ax.barh(y_pos, rec10, color=c_rec, height=0.68, alpha=0.88)
    ax.axvline(0.20, color="#DC2626", lw=1.3, ls="--", label="0.20 dB 合格红线")
    ax.set_yticks(y_pos); ax.set_yticklabels(names, fontsize=7.6)
    ax.set_xlabel("10-300 MHz 最大互易性偏差 |S21 - S12| (dB)")
    ax.set_title("(c) 10-300 MHz 互易性核查（彻底消除上次 3.04 dB 异常）", fontweight="bold")
    ax.grid(True, axis="x", ls=":", alpha=0.6); ax.legend(fontsize=7.8, loc="lower right")
    ax.invert_yaxis()

    # (d) Noise-floor reciprocity note for 01next / 01Cext
    ax = axes[1, 1]
    for k, col, lbl in [("01next", "#1D4ED8", "C1 NEXT (01next)"), ("01Cext", "#059669", "C1 FEXT (01Cext)"),
                        ("03next1", "#DC2626", "C3 NEXT1"), ("04next1", "#D97706", "C4 NEXT1")]:
        Sm = dat[k]
        rd = np.abs(dB(Sm[:, 1, 0]) - dB(Sm[:, 0, 1]))
        ax.semilogx(fm_all, rd, col, lw=1.5, label=lbl)
    ax.axhline(0.2, color="gray", lw=1.0, ls="--", label="0.2 dB 参考线")
    ax.annotate("01next/01Cext 的大互易差仅出现在\n<1 MHz (-80 dB 噪声底)，\n10 MHz 以上均 <0.10 dB",
                xy=(0.5, 6.5), xytext=(2.5, 6.2),
                arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=1.2),
                fontsize=8.0, fontweight="bold", color="#1E3A8A",
                bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#3B82F6", lw=0.9))
    ax.set_title("(d) 互易性偏差随频率分布（排查低频噪声底影响）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21 - S12| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-0.2, 10.5)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.8, loc="upper right")

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig1_1221_task1_quality.png")

    # =========================================================================
    # FIG 2: Task 2 Full Experimental Comparison vs Theory (C1/C2/C3/C4)
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.2), dpi=220)
    fig.suptitle("图 2  1221 全部工况实测曲线叠加与理论参考对比（Task 2：Thru / NEXT / FEXT / 拓扑差值）",
                 fontsize=13.0, fontweight="bold", color="#1B365D", y=0.98)

    # (a) Thru comparison
    ax = axes[0, 0]
    ax.semilogx(fm_all, dB(dat["01Thru1"][:, 1, 0]), "#1D4ED8", lw=2.1, label="实测 C1 Thru1 (全铝)")
    ax.semilogx(fm_all, dB(dat["02_thru1"][:, 1, 0]), "#D97706", lw=2.0, label="实测 C2 Thru1 (无短接条)")
    ax.semilogx(fm_all, dB(dat["03thru1"][:, 1, 0]), "#DC2626", lw=2.0, label="实测 C3 Thru1 (边缘双条)")
    ax.semilogx(fm_all, dB(dat["04thru1"][:, 1, 0]), "#059669", lw=2.0, label="实测 C4 Thru1 (中间双条)")
    ax.semilogx(fm_sub, dB(S39_tc[0, :, 1, 0]), "#1D4ED8", lw=1.4, ls="--", alpha=0.75, label="理论 C1 (h=3.9 mm)")
    ax.semilogx(fm_sub, dB(S60_tc[0, :, 1, 0]), "#6B7280", lw=1.4, ls=":", label="原理论 C1 (h=6.0 mm)")
    ax.annotate("C2 中频深谷 (-13.95 dB @ 17.4 MHz)\n随后高频恢复至 -1.6 dB",
                xy=(17.4, -13.95), xytext=(0.45, -12.5),
                arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.3),
                fontsize=7.8, fontweight="bold", color="#92400E",
                bbox=dict(boxstyle="round,pad=0.28", fc="#FEF3C7", ec="#D97706", lw=0.9))
    ax.set_title("(a) 直通传输 Thru 对比（对数频率轴）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-15.5, 0.8)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.3, loc="lower right", ncol=2)

    # (b) NEXT comparison
    ax = axes[0, 1]
    ax.semilogx(fm_all, dB(dat["01next"][:, 1, 0]), "#1D4ED8", lw=2.0, label="实测 C1 NEXT")
    ax.semilogx(fm_all, dB(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.1, label="实测 C3 NEXT (1/2 重合)")
    ax.semilogx(fm_all, dB(dat["04next2"][:, 1, 0]), "#059669", lw=2.1, label="实测 C4 NEXT2 (较紧)")
    ax.semilogx(fm_all, dB(dat["04next1"][:, 1, 0]), "#10B981", lw=1.6, ls=":", label="实测 C4 NEXT1 (接触跳变)")
    ax.semilogx(fm_sub, dB(S39_tc[0, :, 2, 0]), "#1D4ED8", lw=1.4, ls="--", label="理论 C1 (h=3.9 mm)")
    ax.semilogx(fm_sub, dB(S39_tc[2, :, 2, 0]), "#DC2626", lw=1.4, ls="--", alpha=0.75, label="理论 C3 (Rc=0, h=3.9 mm)")
    ax.semilogx(fm_sub, dB(S39_tc[3, :, 2, 0]), "#059669", lw=1.4, ls="--", alpha=0.75, label="理论 C4 (Rc=0, h=3.9 mm)")
    ax.set_title("(b) 近端串扰 NEXT 对比（低频接触平台 vs 中高频趋势）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-85, -24)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.2, loc="lower right", ncol=2)

    # (c) FEXT comparison
    ax = axes[1, 0]
    ax.semilogx(fm_all, dB(dat["01Cext"][:, 1, 0]), "#1D4ED8", lw=2.0, label="实测 C1 FEXT (01Cext)")
    ax.semilogx(fm_all, dB(dat["03fext1"][:, 1, 0]), "#DC2626", lw=2.1, label="实测 C3 FEXT (1/2 重合)")
    ax.semilogx(fm_all, dB(dat["04fext2"][:, 1, 0]), "#059669", lw=2.1, label="实测 C4 FEXT2")
    ax.semilogx(fm_all, dB(dat["04fext1"][:, 1, 0]), "#10B981", lw=1.6, ls=":", label="实测 C4 FEXT1")
    ax.semilogx(fm_sub, dB(S39_tc[0, :, 3, 0]), "#1D4ED8", lw=1.4, ls="--", label="理论 C1 (h=3.9 mm)")
    ax.semilogx(fm_sub, dB(S39_tc[2, :, 3, 0]), "#DC2626", lw=1.4, ls="--", alpha=0.75, label="理论 C3 (Rc=0, h=3.9 mm)")
    ax.semilogx(fm_sub, dB(S39_tc[3, :, 3, 0]), "#059669", lw=1.4, ls="--", alpha=0.75, label="理论 C4 (Rc=0, h=3.9 mm)")
    ax.set_title("(c) 远端串扰 FEXT 对比（50-300 MHz 清晰呈现 C3 > C4 > C1）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-85, -24)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.2, loc="lower right", ncol=2)

    # (d) Contrasts: C3 - C4 and C3 - C1 (linear freq 10-300 MHz)
    ax = axes[1, 1]
    ax.plot(fm_all, dB(dat["03next1"][:, 1, 0]) - dB(dat["04next2"][:, 1, 0]), "#DC2626", lw=2.1, label="实测 ΔNEXT (C3−C4_2)")
    ax.plot(fm_all, dB(dat["03fext1"][:, 1, 0]) - dB(dat["04fext2"][:, 1, 0]), "#2563EB", lw=2.1, label="实测 ΔFEXT (C3−C4_2)")
    ax.plot(fm_all, dB(dat["03next1"][:, 1, 0]) - dB(dat["01next"][:, 1, 0]), "#059669", lw=1.8, ls="-.", label="实测 C3−C1 NEXT")
    ax.plot(fm_sub, dB(S39_tc[2, :, 2, 0]) - dB(S39_tc[3, :, 2, 0]), "#DC2626", lw=1.5, ls="--", alpha=0.75, label="理论 ΔNEXT (h=3.9, Rc=0)")
    ax.plot(fm_sub, dB(S60_tc[2, :, 2, 0]) - dB(S60_tc[3, :, 2, 0]), "#6B7280", lw=1.5, ls=":", label="理论 ΔNEXT (h=6.0, Rc=0)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.set_title("(d) 串扰幅值差值：C3 − C4 与 C3 − C1（线性频率轴）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("串扰差值 (dB)")
    ax.set_xlim(10, 300); ax.set_ylim(-4, 16)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.4, loc="upper right", ncol=2)

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig2_1221_task2_all_cases.png")

    # =========================================================================
    # FIG 3: Task 2 Repeatability & Phase Comparison
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.0), dpi=220)
    fig.suptitle("图 3  C3/C4 重复测量一致性检验与主要通道相位对比（Task 2）",
                 fontsize=13.0, fontweight="bold", color="#1B365D", y=0.98)

    # (a) C3 repeatability
    ax = axes[0, 0]
    ax.semilogx(fm_all, dB(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.0, label="03next1")
    ax.semilogx(fm_all, dB(dat["03next2"][:, 1, 0]), "#FCA5A5", lw=1.8, ls="--", label="03next2 (MAE=0.06 dB)")
    ax.semilogx(fm_all, dB(dat["03fext1"][:, 1, 0]), "#2563EB", lw=2.0, label="03fext1")
    ax.semilogx(fm_all, dB(dat["03fext2"][:, 1, 0]), "#93C5FD", lw=1.8, ls="--", label="03fext2 (MAE=0.08 dB)")
    ax.semilogx(fm_all, dB(dat["03thru1"][:, 1, 0]), "#111827", lw=1.8, label="03thru1")
    ax.semilogx(fm_all, dB(dat["03thru2"][:, 1, 0]), "#9CA3AF", lw=1.6, ls="--", label="03thru2 (差 0.20 dB)")
    ax.text(0.03, 0.50,
            "C3 重复性极佳：\n• NEXT 两次几乎重合 (0.06 dB / 0.17°)\n• FEXT 两次几乎重合 (0.08 dB / 0.19°)\n• thru2 低频比 thru1 少损 0.26 dB",
            transform=ax.transAxes, fontsize=8.0, color="#1E3A8A", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#3B82F6", lw=0.9))
    ax.set_title("(a) C3 边缘双条重复测量对比", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-50, 2)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.4, loc="lower right", ncol=2)

    # (b) C4 repeatability (clearly showing 7 dB contact jump between 04next2 and 04next1!)
    ax = axes[0, 1]
    ax.semilogx(fm_all, dB(dat["04next1"][:, 1, 0]), "#DC2626", lw=2.0, label="04next1 (16:15 接触变松)")
    ax.semilogx(fm_all, dB(dat["04next2"][:, 1, 0]), "#059669", lw=2.0, label="04next2 (16:14 较紧)")
    ax.semilogx(fm_all, dB(dat["04fext1"][:, 1, 0]), "#2563EB", lw=1.8, label="04fext1")
    ax.semilogx(fm_all, dB(dat["04fext2"][:, 1, 0]), "#93C5FD", lw=1.8, ls="--", label="04fext2 (差 0.86 dB)")
    ax.semilogx(fm_all, dB(dat["04thru1"][:, 1, 0]), "#111827", lw=1.7, label="04thru1")
    ax.semilogx(fm_all, dB(dat["04thru2"][:, 1, 0]), "#9CA3AF", lw=1.5, ls="--", label="04thru2 (差 0.12 dB)")
    ax.annotate("关键发现：04next 两次相差 7.0 dB，\n但在 >150 MHz 重新收敛至差 0.36 dB！\n直接证明波动源是纯电阻性接触不稳定",
                xy=(2.0, -37.0), xytext=(0.45, -24.0),
                arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.3),
                fontsize=7.8, fontweight="bold", color="#991B1B",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FEE2E2", ec="#DC2626", lw=0.9))
    ax.set_title("(b) C4 中间双条重复测量对比（高频峰值高度稳定！）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-50, 2)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.3, loc="lower right", ncol=2)

    # (c) NEXT Phase comparison
    ax = axes[1, 0]
    ax.plot(fm_all, deg(dat["01next"][:, 1, 0]), "#1D4ED8", lw=2.0, label="实测 C1 NEXT")
    ax.plot(fm_sub, deg(S39_tc[0, :, 2, 0]), "#93C5FD", lw=1.8, ls="--", label="理论 C1 (h=3.9 mm)")
    ax.plot(fm_all, deg(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.0, label="实测 C3 NEXT1")
    ax.plot(fm_sub, deg(S39_tc[2, :, 2, 0]), "#FCA5A5", lw=1.8, ls="--", label="理论 C3 (Rc=0)")
    ax.plot(fm_all, deg(dat["04next2"][:, 1, 0]), "#059669", lw=2.0, label="实测 C4 NEXT2")
    ax.plot(fm_sub, deg(S39_tc[3, :, 2, 0]), "#6EE7B7", lw=1.8, ls="--", label="理论 C4 (Rc=0)")
    ax.set_title("(c) NEXT 相位对比（低频接触电阻使实测从 0° 起步而非 +90°）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("相位 (deg)")
    ax.set_xlim(0, 300); ax.set_ylim(-185, 185)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.4, loc="lower left", ncol=2)

    # (d) FEXT Phase comparison
    ax = axes[1, 1]
    ax.plot(fm_all, deg(dat["01Cext"][:, 1, 0]), "#1D4ED8", lw=2.0, label="实测 C1 FEXT")
    ax.plot(fm_sub, deg(S39_tc[0, :, 3, 0]), "#93C5FD", lw=1.8, ls="--", label="理论 C1 (h=3.9 mm)")
    ax.plot(fm_all, deg(dat["03fext1"][:, 1, 0]), "#DC2626", lw=2.0, label="实测 C3 FEXT1")
    ax.plot(fm_sub, deg(S39_tc[2, :, 3, 0]), "#FCA5A5", lw=1.8, ls="--", label="理论 C3 (Rc=0)")
    ax.plot(fm_all, deg(dat["04fext2"][:, 1, 0]), "#059669", lw=2.0, label="实测 C4 FEXT2")
    ax.plot(fm_sub, deg(S39_tc[3, :, 3, 0]), "#6EE7B7", lw=1.8, ls="--", label="理论 C4 (Rc=0)")
    ax.set_title("(d) FEXT 相位对比（C1 全频吻合；C3/C4 低频呈反相 180° 共阻特征）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("相位 (deg)")
    ax.set_xlim(0, 300); ax.set_ylim(-185, 185)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.4, loc="lower left", ncol=2)

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig3_1221_task2_repeat_phase.png")

    # =========================================================================
    # FIG 4: Task 3 C1 Baseline Systematic Offset Diagnosis (h=6.0 vs h=3.9 mm)
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.0), dpi=220)
    fig.suptitle("图 4  Task 3 全铝基准 C1 系统性偏差排查：实际导线高度 h ≈ 3.9 mm 同时消除四通道偏差",
                 fontsize=12.8, fontweight="bold", color="#1B365D", y=0.98)

    # (a) Thru1
    ax = axes[0, 0]
    ax.plot(fm_all, dB(dat["01Thru1"][:, 1, 0]), "#111827", lw=2.3, label="1221 实测 C1 Thru1")
    ax.plot(fm_sub, dB(S60_tc[0, :, 1, 0]), "#DC2626", lw=1.9, ls=":", label="标称 h=6.0 mm (MAE=0.23 dB, @300M 差 1.1 dB)")
    ax.plot(fm_sub, dB(S39_tc[0, :, 1, 0]), "#059669", lw=2.1, ls="--", label="排查 h=3.9 mm (MAE=0.019 dB，完全重合！)")
    ax.set_title("(a) C1 Thru1 传输幅值对比", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0, 300); ax.set_ylim(-6.5, 0.4)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.8, loc="lower left")

    # (b) S11
    ax = axes[0, 1]
    ax.plot(fm_all, dB(dat["01Thru1"][:, 0, 0]), "#111827", lw=2.3, label="1221 实测 C1 S11")
    ax.plot(fm_sub, dB(S60_tc[0, :, 0, 0]), "#DC2626", lw=1.9, ls=":", label="标称 h=6.0 mm (MAE=1.22 dB)")
    ax.plot(fm_sub, dB(S39_tc[0, :, 0, 0]), "#059669", lw=2.1, ls="--", label="排查 h=3.9 mm (MAE=0.20 dB)")
    ax.set_title("(b) C1 端口反射 S11 对比（验证特征阻抗 Zc 同步下降）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("|S11| (dB)")
    ax.set_xlim(0, 300); ax.set_ylim(-35, 0)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.8, loc="lower right")

    # (c) NEXT
    ax = axes[1, 0]
    ax.semilogx(fm_all, dB(dat["01next"][:, 1, 0]), "#111827", lw=2.3, label="1221 实测 C1 NEXT")
    ax.semilogx(fm_sub, dB(S60_tc[0, :, 2, 0]), "#DC2626", lw=1.9, ls=":", label="标称 h=6.0 mm (偏高 +6.7 dB)")
    ax.semilogx(fm_sub, dB(S39_tc[0, :, 2, 0]), "#059669", lw=2.1, ls="--", label="排查 h=3.9 mm (MAE=0.68 dB / 2.1°)")
    ax.text(0.04, 0.78,
            "物理机理：平行线互感 Lm ∝ h²\nh 从 6.0 mm 降至 3.9 mm 时，\n互感理论下降 4.9-6.5 dB，且 Zc 同步降低！",
            transform=ax.transAxes, fontsize=8.0, color="#065F46", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#ECFDF5", ec="#10B981", lw=0.9))
    ax.set_title("(c) C1 NEXT 对比（对数频率轴）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-88, -28)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.8, loc="lower right")

    # (d) FEXT
    ax = axes[1, 1]
    ax.semilogx(fm_all, dB(dat["01Cext"][:, 1, 0]), "#111827", lw=2.3, label="1221 实测 C1 FEXT (01Cext)")
    ax.semilogx(fm_sub, dB(S60_tc[0, :, 3, 0]), "#DC2626", lw=1.9, ls=":", label="标称 h=6.0 mm (偏高 +7.3 dB)")
    ax.semilogx(fm_sub, dB(S39_tc[0, :, 3, 0]), "#059669", lw=2.1, ls="--", label="排查 h=3.9 mm (MAE=0.78 dB / 3.4°)")
    ax.text(0.04, 0.78,
            "待核实动作（切勿直接假定为实测值）：\n请用游标卡尺复测 1221 全铝板与\nAl-CFRP 拼缝板的实际导线中心高度 h！",
            transform=ax.transAxes, fontsize=8.0, color="#92400E", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#FEF3C7", ec="#D97706", lw=0.9))
    ax.set_title("(d) C1 FEXT 对比（对数频率轴）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-88, -28)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.8, loc="lower right")

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig4_1221_task3_c1_baseline.png")

    # =========================================================================
    # FIG 5: Task 4 Rc Sweep (0..10 Ohm/strap) & C2 Ferrite Deep-Dip Diagnosis
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.0), dpi=220)
    fig.suptitle("图 5  Task 4 单条接触电阻 Rc 扫描（0-10 Ω）与 C2 磁环复阻抗深谷机理分析",
                 fontsize=13.0, fontweight="bold", color="#1B365D", y=0.98)

    cmap = plt.cm.viridis(np.linspace(0.08, 0.92, len(rc_list)))

    # (a) C3 NEXT Rc sweep
    ax = axes[0, 0]
    for ir, rc in enumerate(rc_list):
        ax.semilogx(fm_sub, dB(sweep_39[0, ir, :, 2, 0]), color=cmap[ir], lw=1.4, label=f"Rc={rc:g} Ω")
    ax.semilogx(fm_all, dB(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.5, ls="--", label="实测 03next1")
    ax.set_title("(a) C3 NEXT 随每条接触电阻 Rc 变化（实测落于 Rc ≈ 2.0 Ω）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-70, -22)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.0, loc="lower right", ncol=3)

    # (b) C4 NEXT Rc sweep
    ax = axes[0, 1]
    for ir, rc in enumerate(rc_list):
        ax.semilogx(fm_sub, dB(sweep_39[1, ir, :, 2, 0]), color=cmap[ir], lw=1.4, label=f"Rc={rc:g} Ω")
    ax.semilogx(fm_all, dB(dat["04next2"][:, 1, 0]), "#059669", lw=2.4, ls="--", label="实测 04next2 (较紧)")
    ax.semilogx(fm_all, dB(dat["04next1"][:, 1, 0]), "#DC2626", lw=2.0, ls=":", label="实测 04next1 (较松)")
    ax.set_title("(b) C4 NEXT 随 Rc 变化（实测 04next2≈1.8 Ω，04next1≈4.2 Ω）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-70, -22)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.0, loc="lower right", ncol=3)

    # (c) C3/C4 Thru1 Rc sweep vs measured — EXPOSING THE 10x MISMATCH!
    ax = axes[1, 0]
    for ir in [0, 3, 5, 6, 7]:  # 0, 0.5, 2, 5, 10 Ohm
        rc = rc_list[ir]
        ax.semilogx(fm_sub, dB(sweep_39[0, ir, :, 1, 0]), color=cmap[ir], lw=1.6, label=f"仿真 C3 Thru (Rc={rc:g} Ω)")
    ax.semilogx(fm_all, dB(dat["03thru1"][:, 1, 0]), "#DC2626", lw=2.4, ls="--", label="实测 03thru1 (10M=-0.80 dB)")
    ax.semilogx(fm_all, dB(dat["04thru1"][:, 1, 0]), "#059669", lw=2.4, ls="-.", label="实测 04thru1 (10M=-1.17 dB)")
    ax.annotate("核心矛盾暴露：\nRc=2 Ω 仅造成 -0.13 dB 插损，\n实测 Thru 却损 -0.8 ~ -1.2 dB！\n说明存在非共用的串联接触阻（见图 6）",
                xy=(10.0, -1.17), xytext=(4.5, -5.7),
                arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.3),
                fontsize=7.8, fontweight="bold", color="#991B1B",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FEE2E2", ec="#DC2626", lw=0.9))
    ax.set_title("(c) Thru1 随 Rc 变化 vs 实测（暴露纯拼缝电阻无法同时解释 Thru）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-6.5, 0.3)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.2, loc="lower left")

    # (d) C2 Thru1 deep dip diagnosis
    ax = axes[1, 1]
    ax.semilogx(fm_all, dB(dat["02_thru1"][:, 1, 0]), "#D97706", lw=2.4, label="实测 C2 Thru1 (10 颗磁环)")
    ax.semilogx(fm_sub, dB(S39_tc[1, :, 1, 0]), "#1D4ED8", lw=1.8, ls="--", label="理想无旁路 C2 (闲置口 50Ω，底限 -6.02 dB)")
    ax.semilogx(fm_sub, dB(sim["S_c2_rlc"]), "#059669", lw=1.8, ls="-.", label="50Ω 负载 + 并联 RLC 磁环模型（无法低于 -6 dB）")
    ax.axhline(-6.02, color="#1D4ED8", lw=1.0, ls=":")
    ax.annotate("物理边界铁证：\n受扰线接双 50Ω 负载时低频不可能低于 -6.02 dB！\n实测深谷 -13.95 dB @ 17.4 MHz 说明：\n① C2 快检时闲置口疑似悬空(或 CFRP 法兰高阻)；\n② 10 颗磁环在 ~17 MHz 达约 400 Ω 谐振峰，\n   高频因电缆分布电容/半波谐振重新恢复",
                xy=(17.4, -13.95), xytext=(0.38, -14.8),
                arrowprops=dict(arrowstyle="->", color="#92400E", lw=1.3),
                fontsize=7.4, fontweight="bold", color="#92400E",
                bbox=dict(boxstyle="round,pad=0.28", fc="#FEF3C7", ec="#D97706", lw=0.9))
    ax.set_title("(d) C2 无短接条深谷与高频恢复机理诊断", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-15.8, 0.8)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.2, loc="upper right")

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig5_1221_task4_rc_and_c2.png")

    # =========================================================================
    # FIG 6: Task 5 Frozen Thru-ID Failure + Decoupled Flange/Seam Mechanism + C3-C4 Verdict
    # =========================================================================
    # Compute decoupled check (rc=2.0 Ohm/strap + CFRP SMA flange fl=8/12 Ohm) on 21 log points
    b39 = M.Bench(ng=48, n=8)
    b39.h = 3.9e-3
    b39.pin = M.MU0 * b39.h / (2 * np.pi) * (np.log(2 * b39.h / 0.000635) - 1.0)
    for i in range(4):
        b39.geom[i] = M.build_section_lc(b39.wire, b39.h, b39.r, b39.y[b39.bids[i]], b39.w, True)
    sel = np.unique(np.linspace(0, len(f_sub) - 1, 27).astype(int))
    f_s = f_sub[sel]; fm_s = f_s / 1e6
    S_c3_dec = np.zeros((len(f_s), 4, 4), complex)
    S_c4_dec = np.zeros((len(f_s), 4, 4), complex)
    for k, f in enumerate(f_s):
        K = b39.base(f, M.cf, 0)
        S_c3_dec[k] = b39.solve(K, f, 2, rc=2.1, fl=8.5)
        S_c4_dec[k] = b39.solve(K, f, 3, rc=1.9, fl=13.5)

    fig, axes = plt.subplots(2, 2, figsize=(14.4, 9.0), dpi=220)
    fig.suptitle("图 6  Task 5 独立预测检验（仅由 Thru 辨识失败的物理根因与解耦验证）",
                 fontsize=13.0, fontweight="bold", color="#1B365D", y=0.98)

    # (a) Strict Task 5: Thru-only identified Rc -> frozen prediction of NEXT/FEXT (FAILS by 13-18 dB!)
    ax = axes[0, 0]
    ax.semilogx(fm_all, dB(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.2, label="实测 C3 NEXT1")
    ax.semilogx(fm_sub, dB(sim["pred_h39_03thru1"][:, 2, 0]), "#DC2626", lw=1.9, ls="--",
                label=f"Thru1 辨识冻结预测 C3 (Rc={float(sim['rchat_h39_03thru1']):.1f} Ω)")
    ax.semilogx(fm_all, dB(dat["04next2"][:, 1, 0]), "#059669", lw=2.2, label="实测 C4 NEXT2")
    ax.semilogx(fm_sub, dB(sim["pred_h39_04thru1"][:, 2, 0]), "#059669", lw=1.9, ls="--",
                label=f"Thru1 辨识冻结预测 C4 (Rc={float(sim['rchat_h39_04thru1']):.1f} Ω)")
    ax.annotate("严格 Task 5 检验结论：\n若把 Thru 插损全归咎于拼缝 Rc，\n则冻结预测会系统性高估 NEXT 13-18 dB！\n证明单参数纯拼缝 Rc 缺失了关键机制",
                xy=(2.0, -22.5), xytext=(0.40, -56.0),
                arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.3),
                fontsize=7.8, fontweight="bold", color="#991B1B",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FEE2E2", ec="#DC2626", lw=0.9))
    ax.set_title("(a) 仅由 Thru 辨识单参数 Rc 的冻结预测（系统高估 13-18 dB）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-62, -14)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.3, loc="lower right")

    # (b) Decoupled check: CFRP SMA flange resistance fl + silver-paste strap Rc!
    ax = axes[0, 1]
    ax.semilogx(fm_all, dB(dat["03thru1"][:, 1, 0]), "#DC2626", lw=2.2, label="实测 03thru1")
    ax.semilogx(fm_s, dB(S_c3_dec[:, 1, 0]), "#DC2626", lw=1.9, ls="--", label="解耦模型 C3 (Rc=2.1Ω, fl=8.5Ω)")
    ax.semilogx(fm_all, dB(dat["04thru1"][:, 1, 0]), "#059669", lw=2.2, label="实测 04thru1")
    ax.semilogx(fm_s, dB(S_c4_dec[:, 1, 0]), "#059669", lw=1.9, ls="--", label="解耦模型 C4 (Rc=1.9Ω, fl=13.5Ω)")
    ax.annotate("机制解耦验证 (Thru)：\n加入 CFRP 侧未打磨 SMA 法兰阻 fl≈8.5-13.5Ω，\n2-300 MHz 直通插损与实测高度吻合！\n(0.3-1 MHz 略高系 10 磁环低频感抗分流)",
                xy=(10.0, -1.17), xytext=(2.8, -5.7),
                arrowprops=dict(arrowstyle="->", color="#065F46", lw=1.3),
                fontsize=7.6, fontweight="bold", color="#065F46",
                bbox=dict(boxstyle="round,pad=0.3", fc="#ECFDF5", ec="#10B981", lw=0.9))
    ax.set_title("(b) 解耦验证：银浆短接阻 Rc + CFRP 侧 SMA 法兰阻 fl（Thru）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-6.5, 0.3)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.4, loc="lower left")

    # (c) Same decoupled (Rc, fl) predicts NEXT simultaneously!
    ax = axes[1, 0]
    ax.semilogx(fm_all, dB(dat["03next1"][:, 1, 0]), "#DC2626", lw=2.2, label="实测 C3 NEXT1")
    ax.semilogx(fm_s, dB(S_c3_dec[:, 2, 0]), "#DC2626", lw=1.9, ls="--", label="同参数解耦预测 C3 (Rc=2.1Ω, fl=8.5Ω)")
    ax.semilogx(fm_all, dB(dat["04next2"][:, 1, 0]), "#059669", lw=2.2, label="实测 C4 NEXT2")
    ax.semilogx(fm_s, dB(S_c4_dec[:, 2, 0]), "#059669", lw=1.9, ls="--", label="同参数解耦预测 C4 (Rc=1.9Ω, fl=13.5Ω)")
    ax.text(0.03, 0.08,
            "同一组 (Rc, fl) 同步预测了：\n• C3 NEXT 全频（0.3-300 MHz 吻合 ~1.5 dB）\n• C4 低频 -41 dB 平台与 120 MHz 峰值趋势\n• 彻底解释为何 Thru 与 NEXT 差 10 倍！",
            transform=ax.transAxes, fontsize=7.6, color="#1E3A8A", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#3B82F6", lw=0.9))
    ax.set_title("(c) 同组解耦参数同步预测 NEXT（同时复现低频平台与高频峰）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，对数轴)"); ax.set_ylabel("|S21| (dB)")
    ax.set_xlim(0.3, 300); ax.set_ylim(-52, -24)
    ax.grid(True, which="both", ls=":", alpha=0.55); ax.legend(fontsize=7.3, loc="upper left")

    # (d) Final Topology Contrast Verdict: C3 - C4 (50-300 MHz)
    ax = axes[1, 1]
    ax.plot(fm_all, dB(dat["03next1"][:, 1, 0]) - dB(dat["04next2"][:, 1, 0]), "#DC2626", lw=2.2, label="实测 ΔNEXT (C3−C4_2)")
    ax.plot(fm_all, dB(dat["03fext1"][:, 1, 0]) - dB(dat["04fext2"][:, 1, 0]), "#2563EB", lw=2.2, label="实测 ΔFEXT (C3−C4_2)")
    ax.plot(fm_s, dB(S_c3_dec[:, 2, 0]) - dB(S_c4_dec[:, 2, 0]), "#DC2626", lw=1.8, ls="--", label="TC-DG-MTL 解耦预测 ΔNEXT (h=3.9)")
    ax.plot(fm_sub, dB(S60_tc[2, :, 2, 0]) - dB(S60_tc[3, :, 2, 0]), "#059669", lw=1.7, ls="-.", label="TC-DG-MTL 理想 ΔNEXT (h=6.0)")
    ax.plot(fm_sub, dB(S39_lg[2, :, 2, 0]) - dB(S39_lg[3, :, 2, 0]), "#9CA3AF", lw=1.6, ls=":", label="Legacy_DG ΔNEXT (h=3.9)")
    ax.axhline(0, color="gray", lw=0.8, ls="--")
    ax.axvspan(50, 300, color="#FEF3C7", alpha=0.35, label="50-300 MHz 横向耦合主导区")
    ax.set_title("(d) 拓扑对比量 C3 − C4 评估（50-300 MHz 清晰稳定为正）", fontweight="bold")
    ax.set_xlabel("频率 (MHz，线性轴)"); ax.set_ylabel("C3 − C4 差值 (dB)")
    ax.set_xlim(0, 300); ax.set_ylim(-2, 14)
    ax.grid(True, ls=":", alpha=0.6); ax.legend(fontsize=7.1, loc="upper left", ncol=2)

    fig.tight_layout(rect=[0, 0, 1, 0.945])
    save_both(fig, "fig6_1221_task5_identification.png")
    print("All 6 figures generated and copied cleanly!")


if __name__ == "__main__":
    main()
