# -*- coding: utf-8 -*-
"""
Generate factory-ready, GB/T-style A4 Landscape vector PDF mechanical engineering drawings
directly from the exact same coordinate definitions as generate_e7_cad.py:
  1. E7_加工工程图_发深圳高为_CFRP.pdf      (3 pages: CFRP half, full, calib samples)
  2. E7_加工工程图_发嘉立创_铝板与POM.pdf    (4 pages: Al half, full, strap, POM jig w/ section view)
  3. E7_加工工程图_全套8件汇总.pdf           (all 8 pages incl. PMI foam support)
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages

from generate_e7_cad import (
    OUT_DIR,
    T_PLATE, W_PLATE, L_FULL, L_HALF,
    D_M3_HOLE, FASTENER_Y, X_FAST_L, X_FAST_R,
    STRAP_L, STRAP_W, STRAP_HOLE_X,
    SMA_Y, X_SMA_L, X_SMA_R, D_SMA_CENTER, D_SMA_MOUNT, SMA_MOUNT_DX,
    POM_L, POM_W, POM_T, POCKET_L, POCKET_W, POCKET_DEPTH,
    D_SMA_BOTTOM_CLEAR, D_NUT_BOTTOM_CLEAR, D_DOWEL_PIN, DOWEL_Y,
    get_half_plate_holes, get_full_plate_holes,
)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#1B365D"
RED = "#C53030"
BLUE = "#2B6CB0"
GREEN = "#2F855A"
DARK = "#1A202C"
DIM_C = "#1E40AF"


def new_a4_sheet(title: str, part_file: str, material: str, thick_str: str, qty: str,
                 tol: str, process_note: str, alert_note: str, page_tag: str):
    """Create a standard A4 Landscape (11.69 x 8.27 in) engineering sheet with border & title block."""
    fig = plt.figure(figsize=(11.69, 8.27), facecolor="white")
    # Outer frame axis [0..297] x [0..210] mm
    ax_bg = fig.add_axes([0, 0, 1, 1])
    ax_bg.set_xlim(0, 297)
    ax_bg.set_ylim(0, 210)
    ax_bg.axis("off")

    # Standard drawing border (left 12 mm binding margin, others 8 mm)
    ax_bg.add_patch(patches.Rectangle((12, 8), 277, 194, fc="none", ec=DARK, lw=1.4))
    ax_bg.add_patch(patches.Rectangle((10, 6), 281, 198, fc="none", ec="#94A3B8", lw=0.6))

    # Top header banner
    ax_bg.add_patch(patches.Rectangle((12, 191), 277, 11, fc="#F1F5F9", ec=DARK, lw=0.9))
    ax_bg.text(16, 196.5, f"机械加工工程图 — {title}", va="center", fontsize=12.5, fontweight="bold", color=NAVY)
    ax_bg.text(285, 196.5, f"单位: mm  |  对应源图: {part_file}  |  {page_tag}",
               va="center", ha="right", fontsize=8.3, color="#334155", fontweight="bold")

    # Title block at bottom-right (x: 175..289, y: 8..46)
    ax_bg.add_patch(patches.Rectangle((175, 8), 114, 38, fc="#FAFBFD", ec=DARK, lw=1.1))
    # Horizontal dividers
    for y in (16, 24, 32, 39):
        ax_bg.plot([175, 289], [y, y], color=DARK, lw=0.7)
    ax_bg.plot([201, 201], [8, 46], color=DARK, lw=0.7)
    ax_bg.plot([246, 246], [24, 39], color=DARK, lw=0.7)
    ax_bg.plot([264, 264], [24, 39], color=DARK, lw=0.7)

    rows = [
        (42.5, "零件名称", title, None, None),
        (35.5, "推荐材料", material, "板厚", thick_str),
        (28.0, "加工数量", qty, "未注公差", tol),
        (20.0, "表面工艺", process_note, None, None),
        (12.0, "关键警示", alert_note, None, None),
    ]
    for y, k1, v1, k2, v2 in rows:
        ax_bg.text(188, y, k1, ha="center", va="center", fontsize=8.0, fontweight="bold", color=NAVY)
        if k2 is None:
            col = RED if k1 == "关键警示" else DARK
            bld = "bold" if k1 in ("关键警示", "零件名称") else "normal"
            ax_bg.text(203, y, v1, ha="left", va="center", fontsize=7.8, fontweight=bld, color=col)
        else:
            ax_bg.text(203, y, v1, ha="left", va="center", fontsize=7.8, fontweight="bold" if k1 == "加工数量" else "normal", color=DARK)
            ax_bg.text(255, y, k2, ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY)
            ax_bg.text(266, y, v2, ha="left", va="center", fontsize=7.8, fontweight="bold", color=DARK)

    # Bottom-left process checklist box (x: 12..175, y: 8..25)
    ax_bg.add_patch(patches.Rectangle((12, 8), 163, 17, fc="#FFFBEB", ec=DARK, lw=0.8))
    ax_bg.text(15, 20.5, "通用加工技术要求（请与 DXF / STEP 源图核对一致后上机）：",
               fontsize=7.8, fontweight="bold", color="#92400E")
    ax_bg.text(15, 13.0, "1. 坐标原点 (0, 0) 均位于零件左下角，与对应 DXF/STEP 文件严格 1:1 一致；\n"
                         "2. 所有外形与通孔边缘去毛刺倒钝，严禁影响孔径与平面度（平面度 ≤ 0.10 mm）。",
               fontsize=7.3, color=DARK, va="center")
    return fig, ax_bg


def draw_dim_h(ax, x1, x2, y_dim, y_ref1, y_ref2, label, text_offset=2.2):
    ax.plot([x1, x1], [y_ref1, y_dim + (1.5 if y_dim > y_ref1 else -1.5)], color=DIM_C, lw=0.65)
    ax.plot([x2, x2], [y_ref2, y_dim + (1.5 if y_dim > y_ref2 else -1.5)], color=DIM_C, lw=0.65)
    ax.annotate("", xy=(x1, y_dim), xytext=(x2, y_dim),
                arrowprops=dict(arrowstyle="<->", color=DIM_C, lw=0.9))
    ax.text(0.5 * (x1 + x2), y_dim + text_offset, label, ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=DIM_C,
            bbox=dict(fc="white", ec="none", pad=0.4))


def draw_dim_v(ax, y1, y2, x_dim, x_ref1, x_ref2, label, text_offset=-3.0):
    ax.plot([x_ref1, x_dim + (1.5 if x_dim > x_ref1 else -1.5)], [y1, y1], color=DIM_C, lw=0.65)
    ax.plot([x_ref2, x_dim + (1.5 if x_dim > x_ref2 else -1.5)], [y2, y2], color=DIM_C, lw=0.65)
    ax.annotate("", xy=(x_dim, y1), xytext=(x_dim, y2),
                arrowprops=dict(arrowstyle="<->", color=DIM_C, lw=0.9))
    ax.text(x_dim + text_offset, 0.5 * (y1 + y2), label, ha="center", va="center",
            rotation=90, fontsize=8.2, fontweight="bold", color=DIM_C,
            bbox=dict(fc="white", ec="none", pad=0.4))


def draw_hole_table(ax_bg, x0, y_top, width, title, headers, rows, font_pt=7.0):
    """Draw a crisp engineering hole coordinate table in sheet coordinates (mm)."""
    row_h = 5.4
    n_rows = len(rows)
    total_h = 6.5 + (n_rows + 1) * row_h
    ax_bg.add_patch(patches.Rectangle((x0, y_top - total_h), width, total_h, fc="white", ec=DARK, lw=0.9))
    # Table title bar
    ax_bg.add_patch(patches.Rectangle((x0, y_top - 6.5), width, 6.5, fc=NAVY, ec=DARK, lw=0.8))
    ax_bg.text(x0 + width / 2.0, y_top - 3.25, title, ha="center", va="center",
               fontsize=8.0, fontweight="bold", color="white")
    # Column splits (relative widths)
    if len(headers) == 5:
        fracs = [0.16, 0.19, 0.19, 0.20, 0.26]
    else:
        fracs = [1.0 / len(headers)] * len(headers)
    xs = [x0]
    for f in fracs:
        xs.append(xs[-1] + f * width)

    # Header row
    yh = y_top - 6.5 - row_h
    ax_bg.add_patch(patches.Rectangle((x0, yh), width, row_h, fc="#E2E8F0", ec=DARK, lw=0.6))
    for ci, h in enumerate(headers):
        ax_bg.text(0.5 * (xs[ci] + xs[ci + 1]), yh + row_h / 2.0, h,
                   ha="center", va="center", fontsize=font_pt, fontweight="bold", color=NAVY)
    for x in xs[1:-1]:
        ax_bg.plot([x, x], [y_top - total_h, y_top - 6.5], color="#94A3B8", lw=0.5)

    for ri, r in enumerate(rows):
        yr = yh - (ri + 1) * row_h
        if ri % 2 == 1:
            ax_bg.add_patch(patches.Rectangle((x0, yr), width, row_h, fc="#F8FAFC", ec="none"))
        ax_bg.plot([x0, x0 + width], [yr, yr], color="#CBD5E1", lw=0.5)
        for ci, val in enumerate(r):
            ax_bg.text(0.5 * (xs[ci] + xs[ci + 1]), yr + row_h / 2.0, val,
                       ha="center", va="center", fontsize=font_pt,
                       fontweight="bold" if ci == 0 else "normal", color=DARK)


def page_half_plate(side: str, is_cfrp: bool, page_tag: str):
    if is_cfrp:
        title = "CFRP 碳纤维半板（右半板，拼缝试件）"
        pfile = "01_CFRP_HalfPlate_119x120x1p5mm.dxf"
        mat = "T300 全碳 3K 实心板"
        qty = "3 片（2用+1备）"
        tol = "±0.10 mm"
        proc = "金刚石铣刀水冷切割，孔壁无毛边分层"
        alert = "★ 100%全碳无玻纤芯！表面哑光无绝缘清漆！"
        fc, hatch = "#E5E7EB", "///"
    else:
        title = "铝合金半板（左半板，拼缝试件）"
        pfile = "01_Al_HalfPlate_119x120x1p5mm.step"
        mat = "6061-T6 (或1060纯铝)"
        qty = "3 件（2用+1备）"
        tol = "±0.05 mm"
        proc = "无表面处理，仅去毛刺保持导电态"
        alert = "★ 严禁阳极氧化！必须本色导电原面！"
        fc, hatch = "#DBEAFE", None

    fig, ax_bg = new_a4_sheet(title, pfile, mat, "1.50 mm", qty, tol, proc, alert, page_tag)
    ax = fig.add_axes([0.06, 0.16, 0.50, 0.72])
    ax.add_patch(patches.Rectangle((0, 0), L_HALF, W_PLATE, fc=fc, ec=DARK, lw=1.6, hatch=hatch))
    # Centerline y = 60
    ax.plot([-6, L_HALF + 6], [60, 60], color="#64748B", lw=0.7, ls="-.")

    holes = get_half_plate_holes(side)
    tbl_rows = []
    for idx, (hx, hy, hd, lbl) in enumerate(holes, 1):
        col = RED if lbl == "M3" else (BLUE if lbl == "SMA_CTR" else GREEN)
        ax.add_patch(patches.Circle((hx, hy), hd / 2.0, fc="white", ec=col, lw=1.2, zorder=5))
        ax.plot([hx - hd * 0.8, hx + hd * 0.8], [hy, hy], color=col, lw=0.5, zorder=6)
        ax.plot([hx, hx], [hy - hd * 0.8, hy + hd * 0.8], color=col, lw=0.5, zorder=6)
        hid = f"H{idx}"
        ox = -5.5 if (lbl == "M3" and side == "left") else (5.5 if lbl == "M3" else (0.0 if lbl == "SMA_CTR" else (-5.0 if hx < (20 if side == "left" else 99) else 5.0)))
        oy = 4.2 if lbl == "SMA_CTR" else (0.0 if lbl == "M3" else -5.0)
        ax.text(hx + ox, hy + oy, hid, ha="center", va="center", fontsize=7.0, fontweight="bold", color=col,
                bbox=dict(fc="white", ec="none", pad=0.25, alpha=0.85), zorder=7)
        role = "M3拼缝通孔" if lbl == "M3" else ("SMA中心穿孔" if lbl == "SMA_CTR" else "SMA安装M2.5")
        tbl_rows.append([hid, f"{hx:.1f}", f"{hy:.1f}", f"Ø{hd:.1f} 贯通", role])

    # Outer dimensions
    draw_dim_h(ax, 0, L_HALF, W_PLATE + 11, W_PLATE, W_PLATE, "119.0", text_offset=3.2)
    draw_dim_v(ax, 0, W_PLATE, -13, 0, 0, "120.0", text_offset=-4.2)
    # Key X coordinates
    x_fast = X_FAST_L if side == "left" else (X_FAST_R - 121.0)
    x_sma = X_SMA_L if side == "left" else (X_SMA_R - 121.0)
    draw_dim_h(ax, 0, x_sma, -11, 0, 50, f"{x_sma:.1f}", text_offset=-3.4)
    if side == "left":
        draw_dim_h(ax, x_fast, L_HALF, -11, 20, 0, "3.5", text_offset=-3.4)
    else:
        draw_dim_h(ax, 0, x_fast, -21, 0, 20, "3.5", text_offset=-3.4)

    # Origin mark
    ax.plot(0, 0, "ko", ms=4, zorder=8)
    ax.text(-3, -6, "(0,0)", fontsize=7.5, fontweight="bold", ha="right")
    ax.set_xlim(-24, L_HALF + 16); ax.set_ylim(-29, W_PLATE + 20)
    ax.set_aspect("equal"); ax.axis("off")

    draw_hole_table(ax_bg, 175, 185, 114, "全部通孔坐标表（原点位于左下角，共 10 孔）",
                    ["编号", "X (mm)", "Y (mm)", "孔径/深度", "用途说明"], tbl_rows, font_pt=7.0)
    # Summary note under table
    ax_bg.text(176, 54, "★ 孔径汇总：4×Ø3.2（M3紧固件）+ 2×Ø4.2（SMA中心）+ 4×Ø2.6（SMA安装）\n"
                        "★ 厚度：1.50 mm；所有孔均为全贯通圆孔，无攻牙、无沉头。",
               fontsize=7.4, fontweight="bold", color=NAVY)
    return fig


def page_full_plate(is_cfrp: bool, page_tag: str):
    if is_cfrp:
        title = "CFRP 碳纤维整板（连续无拼缝对照）"
        pfile = "02_CFRP_FullPlate_240x120x1p5mm.dxf"
        mat = "T300 全碳 3K 实心板"
        qty = "1 片"
        tol = "±0.10 mm"
        proc = "金刚石铣刀水冷切割，孔壁光滑无毛刺"
        alert = "★ 100%全碳无玻纤芯！表面哑光无绝缘清漆！"
        fc, hatch = "#E5E7EB", "///"
    else:
        title = "铝合金整板（连续基线标定板）"
        pfile = "02_Al_FullPlate_240x120x1p5mm.step"
        mat = "6061-T6 (或1060纯铝)"
        qty = "1 件"
        tol = "±0.05 mm"
        proc = "无表面处理，仅去毛刺保持导电态"
        alert = "★ 严禁阳极氧化！必须本色导电原面！"
        fc, hatch = "#DBEAFE", None

    fig, ax_bg = new_a4_sheet(title, pfile, mat, "1.50 mm", qty, tol, proc, alert, page_tag)
    ax = fig.add_axes([0.05, 0.25, 0.53, 0.56])
    ax.add_patch(patches.Rectangle((0, 0), L_FULL, W_PLATE, fc=fc, ec=DARK, lw=1.6, hatch=hatch))
    ax.plot([-8, L_FULL + 8], [60, 60], color="#64748B", lw=0.7, ls="-.")
    ax.plot([120, 120], [-8, W_PLATE + 8], color="#64748B", lw=0.7, ls="-.")

    holes = get_full_plate_holes()
    tbl_rows = []
    for idx, (hx, hy, hd, lbl) in enumerate(holes, 1):
        col = BLUE if lbl == "SMA_CTR" else GREEN
        ax.add_patch(patches.Circle((hx, hy), hd / 2.0, fc="white", ec=col, lw=1.2, zorder=5))
        hid = f"S{idx}"
        if lbl == "SMA_CTR":
            ax.text(hx, hy + 6.5, hid, ha="center", va="center", fontsize=6.8, fontweight="bold", color=col,
                    bbox=dict(fc="white", ec="none", pad=0.2))
        role = "SMA中心穿孔" if lbl == "SMA_CTR" else "SMA安装M2.5"
        tbl_rows.append([hid, f"{hx:.1f}", f"{hy:.1f}", f"Ø{hd:.1f} 贯通", role])

    draw_dim_h(ax, 0, L_FULL, W_PLATE + 14, W_PLATE, W_PLATE, "240.0", text_offset=4.5)
    draw_dim_v(ax, 0, W_PLATE, -16, 0, 0, "120.0", text_offset=-5.5)
    draw_dim_h(ax, 0, X_SMA_L, -14, 0, 50, "20.0", text_offset=-4.5)
    draw_dim_h(ax, X_SMA_L, X_SMA_R, -14, 50, 50, "200.0 (线长跨距)", text_offset=-4.5)
    ax.plot(0, 0, "ko", ms=3.5, zorder=8)
    ax.text(-4, -8, "(0,0)", fontsize=7.2, fontweight="bold", ha="right")
    ax.set_xlim(-28, L_FULL + 14); ax.set_ylim(-26, W_PLATE + 24)
    ax.set_aspect("equal"); ax.axis("off")

    draw_hole_table(ax_bg, 175, 185, 114, "全部 SMA 端口孔坐标表（共 12 孔，无中间拼缝孔）",
                    ["编号", "X (mm)", "Y (mm)", "孔径/深度", "用途说明"], tbl_rows, font_pt=6.8)
    ax_bg.text(176, 52, "★ 孔径汇总：4×Ø4.2（SMA中心）+ 8×Ø2.6（M2.5安装孔，孔距 12.2 mm）\n"
                        "★ 整板无拼缝，用于全铝/全碳连续参考面基准校准。",
               fontsize=7.3, fontweight="bold", color=NAVY)
    return fig


def page_calib_samples(page_tag: str):
    fig, ax_bg = new_a4_sheet(
        "同批次准各向同性 CFRP 电导率标定样片（2 片）",
        "03_CFRP_CalibSamples_1p5mm.dxf",
        "与半板同张 T300 3K 碳板", "1.50 mm", "1 套（2 片 50×50）", "±0.10 mm",
        "直接从大板余料切出，边缘平滑无毛刺",
        "★ 必须与半板出自同一张大板！无清漆、全碳无玻纤芯！",
        page_tag,
    )
    ax = fig.add_axes([0.07, 0.22, 0.48, 0.60])
    rects = [
        (0, 0, 50, 50, "样片 #1\n50.0 × 50.0 mm\n四线范德堡法标定"),
        (60, 0, 50, 50, "样片 #2 (备用)\n50.0 × 50.0 mm\n同批次复测验证"),
    ]
    for x0, y0, w, h, lbl in rects:
        ax.add_patch(patches.Rectangle((x0, y0), w, h, fc="#E5E7EB", ec=DARK, lw=1.5, hatch="///"))
        ax.text(x0 + w / 2.0, y0 + h / 2.0, lbl, ha="center", va="center", fontsize=8.2, fontweight="bold",
                bbox=dict(fc="white", ec="none", pad=1.2, alpha=0.92))

    draw_dim_h(ax, 0, 50, -9, 0, 0, "50.0", text_offset=-3.0)
    draw_dim_h(ax, 60, 110, -9, 0, 0, "50.0", text_offset=-3.0)
    draw_dim_v(ax, 0, 50, -10, 0, 0, "50.0", text_offset=-3.5)
    ax.set_xlim(-20, 120); ax.set_ylim(-18, 62); ax.set_aspect("equal"); ax.axis("off")

    draw_hole_table(
        ax_bg, 175, 185, 114, "标定小样片明细（无圆孔，纯外形切割）",
        ["编号", "长 (mm)", "宽 (mm)", "厚 (mm)", "测试用途"],
        [
            ["#1", "50.0", "50.0", "1.50", "四线范德堡电导率标定"],
            ["#2", "50.0", "50.0", "1.50", "同批次复测备份"],
        ],
        font_pt=7.5,
    )
    ax_bg.text(176, 145, "说明：\n• 仅做准各向同性 3K 碳纤维板实验，切 2 片 50×50 mm 正方片即可；\n"
                         "• 实验室四角涂满导电银浆，15 分钟即可用范德堡法测出精确电导率 σ。",
               fontsize=7.8, color=DARK, va="top")
    return fig


def page_fastener_strap(page_tag: str):
    fig, ax_bg = new_a4_sheet(
        "跨缝紧固件短接条（M3 螺栓压接片）",
        "03_Al_FastenerStrap_14x5x1p5mm.step",
        "6061-T6 (或1060纯铝)", "1.50 mm", "6 件（含备用）", "±0.05 mm",
        "无表面处理，仅去毛刺保持导电态",
        "★ 严禁阳极氧化！必须本色导电原面！",
        page_tag,
    )
    ax = fig.add_axes([0.07, 0.25, 0.48, 0.56])
    ax.add_patch(patches.Rectangle((0, 0), STRAP_L, STRAP_W, fc="#DBEAFE", ec=DARK, lw=1.8))
    ax.plot([-1.5, STRAP_L + 1.5], [STRAP_W / 2.0, STRAP_W / 2.0], color="#64748B", lw=0.7, ls="-.")
    for idx, hx in enumerate(STRAP_HOLE_X, 1):
        cx = STRAP_L / 2.0 + hx
        cy = STRAP_W / 2.0
        ax.add_patch(patches.Circle((cx, cy), D_M3_HOLE / 2.0, fc="white", ec=RED, lw=1.4, zorder=5))
        ax.plot([cx, cx], [-0.8, STRAP_W + 0.8], color=RED, lw=0.6, ls="-.")
        ax.text(cx, cy + 3.25, f"B{idx} (Ø3.2)", ha="center", va="center", fontsize=8.0, fontweight="bold", color=RED,
                bbox=dict(fc="white", ec="none", pad=0.3))

    draw_dim_h(ax, 0, STRAP_L, STRAP_W + 2.8, STRAP_W, STRAP_W, "14.0", text_offset=0.6)
    draw_dim_h(ax, 2.5, 11.5, -2.0, 2.5, 2.5, "9.0 (两孔中心距)", text_offset=-0.7)
    draw_dim_h(ax, 0, 2.5, -3.8, 0, 2.5, "2.5", text_offset=-0.7)
    draw_dim_v(ax, 0, STRAP_W, -2.4, 0, 0, "5.0", text_offset=-0.9)
    ax.set_xlim(-4.5, STRAP_L + 2.5); ax.set_ylim(-5.2, STRAP_W + 4.5); ax.set_aspect("equal"); ax.axis("off")

    draw_hole_table(
        ax_bg, 175, 185, 114, "短接条通孔坐标表（原点左下角，板厚 1.50 mm）",
        ["编号", "X (mm)", "Y (mm)", "孔径/深度", "用途说明"],
        [
            ["B1", "2.5", "2.5", "Ø3.2 贯通", "左铝板 M3 螺钉孔"],
            ["B2", "11.5", "2.5", "Ø3.2 贯通", "右碳板 M3 螺钉孔"],
        ],
        font_pt=7.5,
    )
    ax_bg.text(176, 145, "配合说明：\n• 两孔距 9.0 mm，精确匹配左右半板拼缝孔位（x=115.5 与 124.5 mm）；\n"
                         "• 实测控阻工况时，可在同类尺寸 FR4 小条中间焊 50/500 mΩ 合金电阻。",
               fontsize=7.6, color=DARK, va="top")
    return fig


def page_pom_basejig(page_tag: str):
    fig, ax_bg = new_a4_sheet(
        "POM（赛钢）绝缘定位底座（带 1.5 mm 沉槽与底部避让孔）",
        "04_POM_BaseJig_256x136x10mm.step",
        "POM（黑色或白色赛钢）", "10.00 mm", "1 件", "±0.05 mm",
        "原色 CNC 精铣，去毛刺，沉槽底面平整",
        "★ 沉槽深1.50(许R2清角)；2×Ø2盲孔深6.0！",
        page_tag,
    )
    # Top view (upper-left)
    ax = fig.add_axes([0.05, 0.40, 0.53, 0.48])
    ax.add_patch(patches.Rectangle((0, 0), POM_L, POM_W, fc="#F5F2EB", ec=DARK, lw=1.6))
    px0, py0 = (POM_L - POCKET_L) / 2.0, (POM_W - POCKET_W) / 2.0
    ax.add_patch(patches.Rectangle((px0, py0), POCKET_L, POCKET_W, fc="white", ec=BLUE, lw=1.2, ls="--"))
    ax.plot([-8, POM_L + 8], [POM_W / 2.0, POM_W / 2.0], color="#64748B", lw=0.6, ls="-.")
    ax.plot([POM_L / 2.0, POM_L / 2.0], [-8, POM_W + 8], color="#64748B", lw=0.6, ls="-.")

    for gx in (X_SMA_L, X_SMA_R):
        for gy in SMA_Y:
            ax.add_patch(patches.Circle((gx + 8.0, gy + 68.0), D_SMA_BOTTOM_CLEAR / 2.0, fc="#FEF3C7", ec="#B45309", lw=1.1))
    for gx in (X_FAST_L, X_FAST_R):
        for gy in FASTENER_Y:
            ax.add_patch(patches.Circle((gx + 8.0, gy + 68.0), D_NUT_BOTTOM_CLEAR / 2.0, fc="#FEE2E2", ec=RED, lw=1.0))
    for gy in DOWEL_Y:
        ax.add_patch(patches.Circle((128.0, gy + 68.0), D_DOWEL_PIN / 2.0, fc="#DCFCE7", ec=GREEN, lw=1.2))

    draw_dim_h(ax, 0, POM_L, POM_W + 14, POM_W, POM_W, "256.0", text_offset=4.5)
    draw_dim_h(ax, px0, px0 + POCKET_L, -14, py0, py0, "沉槽 240.4 × 120.4 (深 1.50)", text_offset=-4.5)
    draw_dim_v(ax, 0, POM_W, -16, 0, 0, "136.0", text_offset=-5.5)
    ax.text(28, 38, "4×Ø18 贯通\n(SMA避让)", fontsize=7.0, ha="center", color="#B45309", fontweight="bold")
    ax.text(128, 43, "8×Ø6.5 贯通\n(螺母避让)", fontsize=7.0, ha="center", color=RED, fontweight="bold")
    ax.text(158, 121, "2×Ø2.0 盲孔(深6.0)", fontsize=7.0, color=GREEN, fontweight="bold")
    ax.set_xlim(-28, POM_L + 14); ax.set_ylim(-25, POM_W + 24); ax.set_aspect("equal"); ax.axis("off")

    # Side Cross-Section View (lower-left, zoomed in Z for crystal clarity)
    ax_s = fig.add_axes([0.05, 0.16, 0.53, 0.19])
    # Draw POM cross-section (not to vertical scale, clearly labeled)
    ax_s.add_patch(patches.Rectangle((0, 0), 256, 20, fc="#F5F2EB", ec=DARK, lw=1.4))
    ax_s.add_patch(patches.Rectangle((7.8, 15.5), 240.4, 4.6, fc="white", ec=BLUE, lw=1.1))
    # Clear cutouts for SMA (x=28, 228), nuts (x=123.5, 132.5), blind dowel (x=128)
    for cx, w in ((28, 18), (228, 18)):
        ax_s.add_patch(patches.Rectangle((cx - w / 2, -0.2), w, 15.8, fc="#FEF3C7", ec="#B45309", lw=1.0))
    for cx, w in ((123.5, 6.5), (132.5, 6.5)):
        ax_s.add_patch(patches.Rectangle((cx - w / 2, -0.2), w, 15.8, fc="#FEE2E2", ec=RED, lw=0.9))
    ax_s.add_patch(patches.Rectangle((127.0, 5.5), 2.0, 10.1, fc="#DCFCE7", ec=GREEN, lw=1.0))
    ax_s.annotate("", xy=(-7, 0), xytext=(-7, 20), arrowprops=dict(arrowstyle="<->", color=DIM_C, lw=0.9))
    ax_s.text(-11, 10, "总厚 10.0", ha="right", va="center", fontsize=7.4, fontweight="bold", color=DIM_C)
    ax_s.annotate("", xy=(263, 15.5), xytext=(263, 20), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=0.9))
    ax_s.text(266, 17.8, "沉槽深 1.50", ha="left", va="center", fontsize=7.3, fontweight="bold", color=BLUE)
    ax_s.annotate("", xy=(263, 0), xytext=(263, 15.5), arrowprops=dict(arrowstyle="<->", color=DARK, lw=0.9))
    ax_s.text(266, 7.8, "底厚 8.50", ha="left", va="center", fontsize=7.3, fontweight="bold", color=DARK)
    ax_s.text(128, 22.8, "剖视图（纵向厚度放大示意，单位 mm）", ha="center", fontsize=8.0, fontweight="bold", color=NAVY)
    ax_s.set_xlim(-35, 300); ax_s.set_ylim(-3, 27); ax_s.axis("off")

    draw_hole_table(
        ax_bg, 175, 185, 114, "POM 底座关键特征汇总（原点位于外框左下角）",
        ["特征组", "X 坐标 (mm)", "Y 坐标 (mm)", "规格 / 深度", "说明"],
        [
            ["顶面沉槽", "7.8 ~ 248.2", "7.8 ~ 128.2", "240.4×120.4 深1.5", "允许四角 R2 清角"],
            ["SMA孔×4", "28.0, 228.0", "58.0, 78.0", "Ø18.0 全贯通", "底部 SMA 穿线避让"],
            ["螺母孔×8", "123.5, 132.5", "28, 68, 78, 108", "Ø6.5 全贯通", "底部 M3 螺母避让"],
            ["销钉孔×2", "128.0", "14.0, 122.0", "Ø2.0 盲孔深6.0", "从沉槽底向下钻6mm"],
        ],
        font_pt=6.8,
    )
    ax_bg.text(176, 120, "加工提示（发嘉立创 CNC）：\n• 直接上传 04_POM_BaseJig_256x136x10mm.step 即可自动识别；\n"
                         "• 顶面沉槽四个直角内角允许采用标准铣刀自然 R1.5–R2.0 清角；\n"
                         "• 如需放直角半板，可轻倒半板外角 0.5 mm 即可严丝合缝贴合。",
               fontsize=7.3, color=DARK, va="top")
    return fig


def page_pmi_foam(page_tag: str):
    fig, ax_bg = new_a4_sheet(
        "PMI 低介电泡沫导线支架剖面图（可手工美工刀裁切）",
        "07_PMI_FoamSupport_40x4mm_Profile.dxf",
        "低介电闭孔 PMI 泡沫", "条宽 5.0 mm", "2 条（置 x=60, 180）", "±0.10 mm",
        "按 4 mm 厚板裁切，顶面压/铣 4 道 R0.55 槽",
        "★ 导线中心距底板高度严格定为 h = 4.0 mm（槽深 0.55 mm）！",
        page_tag,
    )
    ax = fig.add_axes([0.06, 0.28, 0.50, 0.50])
    ax.add_patch(patches.Rectangle((0, 0), 40.0, 4.0, fc="#FEF3C7", ec="#B45309", lw=1.6))
    notch_ys = [20.0 - 11.1, 20.0 - 8.9, 20.0 + 8.9, 20.0 + 11.1]
    for ny in notch_ys:
        ax.add_patch(patches.Wedge((ny, 4.0), 0.55, 180, 360, fc="white", ec=RED, lw=1.3, zorder=5))
        ax.plot([ny, ny], [3.0, 5.4], color=RED, lw=0.6, ls="-.")
    draw_dim_h(ax, 0, 40.0, -2.5, 0, 0, "40.0 (横跨两对导线)", text_offset=-0.9)
    draw_dim_h(ax, notch_ys[0], notch_ys[1], 6.4, 4.0, 4.0, "2.2", text_offset=0.8)
    draw_dim_h(ax, notch_ys[2], notch_ys[3], 6.4, 4.0, 4.0, "2.2", text_offset=0.8)
    draw_dim_h(ax, 0.5 * (notch_ys[0] + notch_ys[1]), 0.5 * (notch_ys[2] + notch_ys[3]), 9.2, 4.0, 4.0, "20.0 (两线对中心距)", text_offset=0.8)
    draw_dim_v(ax, 0, 4.0, -3.5, 0, 0, "4.0", text_offset=-1.2)
    ax.set_xlim(-7, 44); ax.set_ylim(-5, 12); ax.set_aspect("equal"); ax.axis("off")

    draw_hole_table(
        ax_bg, 175, 185, 114, "4 道半圆导线定位槽坐标（R = 0.55 mm）",
        ["槽号", "Y 中心 (mm)", "全局 y (mm)", "槽半径 / 深", "对应导线"],
        [
            ["W1", "8.9", "-11.1", "R0.55 / 深0.55", "主扰导线 1"],
            ["W2", "11.1", "-8.9", "R0.55 / 深0.55", "主扰导线 2"],
            ["W3", "28.9", "+8.9", "R0.55 / 深0.55", "受扰导线 1"],
            ["W4", "31.1", "+11.1", "R0.55 / 深0.55", "受扰导线 2"],
        ],
        font_pt=7.3,
    )
    ax_bg.text(176, 130, "实操小技巧：\n• 从苏州茂祯买 4 mm 厚低介电 PMI 泡沫板，直接裁出两条 40×5×4 mm 细条；\n"
                         "• 用烧热的 Ø1.1 mm 铁丝或美工刀在顶面对应位置压出 0.55 mm 浅槽，\n"
                         "  导线放进去后中心正好离底板 h = 4.0 mm！",
               fontsize=7.5, color=DARK, va="top")
    return fig


def save_pdf(path: Path, page_builders: list):
    with PdfPages(path) as pdf:
        total = len(page_builders)
        for idx, fn in enumerate(page_builders, 1):
            fig = fn(f"第 {idx}/{total} 页")
            pdf.savefig(fig)
            plt.close(fig)
    print(f"Saved {path.name} ({total} pages, {path.stat().st_size:,} bytes)")


def main():
    cfrp_pages = [
        lambda tag: page_half_plate("right", True, tag),
        lambda tag: page_full_plate(True, tag),
        lambda tag: page_calib_samples(tag),
    ]
    jlc_pages = [
        lambda tag: page_half_plate("left", False, tag),
        lambda tag: page_full_plate(False, tag),
        lambda tag: page_fastener_strap(tag),
        lambda tag: page_pom_basejig(tag),
    ]
    all_pages = cfrp_pages + jlc_pages + [lambda tag: page_pmi_foam(tag)]

    save_pdf(OUT_DIR / "E7_加工工程图_发深圳高为_CFRP.pdf", cfrp_pages)
    save_pdf(OUT_DIR / "E7_加工工程图_发嘉立创_铝板与POM.pdf", jlc_pages)
    save_pdf(OUT_DIR / "E7_加工工程图_全套8件汇总.pdf", all_pages)


if __name__ == "__main__":
    main()
