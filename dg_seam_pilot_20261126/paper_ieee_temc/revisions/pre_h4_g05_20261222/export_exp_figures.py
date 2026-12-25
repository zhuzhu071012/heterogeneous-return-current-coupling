# -*- coding: utf-8 -*-
"""Export IEEE T-EMC submission-grade vector PDF figures for Section IV (Experimental Validation):
  - figures/fig10p_exp_setup_thru.pdf : 1x2 (a) Two-wire Al-CFRP VNA test setup schematic;
                                            (b) Measured vs. TC-DG-MTL Thru transmission & Cal check.
  - figures/fig10p_exp_validation.pdf : 2x2 (a) NEXT mag; (b) FEXT mag; (c) NEXT phase;
                                            (d) Topology shift Delta(C3 - C4) vs. TC-DG-MTL & Seg-DG.
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
from PIL import Image

PAPER_DIR = Path(__file__).resolve().parent
PROJ_ROOT = PAPER_DIR.parent.parent
OUT_FIG = PAPER_DIR / "figures"
OUT_FIG.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR = Path(r"C:\Users\DELL\.gemini\antigravity\brain\34f3cddc-da1b-4202-8b1d-416b39f952fd\scratch\exp_fig_preview")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

CODEX_DIR = PROJ_ROOT / "e7_2wire_50ohm_cal_20261218"
sys.path.insert(0, str(CODEX_DIR))
import model as M

# Exact IEEE T-EMC style matching export_ieee_figures_1p5mm_dense.py
plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.2,
    "axes.titlesize": 8.6,
    "axes.labelsize": 8.2,
    "legend.fontsize": 6.6,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "axes.linewidth": 0.75,
})

dB = lambda z: 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))
deg = lambda z: np.degrees(np.angle(z))


def extract_diff_thru_rc(f_all, f_sub, pm, zy1, S39):
    """Identify per-strap DC contact resistance Rc solely from 0.3-2 MHz differential
    through insertion loss (C3/C4 minus monolithic C1 baseline), removing fixture/wire
    baseline loss and 10-30 MHz high-frequency skin/mismatch bias."""
    mask = (f_all >= 3e5) & (f_all <= 2e6)
    fm = f_all[mask]
    c1_m = dB(pm["01Thru1"][mask, 1, 0])
    c3_m = dB(zy1["03_Thru"][mask, 1, 0])
    c4_m = dB(zy1["04_Thru"][mask, 1, 0])
    c1_s = np.interp(fm, f_sub, dB(S39[0, :, 1, 0]))
    c3_s = np.interp(fm, f_sub, dB(S39[2, :, 1, 0]))
    c4_s = np.interp(fm, f_sub, dB(S39[3, :, 1, 0]))
    ex3 = np.median((c3_s - c1_s) - (c3_m - c1_m))
    ex4 = np.median((c4_s - c1_s) - (c4_m - c1_m))
    rc3 = 2.0 * 100.0 * (10.0 ** (ex3 / 20.0) - 1.0)
    rc4 = 2.0 * 100.0 * (10.0 ** (ex4 / 20.0) - 1.0)
    return float(rc3), float(rc4)


def compute_frozen_preds(f_s, rc3, rc4):
    """Recompute TC-DG-MTL predictions at h=3.9 mm (nominal 2.0 mm gap, 5.0 mm straps)."""
    b = M.Bench(ng=48, n=8)
    b.h = 3.9e-3
    b.pin = M.MU0 * b.h / (2 * np.pi) * (np.log(2 * b.h / 0.000635) - 1.0)
    for i in range(4):
        b.geom[i] = M.build_section_lc(b.wire, b.h, b.r, b.y[b.bids[i]], b.w, True)
    S_c3 = np.zeros((len(f_s), 4, 4), complex)
    S_c4 = np.zeros((len(f_s), 4, 4), complex)
    for j, f in enumerate(f_s):
        K = b.base(f, M.cf, 0)
        S_c3[j] = b.solve(K, f, 2, rc=rc3)
        S_c4[j] = b.solve(K, f, 3, rc=rc4)
    return S_c3, S_c4


def draw_setup_schematic(ax):
    """Draw clean top-view IEEE engineering schematic of the two-wire Al-CFRP VNA test coupon."""
    ax.set_xlim(-38, 278)
    ax.set_ylim(-82, 82)
    ax.set_aspect("equal")
    ax.axis("off")

    # EPS foam support outline (dashed subtle border)
    foam = patches.FancyBboxPatch((-10, -68), 260, 136, boxstyle="round,pad=2",
                                  fc="#F8FAFC", ec="#94A3B8", lw=0.7, ls="--", zorder=0)
    ax.add_patch(foam)
    ax.text(120, -76.5, "Hollow EPS foam support (elevated above bench)",
            ha="center", va="center", fontsize=6.4, color="#475569", style="italic")

    # Left 5052 Al half-plate (0..119, -60..60)
    al_plate = patches.Rectangle((0, -60), 119, 120, fc="#E2E8F0", ec="#334155", lw=0.9, zorder=1)
    ax.add_patch(al_plate)
    ax.text(56, 48, "5052 Al\n(119$\\times$120$\\times$1.5 mm)", ha="center", va="center",
            fontsize=6.8, fontweight="bold", color="#1E293B", zorder=5)

    # Right 3K T300 CFRP half-plate (121..240, -60..60)
    cf_plate = patches.Rectangle((121, -60), 119, 120, fc="#475569", ec="#0F172A", lw=0.9, zorder=1)
    ax.add_patch(cf_plate)
    ax.text(184, 48, "3K T300 CFRP\n(119$\\times$120$\\times$1.5 mm)", ha="center", va="center",
            fontsize=6.8, fontweight="bold", color="#F8FAFC", zorder=5)

    # 2 mm insulating gap highlight
    gap = patches.Rectangle((119, -60), 2, 120, fc="#FFFFFF", ec="none", zorder=2)
    ax.add_patch(gap)
    ax.annotate("2 mm gap", xy=(120, -58), xytext=(142, -68),
                arrowprops=dict(arrowstyle="->", lw=0.7, color="#334155"),
                fontsize=6.4, color="#1E293B", ha="left", va="center")

    # C3 Edge straps at y = -40, +40 (red solid)
    for sy in (-40, 40):
        st = patches.Rectangle((113, sy - 2.6), 14, 5.2, fc="#DC2626", ec="#7F1D1D", lw=0.8, zorder=4)
        ax.add_patch(st)
        ax.plot([116, 124], [sy, sy], "wo", ms=1.8, mec="#7F1D1D", mew=0.4, zorder=5)
    ax.annotate("C3 edge straps\n($y=\\pm 40$ mm)", xy=(120, 42.6), xytext=(120, 68),
                arrowprops=dict(arrowstyle="->", lw=0.8, color="#B91C1C"),
                fontsize=6.6, fontweight="bold", color="#B91C1C", ha="center", va="center")

    # C4 Center straps at y = 0, +10 (green dashed/hatched)
    for sy in (0, 10):
        st = patches.Rectangle((113, sy - 2.6), 14, 5.2, fc="#10B981", ec="#065F46",
                               lw=0.8, ls="--", alpha=0.85, zorder=4)
        ax.add_patch(st)
        ax.plot([116, 124], [sy, sy], "wo", ms=1.7, mec="#065F46", mew=0.4, zorder=5)
    ax.annotate("C4 center straps\n($y=0,+10$ mm)", xy=(120, -2.6), xytext=(68, -42),
                arrowprops=dict(arrowstyle="->", lw=0.8, color="#047857"),
                fontsize=6.5, fontweight="bold", color="#047857", ha="center", va="center")

    # Two parallel copper wires (y = +16 and -16 visually, actual y = ±10 mm)
    ax.plot([20, 220], [16, 16], color="#B45309", lw=1.7, zorder=6)
    ax.plot([20, 220], [-16, -16], color="#B45309", lw=1.7, zorder=6)
    ax.text(120, 24.5, "Aggressor ($h=3.9$ mm, $L=200$ mm)", fontsize=6.2, color="#78350F",
            fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88), zorder=8)
    ax.text(173, -24.5, "Victim ($s=20$ mm, $r_w=0.5$ mm)", fontsize=5.9, color="#FEF3C7",
            fontweight="bold", ha="center", va="center", zorder=8)

    # SMA ports (1..4)
    ports = [(20, 16, "P1"), (220, 16, "P2"), (20, -16, "P3"), (220, -16, "P4")]
    for px, py, lbl in ports:
        ax.plot(px, py, "o", ms=4.5, mfc="#F59E0B", mec="#1E293B", mew=0.7, zorder=7)
        dx = -11 if px < 100 else 11
        ax.text(px + dx, py + (5 if py > 0 else -7), lbl, fontsize=6.6, fontweight="bold",
                color="#0F172A" if px < 100 else "#F8FAFC", ha="center", va="center", zorder=8)

    # Coaxial cables + 5 ferrite cores each (drawn on P1 and P4 as FEXT example / general VNA hookup)
    # Left cable from P1
    ax.plot([-33, 20], [16, 16], color="#1D4ED8", lw=1.3, zorder=5)
    for fx in (-26, -20, -14, -8, -2):
        fc = patches.Rectangle((fx - 2.0, 12.2), 4.0, 7.6, fc="#334155", ec="#0F172A", lw=0.5, zorder=6)
        ax.add_patch(fc)
    ax.text(-16, 28, "5$\\times$ NiZn\nferrite cores", fontsize=6.2, color="#1E3A8A", ha="center", va="center", fontweight="bold")
    ax.text(-34, 2, "VNA\nPort 1", fontsize=6.1, color="#1D4ED8", ha="center", va="center", fontweight="bold")

    # Right cable from P2 (shown as Thru/FEXT connection)
    ax.plot([220, 273], [16, 16], color="#1D4ED8", lw=1.3, zorder=5)
    for fx in (242, 248, 254, 260, 266):
        fc = patches.Rectangle((fx - 2.0, 12.2), 4.0, 7.6, fc="#334155", ec="#0F172A", lw=0.5, zorder=6)
        ax.add_patch(fc)
    ax.text(255, 28, "5$\\times$ NiZn\nferrite cores", fontsize=6.2, color="#1E3A8A", ha="center", va="center", fontweight="bold")
    ax.text(272, 2, "VNA\nPort 2", fontsize=6.1, color="#1D4ED8", ha="center", va="center", fontweight="bold")

    # 50-Ohm loads on idle ports P3, P4
    for px, dx in [(20, -14), (220, 14)]:
        ax.plot([px, px + dx], [-16, -16], color="#0F172A", lw=0.9, zorder=6)
        ld = patches.Rectangle((px + dx - (7 if dx < 0 else 0), -19.5), 7, 7, fc="#FDE68A", ec="#92400E", lw=0.7, zorder=7)
        ax.add_patch(ld)
    ax.text(-6, -29, "50 $\\Omega$", fontsize=6.0, color="#92400E", ha="center", fontweight="bold")
    ax.text(247, -29, "50 $\\Omega$", fontsize=6.0, color="#92400E", ha="center", fontweight="bold")
    ax.annotate("Silver-pasted\nSMA flanges", xy=(220, -12), xytext=(186, -45),
                arrowprops=dict(arrowstyle="->", lw=0.7, color="#F8FAFC"),
                fontsize=6.1, color="#F8FAFC", ha="center", va="center")

    ax.set_title("(a) Bolted Al\u2013CFRP two-wire VNA test setup", pad=4)


def make_photo_setup_thru(fm_all, fm_sub, fm_s, zy1, pm, S39, S_c3_rc, S_c4_rc, rc3, rc4):
    """Build 4-panel IEEE Fig. 8 combining tightly cropped real lab photos (a,b,c) + Thru plot (d)."""
    photo_dir = OUT_FIG / "photos"
    im_bench = Image.open(photo_dir / "exp_bench_c3.jpg")      # 1086 x 1448
    im_c4    = Image.open(photo_dir / "exp_coupon_c4.jpg")     # 1672 x 941
    im_fer   = Image.open(photo_dir / "exp_ferrites.jpg")      # 2000 x 752

    # Tight, clean, publication-grade crops (preserving natural aspect ratios, removing clutter)
    # (a) Bench: keep VNA cleanly at top, cables, foam box, ferrites, and full C3 plate at bottom
    c_bench = im_bench.crop((135, 38, 950, 1448))              # 815 x 1410 (aspect 0.578)
    # (b) C4 coupon: tight uniform neutral margin around the 240x120 mm plate
    c_c4    = im_c4.crop((55, 88, 1625, 852))                  # 1570 x 764 (aspect 2.055)
    # (c) Ferrite chokes: crop out dark top-left table edge, keep plugs + cores + purple cables crisp
    c_fer   = im_fer.crop((20, 108, 1985, 692))                # 1965 x 584 (aspect 3.365)

    fig = plt.figure(figsize=(7.16, 2.92))
    gs = GridSpec(2, 3, figure=fig,
                  width_ratios=[0.96, 1.48, 1.56],
                  height_ratios=[1.36, 0.86],
                  left=0.012, right=0.988, top=0.915, bottom=0.145,
                  wspace=0.14, hspace=0.28)

    # --- (a) Full VNA measurement bench (C3 edge straps) ---
    ax_a = fig.add_subplot(gs[:, 0])
    ax_a.imshow(c_bench)
    ax_a.set_xticks([]); ax_a.set_yticks([])
    for sp in ax_a.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_a.set_title("(a) VNA bench (C3)", pad=3.5, fontsize=8.3)
    # Clean compact callouts on photo (a) (transAxes: y=1 is top, y=0 is bottom!)
    pill = dict(boxstyle="round,pad=0.16", fc="white", ec="#334155", lw=0.45, alpha=0.90)
    ax_a.text(0.50, 0.77, "Ceyear 3656D VNA", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.8, fontweight="bold", color="#0F172A", bbox=pill)
    ax_a.text(0.50, 0.45, "EPS foam\n+ ferrites", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.6, fontweight="bold", color="#1E3A8A", bbox=pill)
    ax_a.text(0.50, 0.042, "Al\u2013CFRP (C3 edge straps)", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.6, fontweight="bold", color="#991B1B", bbox=pill)

    # --- (b) Top view of Al-CFRP coupon (C4 center straps) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.imshow(c_c4)
    ax_b.set_xticks([]); ax_b.set_yticks([])
    for sp in ax_b.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_b.set_title("(b) Al\u2013CFRP coupon (C4 center straps)", pad=3.5, fontsize=8.3)
    ax_b.text(0.22, 0.85, "5052 Al", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=6.2, fontweight="bold", color="#0F172A", bbox=pill)
    ax_b.text(0.78, 0.85, "3K T300 CFRP", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=6.2, fontweight="bold", color="#0F172A", bbox=pill)
    ax_b.text(0.50, 0.14, "C4 straps ($y=0,+10$ mm) + Ag paste", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=5.7, fontweight="bold", color="#065F46", bbox=pill)
    # Port labels P1-P4 right next to the 4 SMA pins
    p_pill = dict(boxstyle="round,pad=0.10", fc="#FEF3C7", ec="#92400E", lw=0.4, alpha=0.92)
    ax_b.text(0.065, 0.69, "P1", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.905, 0.69, "P2", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.065, 0.29, "P3", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.905, 0.29, "P4", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)

    # --- (c) Close-up of snap-on NiZn ferrite chokes ---
    ax_c = fig.add_subplot(gs[1, 1])
    ax_c.imshow(c_fer)
    ax_c.set_xticks([]); ax_c.set_yticks([])
    for sp in ax_c.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_c.set_title("(c) Snap-on NiZn ferrite cable chokes", pad=3.5, fontsize=8.3)
    ax_c.text(0.03, 0.89, "SMA plugs", transform=ax_c.transAxes, ha="left", va="center",
              fontsize=5.5, fontweight="bold", color="#0F172A", bbox=pill)
    ax_c.text(0.61, 0.89, "13-mm NiZn cores (5/cable in test)", transform=ax_c.transAxes, ha="center", va="center",
              fontsize=5.5, fontweight="bold", color="#1E3A8A", bbox=pill)

    # --- (d) Through transmission |S21| & calibration check ---
    ax_d = fig.add_subplot(gs[:, 2])
    # Shift ax_d slightly right to leave crisp y-label room between col 2 and col 3
    pos = ax_d.get_position()
    ax_d.set_position([pos.x0 + 0.045, pos.y0, pos.width - 0.045, pos.height])
    ax_d.semilogx(fm_all, dB(zy1["00_Thru"][:, 1, 0]), color="#64748B", lw=1.05, ls=":", label="Cal. thru ($\\sigma_{\\max}=1.002$)")
    ax_d.semilogx(fm_all, dB(pm["01Thru1"][:, 1, 0]), color="#1D4ED8", lw=1.45, label="Meas. C1 (Al)")
    ax_d.semilogx(fm_sub, dB(S39[0, :, 1, 0]), color="#93C5FD", lw=1.20, ls="--", label="TC-DG-MTL C1")
    ax_d.semilogx(fm_all, dB(zy1["03_Thru"][:, 1, 0]), color="#DC2626", lw=1.45, label="Meas. C3 (Edge)")
    ax_d.semilogx(fm_s, dB(S_c3_rc[:, 1, 0]), color="#FCA5A5", lw=1.20, ls="--", label=f"TC-DG-MTL C3 (${rc3:.2f}\\,\\Omega$)")
    ax_d.semilogx(fm_all, dB(zy1["04_Thru"][:, 1, 0]), color="#059669", lw=1.40, label="Meas. C4 (Center)")
    ax_d.semilogx(fm_s, dB(S_c4_rc[:, 1, 0]), color="#6EE7B7", lw=1.15, ls="--", label=f"TC-DG-MTL C4 (${rc4:.2f}\\,\\Omega$)")
    ax_d.set_title("(d) Through $|S_{21}|$ & cal. check", pad=3.5, fontsize=8.3)
    ax_d.set_xlabel("Frequency (MHz)", fontsize=8.0)
    ax_d.set_ylabel("$|S_{21}|$ (dB)", fontsize=8.0, labelpad=2)
    ax_d.set_xlim(0.3, 300)
    ax_d.set_ylim(-6.3, 0.45)
    ax_d.grid(True, which="both", ls=":", lw=0.45, alpha=0.6)
    ax_d.legend(loc="lower left", frameon=True, framealpha=0.93, ncol=1, fontsize=6.2,
                borderpad=0.25, labelspacing=0.20, handlelength=1.8)

    fig.savefig(OUT_FIG / "fig10p_exp_setup_thru.pdf", dpi=300)
    fig.savefig(PREVIEW_DIR / "fig10p_exp_setup_thru.png", dpi=240)
    plt.close(fig)
    print("Saved photo-based fig10p_exp_setup_thru.pdf")


def main():
    zy1 = np.load(PROJ_ROOT / "e7_analysis_20261221_zy1" / "meas_zy1.npz")
    pm = np.load(PROJ_ROOT / "e7_analysis_20261221" / "meas_1221.npz")
    sim = np.load(PROJ_ROOT / "e7_analysis_20261221" / "sim_tasks245.npz")

    f_all = zy1["f_Hz"]
    fm_all = f_all / 1e6
    f_sub = sim["f_sub"]
    fm_sub = f_sub / 1e6
    S39 = sim["S39_tc"]
    S39_lg = sim["S39_lg"]

    rc3, rc4 = extract_diff_thru_rc(f_all, f_sub, pm, zy1, S39)
    print(f"0.3-2 MHz Differential Thru Rc: C3 = {rc3:.4f} Ohm/strap, C4 = {rc4:.4f} Ohm/strap")

    s_idx = np.arange(0, len(f_sub), 2)  # 41 exact log points
    f_s = f_sub[s_idx]
    fm_s = f_s / 1e6
    cache_p = PROJ_ROOT / "e7_analysis_20261221_zy1" / "frozen_preds_diffthru.npz"
    if cache_p.exists():
        c = np.load(cache_p)
        S_c3_rc, S_c4_rc = c["S_c3_rc"], c["S_c4_rc"]
    else:
        S_c3_rc, S_c4_rc = compute_frozen_preds(f_s, rc3, rc4)
        np.savez(cache_p, f_s=f_s, rc3=rc3, rc4=rc4, S_c3_rc=S_c3_rc, S_c4_rc=S_c4_rc)

    # Print verified metrics on f_s for Table VII & Section IV
    wrap = lambda a: (a + 180.0) % 360.0 - 180.0
    m_idx = np.array([int(np.argmin(np.abs(f_all - ff))) for ff in f_s])
    hi30 = f_s >= 30e6
    b30_200 = (f_s >= 30e6) & (f_s <= 200e6)
    for cname, key_t, key_n, key_f, S_sim in [
        ("C3", "03_Thru", "03_Next1", "03_Fext1", S_c3_rc),
        ("C4", "04_Thru", "04_Next1", "04_Fext1", S_c4_rc),
    ]:
        mt = dB(zy1[key_t][m_idx, 1, 0]); st = dB(S_sim[:, 1, 0])
        mn = dB(zy1[key_n][m_idx, 1, 0]); sn = dB(S_sim[:, 2, 0])
        mf = dB(zy1[key_f][m_idx, 1, 0]); sf = dB(S_sim[:, 3, 0])
        pn = deg(zy1[key_n][m_idx, 1, 0]); spn = deg(S_sim[:, 2, 0])
        pf = deg(zy1[key_f][m_idx, 1, 0]); spf = deg(S_sim[:, 3, 0])
        print(f"=== {cname} (diff-Thru Rc) ===")
        print(f"  0.3 MHz start: NEXT meas={mn[0]:.2f} vs sim={sn[0]:.2f} (err={sn[0]-mn[0]:+.2f} dB) | "
              f"FEXT meas={mf[0]:.2f} vs sim={sf[0]:.2f} (err={sf[0]-mf[0]:+.2f} dB)")
        print(f"  Full 0.3-300M MAE: Thru={np.abs(st-mt).mean():.3f} dB, NEXT={np.abs(sn-mn).mean():.2f} dB, "
              f"FEXT={np.abs(sf-mf).mean():.2f} dB, NEXT_ph={np.abs(wrap(spn-pn)).mean():.2f} deg, FEXT_ph={np.abs(wrap(spf-pf)).mean():.2f} deg")
        print(f"  High  30-300M MAE: Thru={np.abs(st[hi30]-mt[hi30]).mean():.3f} dB, NEXT={np.abs(sn[hi30]-mn[hi30]).mean():.2f} dB, "
              f"FEXT={np.abs(sf[hi30]-mf[hi30]).mean():.2f} dB, NEXT_ph={np.abs(wrap(spn[hi30]-pn[hi30])).mean():.2f} deg")
    dn_m = dB(zy1["03_Next1"][m_idx, 1, 0]) - dB(zy1["04_Next1"][m_idx, 1, 0])
    dn_s = dB(S_c3_rc[:, 2, 0]) - dB(S_c4_rc[:, 2, 0])
    df_m = dB(zy1["03_Fext1"][m_idx, 1, 0]) - dB(zy1["04_Fext1"][m_idx, 1, 0])
    df_s = dB(S_c3_rc[:, 3, 0]) - dB(S_c4_rc[:, 3, 0])
    print(f"=== Delta(C3-C4) (30-200 MHz) ===")
    print(f"  dNEXT MAE = {np.abs(dn_s[b30_200]-dn_m[b30_200]).mean():.2f} dB | dFEXT MAE = {np.abs(df_s[b30_200]-df_m[b30_200]).mean():.2f} dB")
    print(f"  Full 0.3-300M dNEXT MAE = {np.abs(dn_s-dn_m).mean():.2f} dB | dFEXT MAE = {np.abs(df_s-df_m).mean():.2f} dB")

    # =========================================================================
    # FIGURE A: Real Lab Photos (a,b,c) + Through Transmission & Cal Check (d)
    # =========================================================================
    make_photo_setup_thru(fm_all, fm_sub, fm_s, zy1, pm, S39, S_c3_rc, S_c4_rc, rc3, rc4)

    # =========================================================================
    # FIGURE B: Single-Column 2x1 Vertical Experimental Validation (NEXT & FEXT)
    # =========================================================================
    fig, axes = plt.subplots(2, 1, figsize=(3.50, 4.05), sharex=True)

    # (a) NEXT Magnitude
    ax = axes[0]
    ax.semilogx(fm_all, dB(pm["01next"][:, 1, 0]), color="#1D4ED8", lw=1.40, label="Meas. C1 (Al)")
    ax.semilogx(fm_sub, dB(S39[0, :, 2, 0]), color="#93C5FD", lw=1.20, ls="--", label="TC-DG-MTL C1")
    ax.semilogx(fm_all, dB(zy1["03_Next1"][:, 1, 0]), color="#DC2626", lw=1.50, label="Meas. C3 (Edge)")
    ax.semilogx(fm_s, dB(S_c3_rc[:, 2, 0]), color="#FCA5A5", lw=1.25, ls="--", label="TC-DG-MTL C3 (Thru-$R_c$)")
    ax.semilogx(fm_all, dB(zy1["04_Next1"][:, 1, 0]), color="#059669", lw=1.50, label="Meas. C4 (Center)")
    ax.semilogx(fm_s, dB(S_c4_rc[:, 2, 0]), color="#6EE7B7", lw=1.25, ls="--", label="TC-DG-MTL C4 (Thru-$R_c$)")
    ax.set_title("(a) Near-end crosstalk (NEXT) magnitude", pad=3.0, fontsize=8.3)
    ax.set_ylabel("$|S_{\\mathrm{NEXT}}|$ (dB)", fontsize=8.0)
    ax.set_xlim(0.3, 300); ax.set_ylim(-85, -24)
    ax.grid(True, which="both", ls=":", lw=0.45, alpha=0.6)
    ax.legend(loc="lower right", frameon=True, framealpha=0.93, ncol=2, fontsize=6.1,
              columnspacing=0.6, handlelength=1.6, handletextpad=0.4, borderpad=0.25, labelspacing=0.20)

    # (b) FEXT Magnitude
    ax = axes[1]
    ax.semilogx(fm_all, dB(pm["01Cext"][:, 1, 0]), color="#1D4ED8", lw=1.40, label="Meas. C1 (Al)")
    ax.semilogx(fm_sub, dB(S39[0, :, 3, 0]), color="#93C5FD", lw=1.20, ls="--", label="TC-DG-MTL C1")
    ax.semilogx(fm_all, dB(zy1["03_Fext1"][:, 1, 0]), color="#DC2626", lw=1.50, label="Meas. C3 (Edge)")
    ax.semilogx(fm_s, dB(S_c3_rc[:, 3, 0]), color="#FCA5A5", lw=1.25, ls="--", label="TC-DG-MTL C3 (Thru-$R_c$)")
    ax.semilogx(fm_all, dB(zy1["04_Fext1"][:, 1, 0]), color="#059669", lw=1.50, label="Meas. C4 (Center)")
    ax.semilogx(fm_s, dB(S_c4_rc[:, 3, 0]), color="#6EE7B7", lw=1.25, ls="--", label="TC-DG-MTL C4 (Thru-$R_c$)")
    ax.set_title("(b) Far-end crosstalk (FEXT) magnitude", pad=3.0, fontsize=8.3)
    ax.set_xlabel("Frequency (MHz)", fontsize=8.0)
    ax.set_ylabel("$|S_{\\mathrm{FEXT}}|$ (dB)", fontsize=8.0)
    ax.set_xlim(0.3, 300); ax.set_ylim(-85, -24)
    ax.grid(True, which="both", ls=":", lw=0.45, alpha=0.6)
    ax.legend(loc="lower right", frameon=True, framealpha=0.93, ncol=2, fontsize=6.1,
              columnspacing=0.6, handlelength=1.6, handletextpad=0.4, borderpad=0.25, labelspacing=0.20)

    fig.tight_layout(h_pad=0.55)
    fig.savefig(OUT_FIG / "fig10p_exp_validation.pdf")
    fig.savefig(PREVIEW_DIR / "fig10p_exp_validation.png", dpi=240)
    plt.close(fig)
    print("Saved single-column 2x1 fig10p_exp_validation.pdf")


if __name__ == "__main__":
    main()
