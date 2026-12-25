"""Figures 8 and 9. The displayed measurements are subsets of the 401-point sweeps.
Preserves raw JPEG streams in Fig. 8 without resampling or added uncalibrated scale bars (skipping [28], [29]),
while unifying top subpanel titles, zoom-in box on (a)->(b), italic math variables, and cross-figure model colors.
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

P = Path(__file__).resolve().parent
OUT_FIG = P / "figures"
sys.path.insert(0, str(P.parents[1] / "E7_h4_g0p5_revision"))
from statistics_e7 import f, X, Y, A, d, p, model, ref, position, th

plt.rcParams.update({
    "pdf.fonttype": 42,
    "font.family": "Times New Roman",
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.linewidth": .55,
    "axes.titlesize": 8.2,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
    "legend.fontsize": 7.6,
    "xtick.major.size": 2.8,
    "ytick.major.size": 2.8,
    "xtick.major.pad": 2,
    "ytick.major.pad": 2,
})
# Assembly colors (slate, rust, deep purple) decoupled from model-variant teal (#1b9e77) and blue (#377eb8)
colors = ["#4e5d74", "#b3411e", "#5e3c99"]
names = ["C1 (Al)", "C2 (edge)", "C3 (center)"]
outlines = ["#25364c", "#8f2d10", "#3f246e"]
markers = ["^", "o", "s"]
linestyles = [(0, (1.7, 1.1)), "-", (0, (4, 1.6))]
# Case labels in this paper follow [reference, edge, center].
# Source IDs and photo basenames remain unchanged (see Figure_sources/README.md).
tc = model("TC")[1]
pred = [Y, *tc]
obs = [A, *X]
assert len(f) == 401 and np.allclose(th["Rc"][1], [.434, .827], atol=.0005)


def axes_style(ax):
    ax.set_xscale("log")
    ticks = [.3, 1, 3, 10, 30, 100, 300]
    ax.set_xticks(ticks, ["0.3", "1", "3", "10", "30", "100", "300"])
    ax.set_xlim(.277, 329)
    ax.minorticks_off()
    ax.grid(True, ls=":", lw=.42, alpha=.57)
    ax.set_axisbelow(True)
    ax.set_xlabel("Frequency (MHz)", labelpad=1.4)


def marker_rows(i, stagger=False):
    if stagger:
        return np.r_[np.arange(16 * i, 390, 50, dtype=int), 400].tolist()
    return list(range(0, 401, 25))


def compare(ax, i, j, fn, stagger=False):
    ax.plot(f, fn(pred[i][j]), lw=1.14, ls=linestyles[i], color=colors[i], zorder=3)
    ax.plot(f, fn(obs[i][j]), ls="none", marker=markers[i], mfc="none",
            ms=3.6, mew=.66, color=outlines[i], markevery=marker_rows(i, stagger), zorder=7 - i)


def key(n):
    return [Line2D([], [], ls=linestyles[i], marker=markers[i], ms=3.6, lw=1.14, mfc="none", mew=.66,
                   mec=outlines[i], color=colors[i], label=names[i]) for i in range(n)]


def setup():
    """Typeset Fig. 8 by placing the original JPEG streams behind vector labels."""
    import io
    import fitz
    from matplotlib.patches import Rectangle, FancyArrow

    W, H = 502.06528, 200.5
    DY = 10.6  # top band reserved for above-panel titles matching Figs. 1, 3-7, 9
    fig = plt.figure(figsize=(W / 72, H / 72), facecolor="none")
    board = fig.add_axes([0, 0, 1, 1], frameon=False)
    board.set(xlim=(0, W), ylim=(H, 0))
    board.set_axis_off()
    views = []

    def photograph(filename, frame, source, ec="#404449", lw=.45, ls="-"):
        x, y, w, h = frame
        left, top, sw = source
        sh = sw * h / w
        views.append((filename, (x, y, x + w, y + h), (left, top, left + sw, top + sh)))
        board.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=ec, lw=lw, ls=ls, zorder=6))
        return lambda px, py: (x + (px - left) * w / sw, y + (py - top) * h / sw)

    def caption(x, y, text):
        board.text(x, y, text, ha="center", va="center", fontsize=8.3, fontweight="normal")

    def tag(x, y, text, color="#15223a", size=7.0):
        board.text(x, y, text, ha="center", va="center", fontsize=size,
                   color=color, linespacing=.98,
                   bbox=dict(boxstyle="square,pad=.115", fc="white", ec="#707781", lw=.27))

    def point(x, y, dx, dy=0):
        board.add_patch(FancyArrow(x - dx, y - dy, dx, dy, width=1.28, head_width=4.6,
                                   head_length=5.3, facecolor="#ffdc42", edgecolor="black",
                                   linewidth=.60, length_includes_head=True, joinstyle="miter", zorder=7))

    ink, teal, rust, blue = "#12233b", "#005848", "#872615", "#183e81"

    # (a) VNA bench with C2 + matching zoom-in callout rectangle pointing to (b)
    bench = photograph("exp_bench_c3.jpg", (1, DY, 103.5, 182.0), (149, 52, 782))
    zx0, zy0 = bench(172, 1035)
    zx1, zy1 = bench(910, 1412)
    board.add_patch(Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0,
                              facecolor="none", edgecolor=rust, lw=1.0, ls="--", zorder=8))

    # (b) Perspective-rectified C2 detail with matching dashed rust border
    y_b_top = DY
    y_b_h = 85.1
    photograph("exp_bench_c3.jpg", (111, y_b_top, 181, y_b_h), (158, 1043, 765),
               ec=rust, lw=0.95, ls="--")

    src_corners = ((254.4, 1055.5), (827.2, 1051.3), (889.5, 1394.5), (191.5, 1392.0))
    dst_corners = ((119.5, y_b_top + 1.55), (283.5, y_b_top + 1.55),
                   (283.5, y_b_top + 83.55), (119.5, y_b_top + 83.55))
    rows = []
    for (u, v), (x, y) in zip(src_corners, dst_corners):
        rows.extend([[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]])
    projection = np.r_[np.linalg.solve(rows, np.ravel(dst_corners)), 1.].reshape(3, 3)

    def edge(u, v):
        x, y, w = projection @ [u, v, 1]
        return x / w, y / w

    assert np.allclose([edge(*q) for q in src_corners], dst_corners)

    def place_edge_coupon(document, form, height):
        flip = lambda h: np.array([[1, 0, 0], [0, -1, h], [0, 0, 1]], float)
        inv = np.linalg.inv(flip(H) @ projection @ flip(height))
        left, bottom, right, top = 111, H - (y_b_top + y_b_h), 292, H - y_b_top
        document.xref_set_key(form, "BBox", f"[{left} {bottom:.7f} {right} {top:.7f}]")
        document.xref_set_key(form, "Matrix", "[1 0 0 1 0 0]")
        commands = []

        def spans(a, b, n):
            t = np.linspace(a, b, n + 1)
            return list(zip(t[:-1], t[1:]))

        for y0, y1 in spans(bottom, top, 12):
            for x0, x1 in spans(left, right, 10):
                mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
                vec = inv @ [*mid, 1]
                q = vec[:2] / vec[2]
                jac = (inv[:2, :2] - np.outer(q, inv[2, :2])) / vec[2]
                rot = np.linalg.inv(jac)
                shift = mid - rot @ q
                cm = " ".join(f"{k:.9f}" for k in [*rot[:, 0], *rot[:, 1], *shift])
                commands.append(f"q {x0:.6f} {y0:.6f} {x1 - x0 + 1.0:.6f} {y1 - y0 + 1.0:.6f} re W n {cm} cm /fullpage Do Q")
        document.update_stream(form, "\n".join(commands).encode("ascii"))

    # (c) C3 center straps
    y_c_top = 107.5
    center = photograph("exp_coupon_c4.jpg", (111, y_c_top, 181, 85.1), (60, 100, 1560))

    # (d) Ferrite cores
    photograph("exp_ferrites.jpg", (299, DY, 202, 55.5), (20, 135, 1960))

    # Above-panel subcaptions (consistent with Figs. 1, 3, 4, 5, 6, 7, 9)
    caption(52.75, 5.2, "(a) VNA bench with C2")
    caption(201.5, 5.2, "(b) C2 detail (dashed box in (a))")
    caption(201.5, 102.0, "(c) C3 with center straps")
    caption(400.0, 5.2, "(d) Snap-on NiZn ferrite cores (2436-1330)")
    caption(410.0, 74.0, "(e) Through transmission")

    tag(52.75, DY + 41.0, "Ceyear 3656D VNA", ink)
    tag(52.75, DY + 92.9, "EPS foam\n+ ferrites", blue, 6.9)
    tag(52.75, DY + 174.5, "Al–CFRP (C2, zoom in (b))", rust, 6.8)
    tag(320.5, DY + 6.0, "SMA plugs", ink, 7.0)
    tag(415.5, DY + 6.0, "13-mm bore (4 cores/cable)", blue, 7.0)

    for px, py in [(510, 1097), (506, 1325)]:
        point(*edge(px, py), 19)
    point(*center(774, 395), 17, 9)
    point(*center(770, 469), 19)
    for y_lbl in (y_b_top + 9.9, y_c_top + 9.9):
        tag(147.5, y_lbl, "5052 Al", ink)
        tag(253.7, y_lbl, "3K T300 CFRP", ink)
    tag(201.5, y_b_top + 77.5, "C2 straps ($y = \\pm 40$ mm) + Ag paste", teal, 6.9)
    tag(201.5, y_c_top + 76.2, "C3 straps ($y = 0, +10$ mm) + Ag paste", teal, 6.9)
    for px, py, port in [(195, 300, "P1"), (1482, 300, "P2"), (195, 635, "P3"), (1482, 635, "P4")]:
        tag(*center(px, py), port, "#7a3703")

    ax = fig.add_axes([326 / W, (H - 178.0) / H, 166.5 / W, 95.5 / H])
    for i in range(3):
        compare(ax, i, 0, d, stagger=True)
    check, = ax.plot(f, d(ref["cal"][1, :, 1, 0]), color="#1b9e77", lw=.95, ls="-.", label="Thru check (C2/C3)")
    ax.set_ylabel(r"$|S_{21}|$ (dB)", labelpad=1)
    ax.set_ylim(-6.05, .37)
    axes_style(ax)
    ax.legend(handles=key(3) + [check], loc="lower left", frameon=False, fontsize=7.4,
              title="Lines: Full TC-DG-MTL\nSymbols: Measured", title_fontsize=7.3,
              handlelength=2.1, handletextpad=.50, borderpad=.2, labelspacing=.30)

    vector = io.BytesIO()
    fig.savefig(vector, format='pdf', transparent=True, metadata={'CreationDate': None})
    plt.close(fig)

    with fitz.open(stream=vector.getvalue(), filetype="pdf") as layout, fitz.open() as originals:
        dest = layout[0]
        pages = {}
        for file, frame, window in views:
            if file not in pages:
                raw = (OUT_FIG / "photos" / file).read_bytes()
                from PIL import Image as JPEG
                with JPEG.open(io.BytesIO(raw)) as img:
                    width, height = img.size
                page = originals.new_page(width=width, height=height)
                obj = page.insert_image(page.rect, stream=raw)
                assert originals.xref_stream_raw(obj) == raw
                pages[file] = page.number
        for panel, (file, frame, window) in enumerate(views):
            page_no = pages[file]
            full = dest.show_pdf_page(fitz.Rect(frame), originals, page_no, clip=fitz.Rect(window), overlay=False)
            if panel == 1:
                form = next(k for k, name, owner, rect in dest.get_xobjects() if owner == 0 and name == "fzFrm1")
                assert any(k == full and parent == form and name == "fullpage"
                           for k, name, parent, rect in dest.get_xobjects())
                place_edge_coupon(layout, form, originals[page_no].rect.height)
        out = OUT_FIG / "fig10p_exp_setup_thru.pdf"
        layout.save(out, garbage=4, deflate=True, no_new_id=True)
    with fitz.open(out) as result:
        streams = {result.xref_stream_raw(im[0]) for im in result[0].get_images()}
        assert streams == {(OUT_FIG / "photos" / file).read_bytes() for file in pages}


def validation():
    fig, axs = plt.subplots(2, 3, figsize=(7.16, 3.92))
    fig.subplots_adjust(left=.073, right=.982, top=.842, bottom=.098, wspace=.365, hspace=.54)
    for r, name in enumerate(["NEXT", "FEXT"]):
        j = r + 1
        a, b, c = axs[r]
        a.set_title(f"({'ad'[r]}) {name} magnitude", pad=3, fontweight="normal")
        b.set_title(f"({'be'[r]}) {name} phase", pad=3, fontweight="normal")
        c.set_title(f"({'cf'[r]}) {name} difference", pad=3, fontweight="normal")
        for i in range(3):
            compare(a, i, j, d)
            if i:
                compare(b, i, j, p if r == 0 else lambda z: p(z) % 360)
        a.set_ylabel(rf"$|S_{{{j + 2}1}}|$ (dB)", labelpad=1)
        a.set_ylim(-93, -20)
        a.set_yticks([-90, -75, -60, -45, -30])
        b.set_ylabel(rf"$\angle S_{{{j + 2}1}}$ (deg)", labelpad=1)
        b.set_ylim(*([78, 245] if r else [-66, 69]))
        b.set_yticks([90, 120, 150, 180, 210, 240] if r else [-60, -30, 0, 30, 60])
        c.axhline(0, ls=":", lw=.7, color="#666666")
        for m, l, col, style in [
            ("diag", "Self-inductance only", "#377eb8", "-."),
            ("TC", "Full TC-DG-MTL", "#1b9e77", "-"),
        ]:
            c.plot(f, d(position(model(m)[1])[j]), color=col, ls=style, lw=1.35, label=l)
        c.plot(f, d(position(X)[j]), ls="none", marker="o", ms=3.5, mfc="none", mew=.75,
               color="#181a1b", markevery=marker_rows(0), label="Measured", zorder=6)
        c.set_ylim(-6.7, 8.25)
        c.set_yticks([-6, -4, -2, 0, 2, 4, 6, 8])
        c.set_ylabel(r"$\Delta$" + name + " (dB)", labelpad=1)
        for ax in (a, b, c):
            axes_style(ax)
    fig.legend(handles=key(3), bbox_to_anchor=(.328, .998), loc="upper center", frameon=False, ncol=3,
               columnspacing=.95, handletextpad=.45, handlelength=2.15, borderpad=0,
               title="Magnitude and phase: lines, Full TC-DG-MTL; symbols, Measured",
               title_fontsize=7.7)
    hh, ll = axs[0, 2].get_legend_handles_labels()
    fig.legend(hh, ll, bbox_to_anchor=(.818, .998), loc="upper center", frameon=False, ncol=3,
               columnspacing=.68, handletextpad=.32, handlelength=1.80, borderpad=0,
               title="Magnitude difference: C2 (edge) minus C3 (center)", title_fontsize=7.7)
    fig.savefig(OUT_FIG / "fig10p_exp_validation.pdf", bbox_inches="tight", pad_inches=.024)
    plt.close(fig)
    print("EXPORTED FIGS 8 AND 9 CLEANLY!")


if __name__ == "__main__":
    setup()
    validation()
