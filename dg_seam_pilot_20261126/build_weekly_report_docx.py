# -*- coding: utf-8 -*-
"""
Streamlined, picture-first, short-paragraph edition of 组会周报_朱羽_20261128_已更新.docx:
- Concise bullet/paragraph style (easy to scan in group meeting)
- Every figure placed FIRST, with crisp explanation paragraphs directly BELOW it
- Native editable Word OMML equations via pandoc
- Preserves all original document styles and historical weeks untouched
"""
from __future__ import annotations

import copy
import subprocess
import tempfile
from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

SRC_DOCX = Path(
    r"C:\Users\DELL\.gemini\antigravity\brain\a68295b9-e92c-4b4c-a9c4-51d435075c4c"
    r"\.user_uploaded\media_1795788869729_a8b83697.docx"
)
FIG_DIR = Path(
    r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling"
    r"\dg_seam_pilot_20261126\report_figs"
)
OUT_DOCX = Path(
    r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling"
    r"\组会周报_朱羽_20261128_已更新.docx"
)

NAVY = RGBColor(0x1B, 0x36, 0x5D)
SUB_NAVY = RGBColor(0x2B, 0x54, 0x7E)
DARK_TEXT = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)
ACCENT_RED = RGBColor(0xA6, 0x1C, 0x1C)


def generate_omml_equations(latex_list: list[str]) -> list:
    md_lines = ["$$\n" + eq.strip() + "\n$$\n" for eq in latex_list]
    with tempfile.TemporaryDirectory() as tmp:
        md_path = Path(tmp) / "eqs.md"
        docx_path = Path(tmp) / "eqs.docx"
        md_path.write_text("\n".join(md_lines), encoding="utf-8")
        subprocess.run(
            ["pandoc", str(md_path), "-f", "markdown", "-t", "docx", "-o", str(docx_path)],
            check=True,
        )
        eq_doc = docx.Document(str(docx_path))
        m_ns = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
        omml_list = []
        for p in eq_doc.paragraphs:
            om = p._p.find(f"{m_ns}oMathPara")
            if om is not None:
                omml_list.append(copy.deepcopy(om))
        if len(omml_list) != len(latex_list):
            raise RuntimeError(f"Expected {len(latex_list)} OMML equations, got {len(omml_list)}")
        return omml_list


def set_run_font(run, size_pt=10.5, bold=False, italic=False, color=DARK_TEXT, cn_font="宋体", en_font="Times New Roman"):
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size_pt)
    if color is not None:
        run.font.color.rgb = color
    run.font.name = en_font
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), cn_font)
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)


def add_rich_runs(p, segments, size_pt=10.5, default_color=DARK_TEXT, cn_font="宋体"):
    for seg in segments:
        if isinstance(seg, str):
            r = p.add_run(seg)
            set_run_font(r, size_pt=size_pt, bold=False, color=default_color, cn_font=cn_font)
        else:
            txt = seg[0]
            bld = seg[1] if len(seg) > 1 else False
            col = seg[2] if len(seg) > 2 and seg[2] is not None else default_color
            ital = seg[3] if len(seg) > 3 else False
            r = p.add_run(txt)
            set_run_font(r, size_pt=size_pt, bold=bld, italic=ital, color=col, cn_font=cn_font)


def insert_heading3(anchor_p, text: str):
    p = anchor_p.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12.5, bold=True, color=NAVY, cn_font="黑体", en_font="Calibri")
    pPr = p._p.get_or_add_pPr()
    pPr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1B365D"/></w:pBdr>'
        )
    )
    return p


def insert_heading4(anchor_p, text: str):
    p = anchor_p.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=11, bold=True, color=SUB_NAVY, cn_font="黑体", en_font="Calibri")
    return p


def insert_short_para(anchor_p, segments, space_after=4.5, left_cm=0.0):
    p = anchor_p.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.28
    if left_cm:
        p.paragraph_format.left_indent = Cm(left_cm)
    add_rich_runs(p, segments, size_pt=10.5)
    return p


def insert_bullet(anchor_p, segments, left_cm=0.6, space_after=4):
    p = anchor_p.insert_paragraph_before()
    p.paragraph_format.left_indent = Cm(left_cm)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.26
    r0 = p.add_run("• ")
    set_run_font(r0, size_pt=10.5, bold=True, color=NAVY)
    add_rich_runs(p, segments, size_pt=10.5)
    return p


def insert_callout(anchor_p, title: str, segments, border_hex="A61C1C", fill_hex="FDF4F4"):
    p = anchor_p.insert_paragraph_before()
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.right_indent = Cm(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    pPr = p._p.get_or_add_pPr()
    pPr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="18" w:space="6" w:color="{border_hex}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="4" w:color="D0D7DE"/>'
            f'<w:right w:val="single" w:sz="4" w:space="6" w:color="D0D7DE"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="4" w:color="D0D7DE"/>'
            f"</w:pBdr>"
        )
    )
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))
    r_t = p.add_run(title)
    set_run_font(r_t, size_pt=10.5, bold=True, color=ACCENT_RED if border_hex != "1B365D" else NAVY, cn_font="黑体")
    add_rich_runs(p, segments, size_pt=10.0)
    return p


def insert_equation(anchor_p, omml_elem, label: str = ""):
    p = anchor_p.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    p._p.append(copy.deepcopy(omml_elem))
    if label:
        r = p.add_run(f"    {label}")
        set_run_font(r, size_pt=10.0, bold=False, color=MUTED)
    return p


def insert_figure_block(anchor_p, img_path: Path, title_cap: str, notes: list[list], width_cm: float = 15.2):
    """Picture FIRST, short title caption directly under image, then concise bullet notes BELOW."""
    p_img = anchor_p.insert_paragraph_before()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = anchor_p.insert_paragraph_before()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run(title_cap)
    set_run_font(r, size_pt=9.5, bold=True, color=NAVY, cn_font="黑体")

    for ni, segs in enumerate(notes):
        insert_bullet(anchor_p, segs, left_cm=0.55, space_after=6 if ni == len(notes) - 1 else 3)


def set_cell_shading(cell, fill_hex: str):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    )


def set_cell_margins(cell, top=55, bottom=55, left=75, right=75):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="{top}" w:type="dxa"/>'
            f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
            f'<w:left w:w="{left}" w:type="dxa"/>'
            f'<w:right w:w="{right}" w:type="dxa"/>'
            f"</w:tcMar>"
        )
    )


def set_table_borders(table, border_color="B8C4D4"):
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="10" w:space="0" w:color="1B365D"/>'
            f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="1B365D"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
            f'<w:left w:val="none"/>'
            f'<w:right w:val="none"/>'
            f"</w:tblBorders>"
        )
    )


def insert_styled_table(doc, anchor_p, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], font_pt=8.5):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    hdr_row._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for ci, htxt in enumerate(headers):
        cell = hdr_row.cells[ci]
        cell.width = Cm(col_widths_cm[ci])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1B365D")
        set_cell_margins(cell, top=65, bottom=65, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt)
        set_run_font(r, size_pt=font_pt, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), cn_font="黑体")

    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        is_total = (ri == len(rows) - 1 and ("合计" in rdata[0] or "合计" in rdata[1]))
        fill = "E8EEF5" if is_total else ("F7F9FC" if ri % 2 == 1 else "FFFFFF")
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            cell.width = Cm(col_widths_cm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, fill)
            set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci == 0 and len(val) <= 10 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            set_run_font(
                r,
                size_pt=font_pt,
                bold=(is_total or ci == 0),
                color=NAVY if is_total else DARK_TEXT,
                cn_font="黑体" if is_total else "宋体",
            )

    anchor_p._p.addprevious(tbl._tbl)
    sp = anchor_p.insert_paragraph_before()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def main():
    latex_eqs = [
        r"L_{x,ij} = \frac{\mu_0}{2\pi}\ln\left(\frac{D_{\mathrm{ref}}}{d^{\mathrm{GMD}}_{ij}}\right), \qquad \mathbf{C}_x = \mu_0 \varepsilon_0 \mathbf{L}_x^{-1}",
        r"Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{2\sigma_\alpha}\coth\left(\frac{\gamma_\alpha t_g}{2}\right), \qquad \gamma_\alpha = \sqrt{j\omega\mu_0\sigma_\alpha}, \quad \alpha \in \{x, y\}",
        r"\mathbf{Y}_{\mathrm{span}} = \begin{bmatrix} \mathbf{Y}_{11} & \mathbf{Y}_{12} \\ \mathbf{Y}_{12} & \mathbf{Y}_{11} \end{bmatrix}, \quad \mathbf{Y}_{11} = \mathbf{Y}_c \mathbf{T}(\mathbf{I}+\mathbf{E}^2)(\mathbf{I}-\mathbf{E}^2)^{-1}\mathbf{T}^{-1}, \quad \mathbf{Y}_{12} = -2\mathbf{Y}_c \mathbf{T}\mathbf{E}(\mathbf{I}-\mathbf{E}^2)^{-1}\mathbf{T}^{-1}",
        r"\hat{\mathbf{x}} \cdot \hat{\mathbf{y}} = 0 \implies M_{xy} \equiv 0, \qquad \mathbf{Z}_\perp = \mathrm{diag}(\mathbf{Z}_{\perp,\mathrm{int}}) + j\omega \mathbf{L}_y, \qquad \Delta\mathbf{Y}_\perp = \mathbf{A}_y^T \mathbf{Z}_\perp^{-1} \mathbf{A}_y",
        r"Y_{c,f}(\omega) = \frac{1}{R_{c,f} + j\omega L_{c,f}} \;\; (f \in \mathcal{F}); \qquad \|\mathbf{S} - \mathbf{S}^T\|_\infty = 0, \quad \mathrm{Re}(\mathbf{I}^H \mathbf{V}) > 0",
    ]
    omml_eqs = generate_omml_equations(latex_eqs)

    doc = docx.Document(str(SRC_DOCX))
    p_sec2 = doc.paragraphs[4]
    p_sec2_blank = doc.paragraphs[5]
    p_sec3 = doc.paragraphs[6]
    p_sec4 = doc.paragraphs[7]
    p_sec4_blank = doc.paragraphs[8]
    p_next_week_hdr = doc.paragraphs[9]

    assert "二" in p_sec2.text and "三" in p_sec3.text and "四" in p_sec4.text
    assert "11.16-11.21" in p_next_week_hdr.text

    # =========================================================================
    # SECTION II: Ultra-concise 2-point reply
    # =========================================================================
    insert_bullet(
        p_sec3,
        [
            ("FEXT 误差根因与修正：", True, NAVY),
            ("已拆解为 4 层根因（圆导线近似、缺横向回流与 Ly、50 Ω 感容相消敏感、GHz 准 TEM 边界）。改用平带 GMD + 正交横向网络 ΔY⊥(Ly) + 局部加密后，拼缝 DM FEXT 均值压至 ", False),
            ("0.93–0.97 dB", True, ACCENT_RED),
            ("（详见 3.1–3.2 节）。", False),
        ],
    )
    insert_bullet(
        p_sec3,
        [
            ("CFRP 复合材料板采购与询价：", True, NAVY),
            ("全碳 T300 现货板（1.2–1.5 mm）大料约 ¥200–500/㎡；按试件来图 CNC 切孔 6–8 片约 ", False),
            ("¥250–500", True, ACCENT_RED),
            ("，全套试件耗材基础预算约 ", False),
            ("¥690–1,200", True, ACCENT_RED),
            ("。建议将板厚由非标 1.3 mm 改为现货 1.5 mm，降本超 50%（详单见 3.3 节）。", False),
        ],
        space_after=6,
    )
    p_sec2_blank._element.getparent().remove(p_sec2_blank._element)

    # =========================================================================
    # SECTION III: Streamlined, Picture-First Progress Report
    # =========================================================================
    # --- 3.1 ---
    insert_heading3(p_sec4, "3.1 前期问题与根因诊断")

    insert_bullet(
        p_sec4,
        [
            ("问题一（理想无缝拼接失真）：", True, NAVY),
            ("上周铝–CFRP 理想直连虽在 10 MHz 出现局部横向电流 |Jy|，但对端口串扰影响极小，既不符合实际工程连接，也难以形成独立创新点。", False),
        ],
    )
    insert_bullet(
        p_sec4,
        [
            ("问题二（FEXT 误差与 GHz 频偏）：", True, NAVY),
            ("本周通过消融与 200 Ω 盲测，将误差拆分为以下 4 个独立层次：", False),
        ],
    )

    insert_styled_table(
        doc,
        p_sec4,
        headers=["误差层次", "典型量级", "核心根因", "修正措施与结论"],
        rows=[
            ["① 圆导线近似", "1.5–2.0 dB", "经典 DG 把平板地条当圆导线，低估共面耦合", "改用精确平带 GMD 解析 (Lx, Cx)，彻底消除"],
            ["② 缺横向绕流/Ly", "DM 6.6–10.8 dB\nCM 13.6–44.1 dB", "传统模型仅有纵向地条，无法描述跨缝绕流电感", "引入正交横向耦合 ΔY⊥(Ly)，DM 均值压至 0.93–0.97 dB"],
            ["③ 感容相消敏感", "10 MHz 约 1–1.5 dB", "Z0,DM≈158 Ω 在 50 Ω 失配下放大端部弱耦合", "200 Ω 盲测误差对称翻转 (−2.0→+1.8 dB)，属端部边界"],
            ["④ GHz 陷波频偏", ">500 MHz 漂移", "200 mm 在 375 MHz 已达 λ/4，准静态忽略推迟", "界定准 TEM 精确频段为 ≤300–500 MHz（误差 <1 dB）"],
        ],
        col_widths_cm=[2.8, 2.7, 5.4, 5.5],
        font_pt=8.5,
    )

    insert_bullet(
        p_sec4,
        [
            ("问题三（3D VIE 路线止损）：", True, NAVY),
            ("周中曾尝试三维体网格求解有限厚度板，但铝板 10 MHz 趋肤深度仅 27 μm，体网格无法分辨且耗时剧增，违背快速 MTL 初衷；遂果断转向 ", False),
            ("TC-DG-MTL（正交横向耦合离散地多导体传输线）", True, ACCENT_RED),
            ("。", False),
        ],
    )

    # --- 3.2 ---
    insert_heading3(p_sec4, "3.2 核心改进：面向离散紧固件拼缝的 TC-DG-MTL")

    # 3.2.1 Picture FIRST, text BELOW
    insert_heading4(p_sec4, "3.2.1 工程连接调研与研究切入点")
    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig1_geometry.png",
        "图 1  金属–CFRP 离散紧固件拼缝几何模型与 TC-DG-MTL 正交耦合网络架构",
        notes=[
            [
                ("实际连接方式（文献调研）：", True, NAVY),
                ("工程中金属与 CFRP 面板通常采用", False),
                ("离散螺栓/铆钉 + 绝缘结构胶混合搭接", True),
                ("，并为防电偶腐蚀和热膨胀留有 ", False),
                ("1–3 mm 绝缘气隙", True),
                ("（Plaza 2021、Monferran 2020、Laudani 2021、Rotgerink 2021）。", False),
            ],
            [
                ("核心物理问题：", True, NAVY),
                ("导线下方回流被气隙截断，被迫在板面内剧烈横向绕流（强 Jy）并汇入离散紧固件，在接触阻抗 Zc 上产生显著共模压降，使共模串扰抬升 ", False),
                ("+8–15 dB", True, ACCENT_RED),
                ("。", False),
            ],
            [
                ("为什么要提出 TC-DG-MTL：", True, ACCENT_RED),
                ("经典一维 Legacy_DG 在拼缝工况下误差高达 ", False),
                ("12–44 dB", True, ACCENT_RED),
                ("，而全波 FEKO 单频耗时数百秒；本模型在保持秒级计算的同时完整刻画二维横向绕流与紧固件阻抗。", False),
            ],
        ],
    )

    # 3.2.2 Five Core Formulas (Native OMML, concise 2-bullet explanation each)
    insert_heading4(p_sec4, "3.2.2 五大核心公式及引入必要性")

    # Eq 1
    insert_short_para(p_sec4, [("① 精确共面平带 GMD 截面参数：", True, NAVY)], space_after=1)
    insert_equation(p_sec4, omml_eqs[0], "(1)")
    insert_bullet(p_sec4, [("含义：", True, SUB_NAVY), ("将参考板横向离散为扁平导电条（自 GMD = 0.22313·wi），由精确解析积分得 (Lx, Cx)。", False)], space_after=2)
    insert_bullet(p_sec4, [("必要性：", True, ACCENT_RED), ("消除圆导线近似 1.5–2 dB 系统偏置，并支持线下方非均匀加密（0.833 mm）。", False)], space_after=5)

    # Eq 2
    insert_short_para(p_sec4, [("② 双面一维趋肤效应面阻抗（支持各向异性 CFRP）：", True, NAVY)], space_after=1)
    insert_equation(p_sec4, omml_eqs[1], "(2)")
    insert_bullet(p_sec4, [("含义：", True, SUB_NAVY), ("由板厚 tg 与双向电导率 σα 闭式描述从低频直流电阻到高频双面趋肤阻抗的全频过渡。", False)], space_after=2)
    insert_bullet(p_sec4, [("必要性：", True, ACCENT_RED), ("无需三维厚向剖分即可分辨微米级趋肤深度，且直接支持 20:1 单向 CFRP 各向异性（σxx ≠ σyy）。", False)], space_after=5)

    # Eq 3
    insert_short_para(p_sec4, [("③ 无溢出纵向分段导纳矩阵：", True, NAVY)], space_after=1)
    insert_equation(p_sec4, omml_eqs[2], "(3)")
    insert_bullet(p_sec4, [("含义：", True, SUB_NAVY), ("仅使用衰减指数阵 E = exp(−Λ·Δx)（模长 ≤1）构造每段传输线两端导纳阵 Yspan。", False)], space_after=2)
    insert_bullet(p_sec4, [("必要性：", True, ACCENT_RED), ("彻底避免经典 cosh/sinh 链参数在高阻 CFRP 与宽频下的数值上溢，保证矩阵严格对称。", False)], space_after=5)

    # Eq 4
    insert_short_para(p_sec4, [("④ 正交磁解耦与横向耦合导纳（核心创新）：", True, NAVY)], space_after=1)
    insert_equation(p_sec4, omml_eqs[3], "(4)")
    insert_bullet(p_sec4, [("含义：", True, SUB_NAVY), ("由 x̂·ŷ = 0 得纵/横向磁路严格正交解耦（Mxy ≡ 0）；结合横向面阻抗与 Ruehli 矩形部分电感 Ly 构建 ΔY⊥，把孤立地条缝合成二维导电面。", False)], space_after=2)
    insert_bullet(p_sec4, [("必要性：", True, ACCENT_RED), ("不加 ΔY⊥ 误差 13.9–44.1 dB，缺 Ly 仍差 4.25–8.41 dB；完整引入后零调参将误差压至 <1 dB。", False)], space_after=5)

    # Eq 5
    insert_short_para(p_sec4, [("⑤ 紧固件接触阻抗与严格互易 / 无源性：", True, NAVY)], space_after=1)
    insert_equation(p_sec4, omml_eqs[4], "(5)")
    insert_bullet(p_sec4, [("含义：", True, SUB_NAVY), ("气隙处断开地条，仅在紧固件位置跨接 Yc,f = 1/(Rc,f + jωLc,f)；所有导纳块复对称且耗散半正定。", False)], space_after=2)
    insert_bullet(p_sec4, [("必要性：", True, ACCENT_RED), ("量化接触氧化与电感效应，并代数保证严格互易（0.0）与无源（min P_in > 0），可直接接入 SPICE 仿真。", False)], space_after=6)

    # 3.2.3 Simulations (Summary table + 6 Picture-First blocks!)
    insert_heading4(p_sec4, "3.2.3 仿真验证矩阵（E0–E6，共 158 组加密 FEKO 全波解）")

    insert_styled_table(
        doc,
        p_sec4,
        headers=["实验", "仿真内容", "验证意义", "核心量化结果"],
        rows=[
            ["E0", "连续板及 M1→M2 网格收敛、互易/虚切校验", "排除全波网格误差与算法基本性质检验", "M1→M2 ≤0.26 dB；互易 0.0；单频 0.230 s（快 M1 422× / M2 6390×）"],
            ["E1–E2", "边部双螺栓 / 中心单螺栓消融 + 二维回流图", "验证横向电感 Ly 必要性与绕流机理", "CM 均值：Legacy 13.86 dB → noLy 4.25 dB → TC-DG-MTL 0.93/0.79 dB"],
            ["E3", "20:1 强各向异性单向 CFRP（UD-0° vs 90°）", "揭示纤维铺层方向对跨缝串扰的影响", "发现 ~6 MHz 翻转点：<5 MHz 时 90° 高 +13.8 dB；36 MHz 处 0° 反超 +1.0 dB"],
            ["E4", "7 组 60 点零调参盲测外推（Rc/排布/h/RL/σ）", "检验面对工艺与参数剧变时的泛化精度", "60 点盲测 CM 均值 0.43/0.46 dB（最大 1.29 dB，相位 1.2°）"],
            ["E5", "接触阻抗 Zc 参数扫描 + 非均匀加密 NonUnif64", "分离 Rc/Lc 主导频段，压低 DM FEXT", "Rc=500 mΩ 低频 +14.7 dB；Lc=2 nH 高频 +0.9 dB；DM FEXT 压至 0.97 dB"],
            ["E6", "0.1–500 MHz 宽频与偏心/三板交错双缝（60 点）", "验证多拼缝扩展与准 TEM 频段边界", "≤300 MHz 均值 0.66/0.55 dB；交错双缝 Legacy 失真达 +44.06 dB"],
        ],
        col_widths_cm=[1.5, 4.7, 4.1, 6.1],
        font_pt=8.2,
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig2_ablation.png",
        "图 2  E1/E2 拼缝消融实验对照（每曲线 10 个加密 FEKO 全波点）",
        notes=[
            [("做了什么与意义：", True, NAVY), ("对比边部双螺栓（AC_edge2）与中心单螺栓（AC_center1）拼缝上三种模型的串扰精度，直接分离横向通道与横向电感 Ly 的贡献。", False)],
            [("仿真结果：", True, ACCENT_RED), ("Legacy_DG 严重失真 13.86 dB（最大 22.84 dB）；去电感 TC_DG_noLy 中高频仍差 4.25–8.41 dB；完整 TC-DG-MTL 均值仅 0.93/0.79 dB（相位 2.0°），速度比 M1 快 422×。", False)],
        ],
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig3_currents_2d.png",
        "图 3  E2 参考板表面二维回流矢量分布（10 MHz）",
        notes=[
            [("做了什么与意义：", True, NAVY), ("对比连续板、边部双螺栓与中心单螺栓拼缝的板面电流分布，直观揭示串扰剧增的物理根源。", False)],
            [("仿真结果：", True, ACCENT_RED), ("气隙彻底截断导线正下方回流，迫使电流沿横向剧烈绕行（强 Jy 分量）并在紧固件处形成高电流密度颈缩区，显著增大回流环路电感。", False)],
        ],
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig4_holdout.png",
        "图 4  E4 七组未见工况盲测外推（60 个加密 FEKO 点，零参数重调）",
        notes=[
            [("做了什么与意义：", True, NAVY), ("固定模型零调参，直接外推至接触电阻 50/500 mΩ、非对称 3 螺栓、高度翻倍 h=8 mm、负载 200 Ω 及电导率 2k/40k S/m 等 7 种新工况。", False)],
            [("仿真结果：", True, ACCENT_RED), ("60 点全盲测试 CM 平均误差仅 0.43/0.46 dB（最大 1.29 dB，相位 1.2°），同期 Legacy_DG 误差高达 12.74–21.87 dB。", False)],
        ],
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig5_anisotropy_zc.png",
        "图 5  E3 单向 CFRP 各向异性翻转（左）与 E5 接触阻抗 Zc 分频段机制（右）",
        notes=[
            [("各向异性翻转（左）：", True, NAVY), ("20:1 单向板在 ~6 MHz 出现交叉翻转——低频（<5 MHz）UD-90° 因纵向阻高导致串扰高出 +13.8 dB；36 MHz 处 UD-0° 反因横向阻高阻碍绕流而反超 +1.0 dB。", False)],
            [("接触阻抗机制（右）：", True, ACCENT_RED), ("接触电阻 Rc=500 mΩ 在 100 kHz 抬升串扰 +14.7 dB，>30 MHz 归并入 ωLy；接触电感 Lc=2 nH 则在 30–300 MHz 持续抬升 +0.8–1.0 dB。", False)],
        ],
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig6_e6_broadband.png",
        "图 6  E6 宽频（0.1–500 MHz）与多拼缝拓扑扩展（60 个加密 FEKO 点）",
        notes=[
            [("做了什么与意义：", True, NAVY), ("将模型推广至偏心拼缝（x=70 mm）、三板双拼缝（Al–CFRP–Al）及交错双拼缝（ACA_double_stagger），检验多段扩展能力并界定准 TEM 上限。", False)],
            [("仿真结果：", True, ACCENT_RED), ("≤300 MHz 四拓扑均值仅 0.66/0.55 dB；交错双拼缝上 Legacy_DG 误差飙升至 +44.06 dB；500 MHz 处仅出现单点 NEXT 陷波频移 +6.47 dB，精准刻画频段边界。", False)],
        ],
    )

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig7_e6_currents_dm.png",
        "图 7  E6 三板交错双拼缝回流矢量与宽频差模串扰对照",
        notes=[
            [("回流路径（左）：", True, NAVY), ("交错双拼缝迫使回流在三块面板间形成剧烈的“S 形蛇行横向绕流”，解释了传统模型高达 44 dB 失真的成因。", False)],
            [("差模精度（右）：", True, ACCENT_RED), ("四拓扑 ≤300 MHz 差模 FEXT 均值 0.93 dB；配合非均匀条带加密（NonUnif64）可将拼缝 DM FEXT 均值稳定压至 0.97 dB（<1 dB）且仍快于 M1 132×。", False)],
        ],
    )

    insert_callout(
        p_sec4,
        "本周同步成果：",
        [
            ("已完成 12 页 IEEE T-EMC 双栏英文论文初稿（含 37 篇核验文献与 7 幅矢量图，TC_DG_MTL_IEEE_TEMC.pdf）及 E7 实物 VNA 测试方案。", False),
        ],
        border_hex="1B365D",
        fill_hex="F2F6FA",
    )

    # --- 3.3 Procurement: Picture FIRST, short segmented notes BELOW ---
    insert_heading3(p_sec4, "3.3 测试材料国内采购与询价方案")

    insert_figure_block(
        p_sec4,
        FIG_DIR / "report_fig8_e7_coupon.png",
        "图 8  E7 模块化 4 端口 VNA 测试试件加工总图（一套夹具可切换全部拼缝工况）",
        notes=[
            [
                ("【强烈建议】板厚改用国内现货 1.5 mm：", True, ACCENT_RED),
                ("原文 1.3 mm 属非标厚度（面铣/定制贵一倍），统一改用国内标准现货 1.5 mm 可降本 >50%，仿真端仅改参数 t_g = 1.5 mm 即可 1:1 严格对齐。", False),
            ],
            [
                ("CFRP 碳纤维板（¥250–500）：", True, NAVY),
                ("国内主流产业带为山东威海（光威系，原丝稳）、江苏常州（工业现货足）及深圳/东莞（1688·淘宝来图 CNC 切孔，3–5 天发货）。务必选", False),
                ("全碳实心、无绝缘清漆面", True),
                ("，加做 2 片 50×50 mm 样片测实际电导率。", False),
            ],
            [
                ("铝板 & POM 底座（嘉立创 CNC）：", True, NAVY),
                ("上传 STEP 图纸在线报价，1.5 mm 6061 铝板", False),
                ("严禁阳极氧化（必须本色导电面）", True, ACCENT_RED),
                ("；POM 绝缘定位底座约 ¥60–150/件。", False),
            ],
            [
                ("低介电泡沫 & 射频件：", True, NAVY),
                ("用国产航空 PMI 泡沫（湖南兆恒 Zihacell / 中科恒泰 Cascell / 常州天晟，¥50–200）平替昂贵的进口 Rohacell 51HF；SMA、精密电阻（50/100 Ω 及 50/500 mΩ）首选立创商城，导电银浆、镍锌共模磁环与定扭螺丝刀淘宝一站配齐。", False),
            ],
        ],
        width_cm=15.0,
    )

    insert_styled_table(
        doc,
        p_sec4,
        headers=["#", "材料 / 器件", "规格与数量", "国内推荐渠道 / 厂商", "参考预算", "关键避坑备注"],
        rows=[
            ["1", "CFRP 复材板", "T300 全碳 1.5 mm，6–8 片（含 UD 及标定片）", "威海光威系 / 常州复材 / 深圳东莞 CNC", "¥250–500", "全碳实心、无清漆；加做四探针样片"],
            ["2", "6061 铝板", "1.5 mm，整板 1 + 半板 4 + 短接片 4", "嘉立创 CNC / 淘宝激光切割", "¥100–200", "严禁阳极氧化！本色导电面"],
            ["3", "POM 定位底座", "256×136×8.7 mm 沉槽底板，1 件", "嘉立创 CNC（上传 STEP）", "¥60–150", "确保 2 mm 气隙及换板复现精度"],
            ["4", "低介电泡沫", "国产 PMI 泡沫（h=4 mm 支架 1 套）", "湖南兆恒 / 中科恒泰 / 淘宝切块", "¥50–200", "平替 Rohacell 51HF（或 XPS 临时替）"],
            ["5", "绝缘铜导线", "AWG 18（Ø1.10 mm）漆包线，1 卷", "淘宝 / 立创", "¥15–30", "线长 200 mm，配泡沫槽定间距"],
            ["6", "穿板 SMA 母座", "全铜特氟龙 50 Ω，8–12 个", "立创商城 / 淘宝射频专营", "¥60–180", "4 端口全 S 参数测量（含备用）"],
            ["7", "贴片精密电阻", "50 Ω、100 Ω 及 50/500 mΩ 合金电阻", "立创商城（厚声 / 国巨）", "¥20–50", "端口端接 + 控阻接缝实验"],
            ["8", "导电银浆+砂纸", "低温高纯银浆 2–5 ml + 1000 目砂纸", "淘宝电子辅材", "¥25–60", "电导率电极及降低 CFRP 接触波动"],
            ["9", "铁氧体磁环", "镍锌 NiZn 共模磁环（1–500 MHz），10 个", "淘宝 / 立创", "¥30–80", "套同轴线抑制外皮共模地环路"],
            ["10", "螺栓+定扭刀", "M3 不锈钢螺栓/碟形弹垫 + 定扭螺丝刀", "京东 / 淘宝五金", "¥80–180", "统一锁紧力矩，保证接触可重复"],
            ["11", "稳相同轴线", "SMA-SMA 1 m 跳线 4 根（实验室已有 ¥0）", "淘宝射频线缆定制", "¥0–320", "接 VNA 4 端口，测试前 SOLT 校准"],
            ["合计", "全套耗材预算", "不含已有 VNA 及兆龙借用 Balun", "正规渠道均可开科研发票", "基础 ¥690–1,200\n含线 ¥1,010–1,950", "预计下单后 7–10 天全部到齐"],
        ],
        col_widths_cm=[0.8, 2.5, 3.6, 3.5, 2.3, 3.7],
        font_pt=8.0,
    )

    # =========================================================================
    # SECTION IV: Concise 3-item next-week plan
    # =========================================================================
    insert_bullet(p_next_week_hdr, [("确认 1.5 mm 现货板厚并下单采购 E7 试件与耗材，同时补跑 1.5 mm 对照仿真集；", False)], space_after=3)
    insert_bullet(p_next_week_hdr, [("根据组会意见润色 12 页 IEEE T-EMC 英文初稿（TC_DG_MTL_IEEE_TEMC.pdf）；", False)], space_after=3)
    insert_bullet(p_next_week_hdr, [("到料后开展 CFRP 四探针电导率标定与 4 端口 VNA 跨缝实测，补齐论文实测闭环。", False)], space_after=8)
    p_sec4_blank._element.getparent().remove(p_sec4_blank._element)

    doc.save(str(OUT_DOCX))
    print(f"SAVED STREAMLINED DOCX: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
