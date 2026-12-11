# -*- coding: utf-8 -*-
"""
Generate a crystal-clear, 3-panel lab bench setup & assembly schematic:
  (a) Full Lab Bench VNA Measurement Setup (4-port VNA + ferrite beads + 30cm foam stand + 50-ohm loads)
  (b) Exploded/Cross-Section Assembly Close-Up (Left: bottom-fed SMA & PMI wire support; Right: seam bolt + Rc strap)
  (c) Pre-Test 4-Wire Calibration Hookup (Left: 50x50 CFRP van der Pauw; Right: fastener Kelvin Rc)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_WS = Path(
    r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling"
    r"\E7_CAD_1p5mm_加工图纸\E7_实验搭建全流程示意图.png"
)
OUT_ART = Path(
    r"C:\Users\DELL\.gemini\antigravity\brain\a68295b9-e92c-4b4c-a9c4-51d435075c4c"
    r"\E7_实验搭建全流程示意图.png"
)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#1B365D"
BLUE = "#2B6CB0"
RED = "#C53030"
GREEN = "#2F855A"
ORANGE = "#C05621"
DARK = "#222222"
MUTED = "#555555"


def draw_box(ax, x, y, w, h, fc, ec, lw=1.3, radius=0.3, hatch=None, zorder=2, ls="-"):
    if radius > 0:
        p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                           fc=fc, ec=ec, lw=lw, ls=ls, zorder=zorder)
    else:
        p = patches.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=ls, hatch=hatch, zorder=zorder)
    ax.add_patch(p)
    return p


def main():
    fig = plt.figure(figsize=(14.5, 10.6), dpi=230, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 1.0], width_ratios=[1.18, 1.0], hspace=0.22, wspace=0.14)

    # =========================================================================
    # PANEL (a): FULL LAB BENCH VNA SETUP (Top spans full width!)
    # =========================================================================
    ax = fig.add_subplot(gs[0, :])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 44)
    ax.axis("off")

    # Background frame
    draw_box(ax, 0.5, 0.5, 99, 43, fc="#FAFBFD", ec="#CBD5E0", lw=1.2, radius=1.0, zorder=0)
    ax.text(2.2, 41.0, "(a) 实验室台面 4 端口 VNA 实测环境整体搭建示意图", fontsize=12.5, fontweight="bold", color=NAVY)

    # Lab bench tabletop
    draw_box(ax, 2.5, 2.5, 95, 2.6, fc="#E2E8F0", ec="#718096", lw=1.2, radius=0.0, zorder=1)
    ax.text(50, 3.8, "普通木质/非金属实验台面（台面及四周 ≥ 50 cm 内远离大块金属机箱与支架）",
            ha="center", va="center", fontsize=8.8, color="#4A5568", fontweight="bold")

    # 4-Port VNA on the left
    draw_box(ax, 4.5, 5.1, 21, 21.5, fc="#EDF2F7", ec=NAVY, lw=1.8, radius=0.8, zorder=2)
    draw_box(ax, 6.2, 14.8, 14.5, 9.8, fc="#1A202C", ec="#4A5568", lw=1.2, radius=0.4, zorder=3)
    # Fake S-parameter trace on VNA screen
    ax.plot([7.2, 9.5, 12.0, 15.0, 17.5, 19.6], [16.5, 18.2, 20.5, 22.8, 21.5, 20.0], color="#48BB78", lw=1.6, zorder=4)
    ax.plot([7.2, 9.5, 12.0, 15.0, 17.5, 19.6], [15.8, 16.5, 17.8, 19.5, 19.0, 18.2], color="#F6AD55", lw=1.2, ls="--", zorder=4)
    ax.text(13.4, 23.5, "100 kHz – 500 MHz", ha="center", fontsize=7.2, color="#E2E8F0", zorder=4)
    ax.text(15.0, 27.6, "4 端口矢量网络分析仪 (VNA)\nIFBW=100 Hz | 功率 +5 dBm | 先做 SOLT 校准",
            ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=NAVY)
    # Buttons right of screen
    for bi in range(4):
        draw_box(ax, 21.8, 15.5 + bi * 2.3, 2.2, 1.4, fc="#CBD5E0", ec="#4A5568", lw=0.7, radius=0.2, zorder=3)
    # 4 VNA Ports
    port_xs = [7.5, 11.8, 16.1, 20.4]
    port_cols = [RED, RED, BLUE, BLUE]
    port_lbls = ["P1", "P2", "P3", "P4"]
    for px, pc, pl in zip(port_xs, port_cols, port_lbls):
        ax.add_patch(patches.Circle((px, 9.8), 1.15, fc="#ECC94B", ec="#744210", lw=1.2, zorder=4))
        ax.add_patch(patches.Circle((px, 9.8), 0.35, fc="#744210", ec="none", zorder=5))
        ax.text(px, 11.7, pl, ha="center", fontsize=8.0, fontweight="bold", color=pc, zorder=5)
    ax.text(9.6, 13.4, "主扰线对", ha="center", fontsize=7.6, color=RED, fontweight="bold")
    ax.text(18.2, 13.4, "受扰线对", ha="center", fontsize=7.6, color=BLUE, fontweight="bold")

    # Foam elevation stand (>= 30 cm tall) on the right
    draw_box(ax, 44.0, 5.1, 41.0, 16.2, fc="#FFFBEB", ec="#D69E2E", lw=1.4, radius=0.4, ls="--", zorder=2)
    ax.text(64.5, 12.2, "绝缘泡沫箱 / 木质高架台\n（垫高 ≥ 30 cm，底面留空方便穿同轴线）",
            ha="center", va="center", fontsize=9.2, color="#975A16", fontweight="bold")
    # Height dimension arrow >= 30 cm
    ax.annotate("", xy=(42.0, 5.1), xytext=(42.0, 21.3),
                arrowprops=dict(arrowstyle="<->", color="#975A16", lw=1.4))
    ax.text(40.9, 13.2, "≥ 30 cm", ha="right", va="center", fontsize=8.5, fontweight="bold", color="#975A16", rotation=90)

    # E7 Test Coupon sitting on top of the foam stand!
    # POM baseplate
    draw_box(ax, 46.5, 21.3, 36.0, 3.0, fc="#E8E4DC", ec="#4A5568", lw=1.4, radius=0.2, zorder=3)
    ax.text(64.5, 22.8, "POM 绝缘定位底座 (256×136×10 mm)", ha="center", va="center", fontsize=7.8, color=DARK, zorder=4)
    # Left Al half-plate & Right CFRP half-plate sitting flush in pocket
    draw_box(ax, 48.0, 23.7, 15.8, 1.3, fc="#BEE3F8", ec=BLUE, lw=1.3, radius=0.0, zorder=4)
    draw_box(ax, 65.2, 23.7, 15.8, 1.3, fc="#CBD5E0", ec="#2D3748", lw=1.3, radius=0.0, hatch="////", zorder=4)
    # 2 mm Air seam + green fastener strap on top
    draw_box(ax, 63.8, 23.7, 1.4, 1.3, fc="#FED7D7", ec=RED, lw=0.8, radius=0.0, zorder=4)
    draw_box(ax, 62.6, 25.0, 3.8, 0.9, fc="#68D391", ec=GREEN, lw=1.2, radius=0.1, zorder=6)
    ax.text(58.5, 26.5, "左：铝半板(1.5mm)", ha="center", fontsize=7.5, fontweight="bold", color=BLUE,
            bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.88), zorder=7)
    ax.text(70.5, 26.5, "右：CFRP(1.5mm)", ha="center", fontsize=7.5, fontweight="bold", color="#2D3748",
            bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.88), zorder=7)

    # PMI foam wire supports + parallel wires at h = 4 mm above plate
    draw_box(ax, 52.8, 25.0, 1.5, 3.6, fc="#FEFCBF", ec="#B7791F", lw=1.0, radius=0.1, zorder=5)
    draw_box(ax, 74.7, 25.0, 1.5, 3.6, fc="#FEFCBF", ec="#B7791F", lw=1.0, radius=0.1, zorder=5)
    # Two wire pairs (Aggressor red, Victim blue slightly offset in perspective)
    ax.plot([51.0, 78.0], [28.7, 28.7], color=RED, lw=2.3, zorder=6)
    ax.plot([51.0, 78.0], [29.6, 29.6], color=BLUE, lw=2.0, ls="--", zorder=6)
    # Vertical launch pins at x=51 and x=78
    ax.plot([51.0, 51.0], [21.0, 29.6], color=DARK, lw=1.5, zorder=5)
    ax.plot([78.0, 78.0], [21.0, 29.6], color=DARK, lw=1.5, zorder=5)
    # Bottom-fed SMA bodies underneath POM
    draw_box(ax, 49.9, 18.6, 2.2, 2.7, fc="#ECC94B", ec="#744210", lw=1.2, radius=0.1, zorder=5)
    draw_box(ax, 76.9, 18.6, 2.2, 2.7, fc="#ECC94B", ec="#744210", lw=1.2, radius=0.1, zorder=5)

    # Annotations around test coupon
    ax.annotate("两对平行漆包铜线 (长200 mm, h=4 mm)\n红=主扰线对 | 蓝=受扰线对",
                xy=(64.5, 29.6), xytext=(55.0, 35.8), fontsize=8.5, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=NAVY, lw=1.0),
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2))
    ax.annotate("跨缝铝短接条 / 控阻条\n+ M3 螺栓 (定扭 0.6 N·m)",
                xy=(64.5, 25.8), xytext=(77.5, 34.0), fontsize=8.3, fontweight="bold", color=GREEN,
                bbox=dict(boxstyle="round,pad=0.3", fc="#F0FFF4", ec=GREEN, lw=1.0),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax.annotate("未接 VNA 的远端端口：\n拧上 50 Ω 精密负载\n(测完近端 NEXT 后，\n把 P3/P4 换接此处测 FEXT)",
                xy=(79.1, 19.8), xytext=(83.6, 23.0), fontsize=7.5, color="#744210", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FFFBEB", ec="#D69E2E", lw=1.0),
                arrowprops=dict(arrowstyle="->", color="#B7791F", lw=1.2))

    # Coax cables from VNA ports P1-P4 going to bottom SMA launchers + Ferrite Beads!
    # Cable bundle curving from VNA ports -> across -> up to left SMA launchers
    for idx, (px, pc) in enumerate(zip(port_xs, port_cols)):
        dy = idx * 0.45
        xs_c = [px, px, 35.0, 50.4 + (idx - 1.5) * 0.35, 50.4 + (idx - 1.5) * 0.35]
        ys_c = [8.7, 6.2 + dy, 6.2 + dy, 15.8 + dy * 0.3, 18.6]
        ax.plot(xs_c, ys_c, color=pc, lw=1.4, alpha=0.88, zorder=3)

    # 3 big ferrite clamp beads clipped onto the coax bundle near the coupon!
    for bx in (31.0, 34.5, 38.0):
        draw_box(ax, bx, 5.4, 2.2, 3.1, fc="#2D3748", ec="#000000", lw=1.1, radius=0.3, zorder=6)
    ax.annotate("每根同轴线靠近接头处扣 2–3 颗\n镍锌铁氧体共模磁环 (立创 C53368562)\n★ 必须装！切断外屏蔽层共模地环路",
                xy=(34.5, 8.6), xytext=(26.8, 32.5), fontsize=8.3, fontweight="bold", color=RED,
                bbox=dict(boxstyle="round,pad=0.35", fc="#FFF5F5", ec=RED, lw=1.1),
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))

    # =========================================================================
    # PANEL (b): CLOSE-UP ASSEMBLY ANATOMY (Bottom-Left)
    # =========================================================================
    ax = fig.add_subplot(gs[1, 0])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    draw_box(ax, 0.5, 0.5, 99, 51, fc="#FAFBFD", ec="#CBD5E0", lw=1.2, radius=1.0, zorder=0)
    ax.text(2.5, 48.0, "(b) 试件两大关键部位装法放大解剖图（侧剖面）", fontsize=11.5, fontweight="bold", color=NAVY)

    # Divider line between Left sub-anatomy (SMA+Wire) and Right sub-anatomy (Seam Bolt)
    ax.plot([48.5, 48.5], [3.0, 45.5], color="#CBD5E0", lw=1.2, ls="--")

    # --- Left Sub-Anatomy: Bottom-Fed SMA + PMI Wire Support ---
    ax.text(24.5, 44.0, "① 端口底馈 SMA 与泡沫架线装法", ha="center", fontsize=9.5, fontweight="bold", color=BLUE)
    # POM base with Ø18 clearance hole
    draw_box(ax, 4.0, 8.0, 12.5, 11.0, fc="#E8E4DC", ec="#4A5568", lw=1.2, radius=0.0, zorder=2)
    draw_box(ax, 27.5, 8.0, 17.5, 11.0, fc="#E8E4DC", ec="#4A5568", lw=1.2, radius=0.0, zorder=2)
    ax.text(36.2, 13.5, "POM 底座\n(厚 10 mm)", ha="center", va="center", fontsize=7.8, color=DARK)
    ax.annotate("Ø18 避让通孔\n(SMA 不碰底座)", xy=(22.0, 10.5), xytext=(22.0, 3.0),
                ha="center", fontsize=7.6, color="#975A16", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#975A16", lw=1.0))
    # Conductive Al/CFRP plate sitting flush on POM floor
    draw_box(ax, 4.0, 19.0, 16.0, 3.5, fc="#BEE3F8", ec=BLUE, lw=1.3, radius=0.0, zorder=3)
    draw_box(ax, 24.0, 19.0, 21.0, 3.5, fc="#BEE3F8", ec=BLUE, lw=1.3, radius=0.0, zorder=3)
    ax.text(11.5, 20.7, "铝/碳板 1.5mm", ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=4)
    # SMA flange bolted to underside of conductive plate
    draw_box(ax, 17.0, 17.3, 10.0, 1.7, fc="#ECC94B", ec="#744210", lw=1.2, radius=0.0, zorder=4)
    draw_box(ax, 19.8, 9.5, 4.4, 7.8, fc="#ECC94B", ec="#744210", lw=1.2, radius=0.0, zorder=4)
    # Teflon & center pin going up through Ø4.2 hole to wire at h = 4 mm
    draw_box(ax, 20.6, 19.0, 2.8, 3.5, fc="white", ec="#A0AEC0", lw=0.8, radius=0.0, zorder=4)
    ax.plot([22.0, 22.0], [17.3, 33.0], color="#D69E2E", lw=2.4, zorder=5)
    # Wire running right across PMI foam support
    draw_box(ax, 35.0, 22.5, 4.8, 9.5, fc="#FEFCBF", ec="#B7791F", lw=1.1, radius=0.1, zorder=4)
    ax.plot([22.0, 44.5], [33.0, 33.0], color=RED, lw=2.6, zorder=6)
    ax.add_patch(patches.Circle((22.0, 33.0), 0.9, fc="#A0AEC0", ec=DARK, lw=0.8, zorder=7))
    # Height arrow h=4.0 mm
    ax.annotate("", xy=(28.5, 22.5), xytext=(28.5, 33.0),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.2))
    ax.text(28.5, 27.8, "h=4.0mm", ha="center", va="center", fontsize=7.4, fontweight="bold", color=RED,
            bbox=dict(fc="white", ec="none", pad=0.6))
    ax.annotate("中心针直接焊导线\n(引脚尽量短直!)", xy=(22.0, 33.4), xytext=(15.5, 38.5),
                ha="center", fontsize=7.8, fontweight="bold", color=DARK,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#718096", lw=0.8),
                arrowprops=dict(arrowstyle="->", color=DARK, lw=1.0))
    ax.annotate("PMI 泡沫支架\n(顶面 0.55mm 浅槽)", xy=(37.4, 32.0), xytext=(37.4, 38.5),
                ha="center", fontsize=7.6, color="#975A16", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#975A16", lw=1.0))
    ax.annotate("SMA 法兰紧贴板底\n(碳板底需磨光涂银浆)", xy=(17.0, 17.8), xytext=(11.0, 11.2),
                ha="center", fontsize=7.2, color="#744210", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="#FFFBEB", ec="#D69E2E", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#744210", lw=0.9))

    # --- Right Sub-Anatomy: Seam Fastener + Controlled Rc Strap ---
    ax.text(74.5, 44.0, "② 拼缝螺栓与 2 mm 气隙装法", ha="center", fontsize=9.5, fontweight="bold", color=GREEN)
    # POM base with two Ø6.5 nut clearance holes + central Ø2 dowel pin
    draw_box(ax, 52.0, 8.0, 9.5, 11.0, fc="#E8E4DC", ec="#4A5568", lw=1.2, radius=0.0, zorder=2)
    draw_box(ax, 66.5, 8.0, 15.0, 11.0, fc="#E8E4DC", ec="#4A5568", lw=1.2, radius=0.0, zorder=2)
    draw_box(ax, 86.5, 8.0, 9.5, 11.0, fc="#E8E4DC", ec="#4A5568", lw=1.2, radius=0.0, zorder=2)
    # Left Al half-plate and Right CFRP half-plate with 2 mm air gap
    draw_box(ax, 52.0, 19.0, 20.0, 3.5, fc="#BEE3F8", ec=BLUE, lw=1.3, radius=0.0, zorder=3)
    draw_box(ax, 76.0, 19.0, 20.0, 3.5, fc="#CBD5E0", ec="#2D3748", lw=1.3, radius=0.0, hatch="////", zorder=3)
    ax.text(57.2, 20.7, "左:铝板", ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY,
            bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85), zorder=4)
    ax.text(90.8, 20.7, "右:CFRP", ha="center", va="center", fontsize=7.5, fontweight="bold", color=DARK,
            bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.88), zorder=4)
    # 2 mm air seam highlight + removable Ø2 plastic dowel pin
    draw_box(ax, 72.0, 19.0, 4.0, 3.5, fc="#FFF5F5", ec=RED, lw=0.9, radius=0.0, ls="--", zorder=3)
    draw_box(ax, 73.1, 12.5, 1.8, 9.5, fc="#9AE6B4", ec=GREEN, lw=1.0, radius=0.1, zorder=4)
    ax.annotate("Ø2 塑料定位销\n(锁死 2.0mm 气隙\n测整板时拔出)", xy=(74.0, 14.0), xytext=(74.0, 3.0),
                ha="center", fontsize=7.4, color=GREEN, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))

    # Top bridge strap (Al strap or Rc resistor strap)
    draw_box(ax, 60.5, 22.8, 27.0, 3.2, fc="#C6F6D5", ec=GREEN, lw=1.4, radius=0.1, zorder=5)
    # Tiny controlled resistor block drawn in center of strap as option
    draw_box(ax, 71.5, 23.3, 5.0, 2.2, fc="#2D3748", ec="black", lw=0.8, radius=0.1, zorder=6)
    ax.text(74.0, 24.4, "Rc", ha="center", va="center", fontsize=6.8, color="white", fontweight="bold", zorder=7)
    # Two M3 bolts + Belleville washers + bottom nuts inside Ø6.5 holes
    for bx in (64.0, 84.0):
        # Bolt head + Belleville washer
        draw_box(ax, bx - 1.8, 27.2, 3.6, 2.2, fc="#A0AEC0", ec=DARK, lw=1.0, radius=0.1, zorder=7)
        draw_box(ax, bx - 2.3, 26.0, 4.6, 1.2, fc="#F6AD55", ec=ORANGE, lw=0.9, radius=0.1, zorder=7)
        # Bolt shaft
        draw_box(ax, bx - 0.9, 13.5, 1.8, 12.5, fc="#CBD5E0", ec=DARK, lw=0.9, radius=0.0, zorder=6)
        # Bottom nut in POM Ø6.5 pocket
        draw_box(ax, bx - 1.9, 14.5, 3.8, 2.2, fc="#A0AEC0", ec=DARK, lw=1.0, radius=0.1, zorder=7)

    ax.annotate("M3 螺钉 + 碟形弹垫\n定扭锁紧 0.60 N·m", xy=(64.0, 29.5), xytext=(61.0, 37.5),
                ha="center", fontsize=7.8, fontweight="bold", color=ORANGE,
                bbox=dict(boxstyle="round,pad=0.25", fc="#FFFAF0", ec=ORANGE, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.1))
    ax.annotate("跨缝铝条 (或 50/500 mΩ\n合金电阻控阻条)\n碳板孔周 800目磨光", xy=(84.0, 26.0), xytext=(86.5, 37.0),
                ha="center", fontsize=7.5, fontweight="bold", color=GREEN,
                bbox=dict(boxstyle="round,pad=0.25", fc="#F0FFF4", ec=GREEN, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.1))

    # =========================================================================
    # PANEL (c): PRE-TEST 4-WIRE CALIBRATION HOOKUPS (Bottom-Right)
    # =========================================================================
    ax = fig.add_subplot(gs[1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    draw_box(ax, 0.5, 0.5, 99, 51, fc="#FAFBFD", ec="#CBD5E0", lw=1.2, radius=1.0, zorder=0)
    ax.text(2.5, 48.0, "(c) 实测前两项四线法标定接线图（零拟合关键！）", fontsize=11.5, fontweight="bold", color=NAVY)

    ax.plot([51.0, 51.0], [3.0, 45.5], color="#CBD5E0", lw=1.2, ls="--")

    # --- Left: 50x50 mm CFRP Van der Pauw ---
    ax.text(25.5, 44.0, "① CFRP 电导率自测 (范德堡法)", ha="center", fontsize=9.3, fontweight="bold", color=NAVY)
    # 50x50 square coupon
    draw_box(ax, 13.5, 16.5, 24.0, 21.0, fc="#CBD5E0", ec="#2D3748", lw=1.5, radius=0.0, hatch="///", zorder=2)
    ax.text(25.5, 27.0, "50×50 mm\n同批次 CFRP\n标定小样片", ha="center", va="center", fontsize=8.0, fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.88), zorder=4)
    # 4 Silver-paste corner electrodes (covering thickness edge!)
    corners = [(13.5, 16.5, "1"), (37.5, 16.5, "2"), (37.5, 37.5, "3"), (13.5, 37.5, "4")]
    for cx, cy, cl in corners:
        ax.add_patch(patches.Circle((cx, cy), 1.8, fc="#EDF2F7", ec="#718096", lw=1.3, zorder=5))
        ax.text(cx, cy, cl, ha="center", va="center", fontsize=7.5, fontweight="bold", color=DARK, zorder=6)
    # 4-wire meter box at bottom
    draw_box(ax, 7.5, 3.0, 36.0, 7.2, fc="#EDF2F7", ec=NAVY, lw=1.3, radius=0.5, zorder=3)
    ax.text(25.5, 6.6, "台式万用表 (4W Ω 档) / 四线毫欧表\n正常读数 8–12 mΩ → 旋转90°测 R2",
            ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
    # 4 Kelvin leads: 1->I+, 2->I-, 3->V-, 4->V+
    ax.plot([13.5, 13.5], [14.7, 10.2], color=RED, lw=1.8, zorder=4)
    ax.plot([37.5, 37.5], [14.7, 10.2], color=DARK, lw=1.8, zorder=4)
    ax.plot([11.7, 6.0, 6.0, 19.5, 19.5], [37.5, 37.5, 12.2, 12.2, 10.2], color=BLUE, lw=1.6, zorder=4)
    ax.plot([39.3, 45.0, 45.0, 31.5, 31.5], [37.5, 37.5, 12.2, 12.2, 10.2], color=GREEN, lw=1.6, zorder=4)
    ax.text(11.5, 12.5, "I+", fontsize=7.8, fontweight="bold", color=RED)
    ax.text(38.6, 12.5, "I−", fontsize=7.8, fontweight="bold", color=DARK)
    ax.text(6.0, 38.6, "V+(角4)", ha="center", fontsize=7.3, fontweight="bold", color=BLUE)
    ax.text(44.5, 38.6, "V−(角3)", ha="center", fontsize=7.3, fontweight="bold", color=GREEN)
    ax.text(25.5, 41.2, "★ 四角侧面厚度断面涂满导电银浆", ha="center", fontsize=7.3, fontweight="bold", color=RED)

    # --- Right: Single Fastener Rc Kelvin Measurement ---
    ax.text(75.5, 44.0, "② 单颗紧固件接触电阻 Rc 标定", ha="center", fontsize=9.3, fontweight="bold", color=GREEN)
    # Left Al & Right CFRP top view + bridge strap
    draw_box(ax, 54.5, 19.5, 19.0, 14.0, fc="#BEE3F8", ec=BLUE, lw=1.3, radius=0.0, zorder=2)
    draw_box(ax, 76.5, 19.5, 19.0, 14.0, fc="#CBD5E0", ec="#2D3748", lw=1.3, radius=0.0, hatch="///", zorder=2)
    draw_box(ax, 67.0, 24.5, 16.0, 4.0, fc="#68D391", ec=GREEN, lw=1.3, radius=0.1, zorder=4)
    ax.add_patch(patches.Circle((70.0, 26.5), 1.1, fc="white", ec=DARK, lw=1.0, zorder=5))
    ax.add_patch(patches.Circle((80.0, 26.5), 1.1, fc="white", ec=DARK, lw=1.0, zorder=5))
    ax.text(59.0, 21.8, "铝板", fontsize=8.0, fontweight="bold", color=NAVY, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85))
    ax.text(89.5, 21.8, "CFRP", fontsize=8.0, fontweight="bold", color=DARK, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.88))
    ax.text(75.0, 30.8, "2mm 缝", ha="center", fontsize=7.2, color=RED, fontweight="bold", bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.9))

    # 4 Kelvin probes touching outside (I+, I-) and inside near gap (V+, V-)
    probes = [(58.5, 26.5, RED, "I+"), (65.0, 26.5, BLUE, "V+"), (85.0, 26.5, GREEN, "V−"), (91.5, 26.5, DARK, "I−")]
    for px, py, pc, pl in probes:
        ax.add_patch(patches.Circle((px, py), 0.9, fc=pc, ec="white", lw=0.7, zorder=6))
        ax.plot([px, px], [py + 0.9, 37.5], color=pc, lw=1.8, zorder=5)
        ax.text(px, 38.6, pl, ha="center", fontsize=8.0, fontweight="bold", color=pc)

    draw_box(ax, 53.0, 2.8, 44.5, 12.6, fc="#F0FFF4", ec=GREEN, lw=1.2, radius=0.5, zorder=3)
    ax.text(75.2, 9.1, "每次锁紧后、测 VNA 前先点测：\n• 外两针通流 (I+/I−)，内两针测压降 (V+/V−)\n• 读数扣去铝条本体阻 (0.35 mΩ) = 真实 Rc\n• 直接代入 TC-DG-MTL 实现零拟合对照！",
            ha="center", va="center", fontsize=7.2, color="#22543D", fontweight="bold")

    fig.suptitle("E7 金属–CFRP 紧固件拼缝串扰实物实验搭建与标定全图解", fontsize=14.0, fontweight="bold", color=NAVY, y=0.985)
    fig.savefig(OUT_WS, bbox_inches="tight", dpi=230)
    fig.savefig(OUT_ART, bbox_inches="tight", dpi=230)
    plt.close(fig)
    print("Saved bench setup diagram to:", OUT_WS)


if __name__ == "__main__":
    main()
