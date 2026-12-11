# -*- coding: utf-8 -*-
"""
Unified CAD Generator for E7 Physical VNA Test Coupon (1.5 mm Standard Stock Edition).
Single source of truth for:
  1. Spec-compliant ASCII DXF R12 (mm units) for 2D CNC / laser cutting (CFRP, Al, PMI foam)
  2. Watertight, 2-manifold-verified ISO 10303-21 AP214 3D STEP (.step) B-Rep solids
     (split-cylinder half-arc topology: zero seam-edge quirks, universal for 嘉立创 CNC /
     OpenCASCADE / SolidWorks / AutoCAD / Parasolid)
  3. High-DPI visual engineering blueprint (PNG) & ready-to-paste vendor ordering notes (MD)

All coordinates strictly aligned to global assembly frame:
  Full plate: x in [0, 240] mm, y in [-60, +60] mm, thickness t = 1.50 mm
  Left half-plate (Al):    x in [0, 119] mm
  Right half-plate (CFRP): x in [121, 240] mm
  Air seam gap:            x in [119, 121] mm (2.0 mm exact)
"""
from __future__ import annotations

import datetime
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = Path(
    r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling"
    r"\E7_CAD_1p5mm_加工图纸"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# =============================================================================
# SINGLE SOURCE OF TRUTH: E7 1.5 mm Standard-Thickness Dimensions (all in mm)
# =============================================================================
T_PLATE = 1.50          # Domestic standard stock thickness (Al & CFRP)
W_PLATE = 120.0         # y in [-60, +60]
L_FULL = 240.0          # x in [0, 240]
L_HALF = 119.0          # Left [0, 119], Right [121, 240], Gap [119, 121] = 2.0 mm

# Pre-drilled M3 fastener holes (Ø 3.2 mm through-holes), 3.5 mm from seam edge
# Supports: Open seam, edge2 (±40), center1 (0), asym3 (-40, +10, +40) — min pitch 10 mm!
D_M3_HOLE = 3.20
FASTENER_Y = [-40.0, 0.0, 10.0, 40.0]
X_FAST_L = 115.5        # 3.5 mm from x=119 inner edge
X_FAST_R = 124.5        # 3.5 mm from x=121 inner edge -> 3.5 mm in right-plate local x

# Fastener bridge strap: 14.0 x 5.0 x 1.5 mm, 2 x Ø3.2 mm holes at pitch 9.0 mm
STRAP_L = 14.0
STRAP_W = 5.0
STRAP_HOLE_X = [-4.5, +4.5]

# Bottom-fed 2-hole flange SMA (HL-SMA-KFD-4-3, C42391741) at x = 20 and x = 220, y = ±10 mm
SMA_Y = [-10.0, +10.0]
X_SMA_L = 20.0
X_SMA_R = 220.0
D_SMA_CENTER = 4.20     # Center Teflon/pin pass-through clearance
D_SMA_MOUNT = 2.60      # Two M2.5 flange mounting through-holes
SMA_MOUNT_DX = 6.10     # Half of 12.2 mm standard flange pitch

# POM Baseplate (standard 10 mm POM stock)
POM_L = 256.0           # x in [0, 256], global x shifted by +8.0
POM_W = 136.0           # y in [0, 136], global y shifted by +68.0
POM_T = 10.0            # Total height; pocket depth = 1.50 mm -> floor at z = 8.50 mm
POCKET_L = 240.4        # 0.2 mm slip clearance per side
POCKET_W = 120.4
POCKET_DEPTH = 1.50
D_SMA_BOTTOM_CLEAR = 18.0   # Bottom clearance through-holes in POM for SMA body
D_NUT_BOTTOM_CLEAR = 6.5    # Bottom nut/washer clearance through-holes under M3 fasteners
D_DOWEL_PIN = 2.00          # Removable Ø2 mm alignment pin holes at (x=120, y=±54), blind depth 6 mm
DOWEL_Y = [-54.0, +54.0]


def get_half_plate_holes(side: str):
    """Origin at bottom-left corner of plate: x in [0, 119], y in [0, 120]."""
    holes = []
    if side == "left":
        x_fast, x_sma = X_FAST_L, X_SMA_L
    else:
        x_fast, x_sma = X_FAST_R - 121.0, X_SMA_R - 121.0
    for y in FASTENER_Y:
        holes.append((x_fast, y + 60.0, D_M3_HOLE, "M3"))
    for y in SMA_Y:
        holes.append((x_sma, y + 60.0, D_SMA_CENTER, "SMA_CTR"))
        holes.append((x_sma - SMA_MOUNT_DX, y + 60.0, D_SMA_MOUNT, "SMA_MNT"))
        holes.append((x_sma + SMA_MOUNT_DX, y + 60.0, D_SMA_MOUNT, "SMA_MNT"))
    return holes


def get_full_plate_holes():
    """Origin at bottom-left corner of plate: x in [0, 240], y in [0, 120]."""
    holes = []
    for x_sma in (X_SMA_L, X_SMA_R):
        for y in SMA_Y:
            holes.append((x_sma, y + 60.0, D_SMA_CENTER, "SMA_CTR"))
            holes.append((x_sma - SMA_MOUNT_DX, y + 60.0, D_SMA_MOUNT, "SMA_MNT"))
            holes.append((x_sma + SMA_MOUNT_DX, y + 60.0, D_SMA_MOUNT, "SMA_MNT"))
    return holes


# =============================================================================
# 1. PURE-PYTHON SPEC-COMPLIANT ASCII DXF R12 (AC1009) WRITER (MM UNITS)
# =============================================================================
class DXFWriter:
    def __init__(self):
        self.entities = []

    def add_line(self, x1, y1, x2, y2, layer="OUTLINE"):
        self.entities.append(("LINE", layer, (float(x1), float(y1), float(x2), float(y2))))

    def add_rect(self, x0, y0, w, h, layer="OUTLINE"):
        self.add_line(x0, y0, x0 + w, y0, layer)
        self.add_line(x0 + w, y0, x0 + w, y0 + h, layer)
        self.add_line(x0 + w, y0 + h, x0, y0 + h, layer)
        self.add_line(x0, y0 + h, x0, y0, layer)

    def add_circle(self, cx, cy, r, layer="HOLES"):
        self.entities.append(("CIRCLE", layer, (float(cx), float(cy), float(r))))

    def add_arc(self, cx, cy, r, a1_deg, a2_deg, layer="OUTLINE"):
        self.entities.append(("ARC", layer, (float(cx), float(cy), float(r), float(a1_deg), float(a2_deg))))

    def save(self, path: Path):
        out = [
            "0", "SECTION", "2", "HEADER",
            "9", "$ACADVER", "1", "AC1009",
            "9", "$INSUNITS", "70", "4",
            "9", "$MEASUREMENT", "70", "1",
            "0", "ENDSEC",
            "0", "SECTION", "2", "TABLES",
            "0", "TABLE", "2", "LAYER", "70", "2",
            "0", "LAYER", "2", "OUTLINE", "70", "0", "62", "7", "6", "CONTINUOUS",
            "0", "LAYER", "2", "HOLES",   "70", "0", "62", "1", "6", "CONTINUOUS",
            "0", "ENDTAB",
            "0", "ENDSEC",
            "0", "SECTION", "2", "ENTITIES",
        ]
        for kind, layer, data in self.entities:
            if kind == "LINE":
                x1, y1, x2, y2 = data
                out += [
                    "0", "LINE", "8", layer,
                    "10", f"{x1:.6f}", "20", f"{y1:.6f}", "30", "0.0",
                    "11", f"{x2:.6f}", "21", f"{y2:.6f}", "31", "0.0",
                ]
            elif kind == "CIRCLE":
                cx, cy, r = data
                out += [
                    "0", "CIRCLE", "8", layer,
                    "10", f"{cx:.6f}", "20", f"{cy:.6f}", "30", "0.0",
                    "40", f"{r:.6f}",
                ]
            elif kind == "ARC":
                cx, cy, r, a1, a2 = data
                out += [
                    "0", "ARC", "8", layer,
                    "10", f"{cx:.6f}", "20", f"{cy:.6f}", "30", "0.0",
                    "40", f"{r:.6f}", "50", f"{a1:.6f}", "51", f"{a2:.6f}",
                ]
        out += ["0", "ENDSEC", "0", "EOF"]
        path.write_text("\n".join(out) + "\n", encoding="ascii")


def generate_all_dxf():
    dxf = DXFWriter()
    dxf.add_rect(0, 0, L_HALF, W_PLATE, "OUTLINE")
    for x, y, d, _ in get_half_plate_holes("right"):
        dxf.add_circle(x, y, d / 2.0, "HOLES")
    dxf.save(OUT_DIR / "01_CFRP_HalfPlate_119x120x1p5mm.dxf")

    dxf = DXFWriter()
    dxf.add_rect(0, 0, L_FULL, W_PLATE, "OUTLINE")
    for x, y, d, _ in get_full_plate_holes():
        dxf.add_circle(x, y, d / 2.0, "HOLES")
    dxf.save(OUT_DIR / "02_CFRP_FullPlate_240x120x1p5mm.dxf")

    dxf = DXFWriter()
    dxf.add_rect(0, 0, 50.0, 50.0, "OUTLINE")
    dxf.add_rect(60.0, 0, 50.0, 50.0, "OUTLINE")
    dxf.save(OUT_DIR / "03_CFRP_CalibSamples_1p5mm.dxf")

    dxf = DXFWriter()
    dxf.add_rect(0, 0, L_HALF, W_PLATE, "OUTLINE")
    for x, y, d, _ in get_half_plate_holes("left"):
        dxf.add_circle(x, y, d / 2.0, "HOLES")
    dxf.save(OUT_DIR / "04_Al_HalfPlate_119x120x1p5mm.dxf")

    dxf = DXFWriter()
    dxf.add_rect(0, 0, L_FULL, W_PLATE, "OUTLINE")
    for x, y, d, _ in get_full_plate_holes():
        dxf.add_circle(x, y, d / 2.0, "HOLES")
    dxf.save(OUT_DIR / "05_Al_FullPlate_240x120x1p5mm.dxf")

    dxf = DXFWriter()
    dxf.add_rect(0, 0, STRAP_L, STRAP_W, "OUTLINE")
    for hx in STRAP_HOLE_X:
        dxf.add_circle(STRAP_L / 2.0 + hx, STRAP_W / 2.0, D_M3_HOLE / 2.0, "HOLES")
    dxf.save(OUT_DIR / "06_Al_FastenerStrap_14x5x1p5mm.dxf")

    dxf = DXFWriter()
    y_lo, y_hi, h_top = 0.0, 40.0, 4.0
    dxf.add_line(y_lo, 0.0, y_hi, 0.0, "OUTLINE")
    dxf.add_line(y_lo, 0.0, y_lo, h_top, "OUTLINE")
    dxf.add_line(y_hi, 0.0, y_hi, h_top, "OUTLINE")
    notch_ys = [20.0 - 11.1, 20.0 - 8.9, 20.0 + 8.9, 20.0 + 11.1]
    r_w = 0.55
    cur_y = y_lo
    for ny in notch_ys:
        dxf.add_line(cur_y, h_top, ny - r_w, h_top, "OUTLINE")
        dxf.add_arc(ny, h_top, r_w, 180.0, 360.0, "OUTLINE")
        cur_y = ny + r_w
    dxf.add_line(cur_y, h_top, y_hi, h_top, "OUTLINE")
    dxf.save(OUT_DIR / "07_PMI_FoamSupport_40x4mm_Profile.dxf")


# =============================================================================
# 2. WATERTIGHT 2-MANIFOLD ISO 10303-21 AP214 B-REP STEP WRITER (MM UNITS)
#    Every circle is split into two exact 180-deg arcs with 2 vertical seam lines
#    -> strictly 2-manifold, zero closed-seam edge ambiguity in OpenCASCADE / 嘉立创!
# =============================================================================
class StepBuilder:
    def __init__(self, part_name: str):
        self.part_name = part_name
        self.lines: list[str] = []
        self._id = 0
        self.edge_usage = defaultdict(list)  # edge_id -> list of bool orientations (for strict 2-manifold check)
        self.faces: list[int] = []
        self._v_cache: dict[tuple, int] = {}

    def add(self, text: str) -> int:
        self._id += 1
        self.lines.append(f"#{self._id}={text};")
        return self._id

    def pt(self, x: float, y: float, z: float) -> int:
        return self.add(f"CARTESIAN_POINT('',({x:.6f},{y:.6f},{z:.6f}))")

    def dir(self, dx: float, dy: float, dz: float) -> int:
        n = math.sqrt(dx * dx + dy * dy + dz * dz)
        return self.add(f"DIRECTION('',({dx/n:.8f},{dy/n:.8f},{dz/n:.8f}))")

    def ax2(self, origin, z_axis, x_axis) -> int:
        return self.add(f"AXIS2_PLACEMENT_3D('',#{self.pt(*origin)},#{self.dir(*z_axis)},#{self.dir(*x_axis)})")

    def vertex(self, x: float, y: float, z: float) -> int:
        key = (round(x, 6), round(y, 6), round(z, 6))
        if key not in self._v_cache:
            p_id = self.pt(*key)
            self._v_cache[key] = self.add(f"VERTEX_POINT('',#{p_id})")
        return self._v_cache[key]

    def line_edge(self, p1, p2) -> int:
        v1 = self.vertex(*p1)
        v2 = self.vertex(*p2)
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        vec_id = self.add(f"VECTOR('',#{self.dir(dx, dy, dz)},1.0)")
        ln_id = self.add(f"LINE('',#{self.pt(*p1)},#{vec_id})")
        return self.add(f"EDGE_CURVE('',#{v1},#{v2},#{ln_id},.T.)")

    def circle_arc_edges(self, cx: float, cy: float, z: float, r: float):
        """Return (e_upper_CCW, e_lower_CCW, v_pos_x, v_neg_x) for a circle in z-plane (axis +Z).
        e_upper goes from (cx+r, cy, z) to (cx-r, cy, z) along +y (0 -> pi, CCW).
        e_lower goes from (cx-r, cy, z) to (cx+r, cy, z) along -y (pi -> 2pi, CCW).
        """
        v_pos = self.vertex(cx + r, cy, z)
        v_neg = self.vertex(cx - r, cy, z)
        circ_id = self.add(f"CIRCLE('',#{self.ax2((cx, cy, z), (0, 0, 1), (1, 0, 0))},{r:.6f})")
        e_up = self.add(f"EDGE_CURVE('',#{v_pos},#{v_neg},#{circ_id},.T.)")
        e_lo = self.add(f"EDGE_CURVE('',#{v_neg},#{v_pos},#{circ_id},.T.)")
        return e_up, e_lo, v_pos, v_neg

    def make_bound(self, oriented_edges: list[tuple[int, bool]], is_outer: bool) -> int:
        oe_ids = []
        for eid, sense in oriented_edges:
            self.edge_usage[eid].append(sense)
            oe_ids.append(self.add(f"ORIENTED_EDGE('',*,*,#{eid},{'.T.' if sense else '.F.'})"))
        loop = self.add(f"EDGE_LOOP('',({','.join(f'#{i}' for i in oe_ids)}))")
        btype = "FACE_OUTER_BOUND" if is_outer else "FACE_BOUND"
        return self.add(f"{btype}('',#{loop},.T.)")

    def add_planar_face(self, origin, normal, ref_x, outer_edges: list[tuple[int, bool]], inner_loops: list[list[tuple[int, bool]]] | None = None):
        bounds = [self.make_bound(outer_edges, is_outer=True)]
        if inner_loops:
            for lp in inner_loops:
                bounds.append(self.make_bound(lp, is_outer=False))
        surf = self.add(f"PLANE('',#{self.ax2(origin, normal, ref_x)})")
        fid = self.add(f"ADVANCED_FACE('',({','.join(f'#{b}' for b in bounds)}),#{surf},.T.)")
        self.faces.append(fid)
        return fid

    def add_cylindrical_hole(self, cx: float, cy: float, r: float, z_bot: float, z_top: float):
        """Add two half-cylinder faces (normals pointing INWARD toward axis = outward from solid!).
        Returns (top_inner_loop_CW, bot_inner_loop_CCW, bot_cap_outer_loop_CCW):
          - top_inner_loop_CW: loop to subtract from a +Z planar face at z_top (CW seen from +Z)
          - bot_inner_loop_CCW: loop to subtract from a -Z planar face at z_bot (CCW seen from +Z = CW seen from -Z)
          - bot_cap_outer_loop_CCW: outer boundary for a +Z blind-hole bottom cap at z_bot (CCW seen from +Z)
        """
        t_up, t_lo, _, _ = self.circle_arc_edges(cx, cy, z_top, r)
        b_up, b_lo, _, _ = self.circle_arc_edges(cx, cy, z_bot, r)
        e_vpos = self.line_edge((cx + r, cy, z_bot), (cx + r, cy, z_top))
        e_vneg = self.line_edge((cx - r, cy, z_bot), (cx - r, cy, z_top))

        # CYLINDRICAL_SURFACE axis +Z has natural outward normal pointing away from axis;
        # setting same_sense = .F. flips the face normal INWARD (outward from solid!).
        # For a face with same_sense = .F., STEP right-hand rule around the INWARD face normal:
        # Upper half (y > cy, inward normal = -Y): boundary must go CCW when looking from INSIDE the hole (+Y->-Y):
        #   bottom arc (pos->neg, b_up .T.), up at neg (e_vneg .T.), top arc (neg->pos, t_up .F.), down at pos (e_vpos .F.)
        # Wait: check cross product! At (cx, cy+r, z_mid), tangent along b_up is (-1, 0, 0), upward is (0, 0, +1).
        #   (-1,0,0) x (0,0,+1) = (0, +1, 0) = OUTWARD from cylinder, which is OPPOSITE to inward normal (0, -1, 0)!
        # So for INWARD normal (0, -1, 0) we want:
        #   tangent (+1, 0, 0) at bottom -> b_up .F. (neg -> pos)? Check: (+1,0,0) x (0,0,+1) = (0, -1, 0) = INWARD! YES!
        # Let's double check EVERY edge of both half-cylinders by exact cross product:
        # Upper half (y = cy + r, inward normal = (0, -1, 0)):
        #   Start at (neg, bot) -> b_up .F. -> (pos, bot) -> e_vpos .T. -> (pos, top) -> t_up .T. -> (neg, top) -> e_vneg .F. -> (neg, bot).
        #   Check: b_up .F. goes neg->pos (+X at bottom), e_vpos .T. goes bot->top (+Z), (+X) x (+Z) = (0, -1, 0) = INWARD!
        # Lower half (y = cy - r, inward normal = (0, +1, 0)):
        #   Start at (pos, bot) -> b_lo .F. -> (neg, bot) -> e_vneg .T. -> (neg, top) -> t_lo .T. -> (pos, top) -> e_vpos .F. -> (pos, bot).
        #   Check: b_lo .F. goes pos->neg (-X at bottom), e_vneg .T. goes bot->top (+Z), (-X) x (+Z) = (0, +1, 0) = INWARD!
        # Now check shared edge pairing!
        #   e_vpos: .T. in upper, .F. in lower -> PAIRED!
        #   e_vneg: .F. in upper, .T. in lower -> PAIRED!
        #   t_up / t_lo: .T. in cylinder -> so top +Z planar face MUST use t_up .F., t_lo .F. (which is CW seen from +Z = INNER HOLE!). PAIRED!
        #   b_up / b_lo: .F. in cylinder -> so bottom -Z planar face (or +Z blind cap) MUST use b_up .T., b_lo .T. (CCW seen from +Z = INNER HOLE on -Z face, OR OUTER BOUND on +Z blind cap!). PAIRED!
        cyl_surf = self.add(f"CYLINDRICAL_SURFACE('',#{self.ax2((cx, cy, z_bot), (0, 0, 1), (1, 0, 0))},{r:.6f})")

        b1 = self.make_bound([(b_up, False), (e_vpos, True), (t_up, True), (e_vneg, False)], is_outer=True)
        self.faces.append(self.add(f"ADVANCED_FACE('',(#{b1}),#{cyl_surf},.F.)"))

        b2 = self.make_bound([(b_lo, False), (e_vneg, True), (t_lo, True), (e_vpos, False)], is_outer=True)
        self.faces.append(self.add(f"ADVANCED_FACE('',(#{b2}),#{cyl_surf},.F.)"))

        top_hole_cw = [(t_lo, False), (t_up, False)]
        bot_hole_ccw = [(b_up, True), (b_lo, True)]
        return top_hole_cw, bot_hole_ccw

    def verify_2_manifold(self):
        """Strict topological proof: every single edge in the B-Rep must be used
        EXACTLY twice — once with .T. and once with .F. (watertight closed manifold!)."""
        for eid, uses in self.edge_usage.items():
            if len(uses) != 2 or sorted(uses) != [False, True]:
                raise AssertionError(f"Non-manifold edge #{eid} in {self.part_name}: uses={uses}")

    def save(self, path: Path):
        self.verify_2_manifold()
        shell = self.add(f"CLOSED_SHELL('',({','.join(f'#{f}' for f in self.faces)}))")
        solid = self.add(f"MANIFOLD_SOLID_BREP('{self.part_name}',#{shell})")

        # Standard AP214 product & mm-unit header entities
        ctx_ax = self.ax2((0, 0, 0), (0, 0, 1), (1, 0, 0))
        u_len = self.add("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
        u_ang = self.add("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
        u_sol = self.add("(NAMED_UNIT(*)SOLID_ANGLE_UNIT()SI_UNIT($,.STERADIAN.))")
        unc = self.add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),#{u_len},'distance_accuracy_value','maximum model space distance between geometric entities at asserted connectivities')")
        g_ctx = self.add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{unc}))GLOBAL_UNIT_ASSIGNED_CONTEXT((#{u_len},#{u_ang},#{u_sol}))REPRESENTATION_CONTEXT('Context3D','3D Context with UNIT and UNCERTAINTY'))")
        rep = self.add(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{self.part_name}',(#{solid},#{ctx_ax}),#{g_ctx})")

        app_ctx = self.add("APPLICATION_CONTEXT('automotive_design')")
        self.add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app_ctx})")
        p_ctx = self.add(f"PRODUCT_CONTEXT('',#{app_ctx},'mechanical')")
        prod = self.add(f"PRODUCT('{self.part_name}','{self.part_name}','',(#{p_ctx}))")
        pdf = self.add(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})")
        pd_ctx = self.add(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{app_ctx},'design')")
        pdef = self.add(f"PRODUCT_DEFINITION('design','',#{pdf},#{pd_ctx})")
        pds = self.add(f"PRODUCT_DEFINITION_SHAPE('','',#{pdef})")
        self.add(f"SHAPE_DEFINITION_REPRESENTATION(#{pds},#{rep})")

        now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        header = [
            "ISO-10303-21;",
            "HEADER;",
            f"FILE_DESCRIPTION(('E7 VNA Test Coupon 1.5mm CAD - {self.part_name}'),'2;1');",
            f"FILE_NAME('{path.name}','{now}',('Antigravity CAD'),('EMC Lab'),'PurePython AP214 B-Rep','E7 Generator','');",
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));",
            "ENDSEC;",
            "DATA;",
        ]
        footer = ["ENDSEC;", "END-ISO-10303-21;"]
        path.write_text("\n".join(header + self.lines + footer) + "\n", encoding="ascii")


def build_plate_step(part_name: str, L: float, W: float, T: float, holes: list, out_path: Path):
    sb = StepBuilder(part_name)
    # 4 bottom & 4 top corners
    p00, p10, p11, p01 = (0, 0, 0), (L, 0, 0), (L, W, 0), (0, W, 0)
    q00, q10, q11, q01 = (0, 0, T), (L, 0, T), (L, W, T), (0, W, T)

    # Bottom edges (CCW seen from +Z)
    eb0 = sb.line_edge(p00, p10)
    eb1 = sb.line_edge(p10, p11)
    eb2 = sb.line_edge(p11, p01)
    eb3 = sb.line_edge(p01, p00)
    # Top edges (CCW seen from +Z)
    et0 = sb.line_edge(q00, q10)
    et1 = sb.line_edge(q10, q11)
    et2 = sb.line_edge(q11, q01)
    et3 = sb.line_edge(q01, q00)
    # Vertical edges (bottom -> top)
    ev0 = sb.line_edge(p00, q00)
    ev1 = sb.line_edge(p10, q10)
    ev2 = sb.line_edge(p11, q11)
    ev3 = sb.line_edge(p01, q01)

    top_holes, bot_holes = [], []
    for hx, hy, hd, _ in holes:
        th, bh = sb.add_cylindrical_hole(hx, hy, hd / 2.0, 0.0, T)
        top_holes.append(th)
        bot_holes.append(bh)

    # Top (+Z) and Bottom (-Z) planar faces
    sb.add_planar_face((0, 0, T), (0, 0, 1), (1, 0, 0), [(et0, True), (et1, True), (et2, True), (et3, True)], top_holes)
    sb.add_planar_face((0, 0, 0), (0, 0, -1), (1, 0, 0), [(eb3, False), (eb2, False), (eb1, False), (eb0, False)], bot_holes)

    # 4 outer side faces (outward normals: -Y, +X, +Y, -X)
    sb.add_planar_face(p00, (0, -1, 0), (1, 0, 0), [(eb0, True), (ev1, True), (et0, False), (ev0, False)])
    sb.add_planar_face(p10, (1, 0, 0), (0, 1, 0), [(eb1, True), (ev2, True), (et1, False), (ev1, False)])
    sb.add_planar_face(p11, (0, 1, 0), (-1, 0, 0), [(eb2, True), (ev3, True), (et2, False), (ev2, False)])
    sb.add_planar_face(p01, (-1, 0, 0), (0, -1, 0), [(eb3, True), (ev0, True), (et3, False), (ev3, False)])

    sb.save(out_path)


def build_pom_jig_step(out_path: Path):
    """Exact 2-manifold B-Rep for POM BaseJig:
    256 x 136 x 10.0 mm outer block, top recessed pocket 240.4 x 120.4 mm (depth 1.5 mm -> z=8.5),
    12 through-holes (4x Ø18 SMA + 8x Ø6.5 nut clearance) from z=0 to z=8.5,
    2 blind Ø2.0 mm alignment dowel holes from z=2.5 to z=8.5."""
    sb = StepBuilder("POM_BaseJig_256x136x10mm")
    L, W, H = POM_L, POM_W, POM_T
    z_flr = H - POCKET_DEPTH  # 8.5 mm
    px0, px1 = (L - POCKET_L) / 2.0, (L + POCKET_L) / 2.0
    py0, py1 = (W - POCKET_W) / 2.0, (W + POCKET_W) / 2.0

    # Outer box edges
    p00, p10, p11, p01 = (0, 0, 0), (L, 0, 0), (L, W, 0), (0, W, 0)
    q00, q10, q11, q01 = (0, 0, H), (L, 0, H), (L, W, H), (0, W, H)
    eb0, eb1, eb2, eb3 = sb.line_edge(p00, p10), sb.line_edge(p10, p11), sb.line_edge(p11, p01), sb.line_edge(p01, p00)
    et0, et1, et2, et3 = sb.line_edge(q00, q10), sb.line_edge(q10, q11), sb.line_edge(q11, q01), sb.line_edge(q01, q00)
    ev0, ev1, ev2, ev3 = sb.line_edge(p00, q00), sb.line_edge(p10, q10), sb.line_edge(p11, q11), sb.line_edge(p01, q01)

    # Inner pocket edges (floor z=z_flr, rim z=H)
    f00, f10, f11, f01 = (px0, py0, z_flr), (px1, py0, z_flr), (px1, py1, z_flr), (px0, py1, z_flr)
    r00, r10, r11, r01 = (px0, py0, H), (px1, py0, H), (px1, py1, H), (px0, py1, H)
    ef0, ef1, ef2, ef3 = sb.line_edge(f00, f10), sb.line_edge(f10, f11), sb.line_edge(f11, f01), sb.line_edge(f01, f00)
    er0, er1, er2, er3 = sb.line_edge(r00, r10), sb.line_edge(r10, r11), sb.line_edge(r11, r01), sb.line_edge(r01, r00)
    ep0, ep1, ep2, ep3 = sb.line_edge(f00, r00), sb.line_edge(f10, r10), sb.line_edge(f11, r11), sb.line_edge(f01, r01)

    flr_holes, bot_holes = [], []
    # 4x Ø18 SMA bottom through-holes (z=0..8.5)
    for gx in (X_SMA_L, X_SMA_R):
        for gy in SMA_Y:
            th, bh = sb.add_cylindrical_hole(gx + 8.0, gy + 68.0, D_SMA_BOTTOM_CLEAR / 2.0, 0.0, z_flr)
            flr_holes.append(th); bot_holes.append(bh)
    # 8x Ø6.5 M3 nut clearance through-holes (z=0..8.5)
    for gx in (X_FAST_L, X_FAST_R):
        for gy in FASTENER_Y:
            th, bh = sb.add_cylindrical_hole(gx + 8.0, gy + 68.0, D_NUT_BOTTOM_CLEAR / 2.0, 0.0, z_flr)
            flr_holes.append(th); bot_holes.append(bh)
    # 2x Ø2.0 blind dowel pin holes (z=2.5..8.5) + planar bottom cap at z=2.5 (+Z normal)
    for gy in DOWEL_Y:
        cx, cy = 120.0 + 8.0, gy + 68.0
        th, cap_outer = sb.add_cylindrical_hole(cx, cy, D_DOWEL_PIN / 2.0, 2.5, z_flr)
        flr_holes.append(th)
        sb.add_planar_face((cx, cy, 2.5), (0, 0, 1), (1, 0, 0), cap_outer)

    # Bottom face (-Z): outer rect minus 12 through-holes
    sb.add_planar_face((0, 0, 0), (0, 0, -1), (1, 0, 0), [(eb3, False), (eb2, False), (eb1, False), (eb0, False)], bot_holes)
    # Top rim face (+Z): outer rect minus inner pocket opening (CW seen from +Z)
    sb.add_planar_face((0, 0, H), (0, 0, 1), (1, 0, 0), [(et0, True), (et1, True), (et2, True), (et3, True)],
                       [[(er3, False), (er2, False), (er1, False), (er0, False)]])
    # Pocket floor face (+Z): pocket rect minus 14 holes
    sb.add_planar_face((px0, py0, z_flr), (0, 0, 1), (1, 0, 0), [(ef0, True), (ef1, True), (ef2, True), (ef3, True)], flr_holes)

    # 4 outer side walls
    sb.add_planar_face(p00, (0, -1, 0), (1, 0, 0), [(eb0, True), (ev1, True), (et0, False), (ev0, False)])
    sb.add_planar_face(p10, (1, 0, 0), (0, 1, 0), [(eb1, True), (ev2, True), (et1, False), (ev1, False)])
    sb.add_planar_face(p11, (0, 1, 0), (-1, 0, 0), [(eb2, True), (ev3, True), (et2, False), (ev2, False)])
    sb.add_planar_face(p01, (-1, 0, 0), (0, -1, 0), [(eb3, True), (ev0, True), (et3, False), (ev3, False)])

    # 4 inner pocket side walls (normals point INWARD into pocket: +Y, -X, -Y, +X)
    sb.add_planar_face(f00, (0, 1, 0), (-1, 0, 0), [(ef0, False), (ep0, True), (er0, True), (ep1, False)])
    sb.add_planar_face(f10, (-1, 0, 0), (0, -1, 0), [(ef1, False), (ep1, True), (er1, True), (ep2, False)])
    sb.add_planar_face(f11, (0, -1, 0), (1, 0, 0), [(ef2, False), (ep2, True), (er2, True), (ep3, False)])
    sb.add_planar_face(f01, (1, 0, 0), (0, 1, 0), [(ef3, False), (ep3, True), (er3, True), (ep0, False)])

    sb.save(out_path)


def generate_all_step():
    strap_holes = [(STRAP_L / 2.0 + hx, STRAP_W / 2.0, D_M3_HOLE, "M3") for hx in STRAP_HOLE_X]
    build_plate_step("Al_HalfPlate_119x120x1p5mm", L_HALF, W_PLATE, T_PLATE, get_half_plate_holes("left"), OUT_DIR / "01_Al_HalfPlate_119x120x1p5mm.step")
    build_plate_step("Al_FullPlate_240x120x1p5mm", L_FULL, W_PLATE, T_PLATE, get_full_plate_holes(), OUT_DIR / "02_Al_FullPlate_240x120x1p5mm.step")
    build_plate_step("Al_FastenerStrap_14x5x1p5mm", STRAP_L, STRAP_W, T_PLATE, strap_holes, OUT_DIR / "03_Al_FastenerStrap_14x5x1p5mm.step")
    build_pom_jig_step(OUT_DIR / "04_POM_BaseJig_256x136x10mm.step")
    build_plate_step("CFRP_HalfPlate_119x120x1p5mm", L_HALF, W_PLATE, T_PLATE, get_half_plate_holes("right"), OUT_DIR / "05_CFRP_HalfPlate_119x120x1p5mm.step")
    print("Generated and 2-manifold-verified all 5 ISO 10303-21 AP214 STEP (.step) files!")


# =============================================================================
# 3. HIGH-DPI VISUAL ENGINEERING BLUEPRINT
# =============================================================================
def generate_blueprint_png():
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig = plt.figure(figsize=(13.5, 9.2), dpi=220)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], width_ratios=[1.35, 1.0], hspace=0.34, wspace=0.22)

    ax = fig.add_subplot(gs[0, 0])
    ax.add_patch(patches.Rectangle((0, -60), 119, 120, fc="#dbe9f6", ec="#1b365d", lw=1.6, label="Al 半板 (119×120×1.5 mm)"))
    ax.add_patch(patches.Rectangle((121, -60), 119, 120, fc="#e2e2e2", ec="#333333", lw=1.6, hatch="///", label="CFRP 半板 (119×120×1.5 mm)"))
    ax.add_patch(patches.Rectangle((119, -60), 2, 120, fc="#ffe5e5", ec="#cc0000", lw=0.8, ls="--", label="2.0 mm 空气拼缝"))
    for side, xoff in (("left", 0.0), ("right", 121.0)):
        for x, y_shift, d, lbl in get_half_plate_holes(side):
            y = y_shift - 60.0
            col = "#d62728" if lbl == "M3" else ("#1f77b4" if lbl == "SMA_CTR" else "#2ca02c")
            ax.add_patch(patches.Circle((x + xoff, y), d / 2.0, fc="white", ec=col, lw=1.2, zorder=5))
    ax.annotate("M3 通孔 Ø3.2 (每半板4颗)\nx=115.5 / 124.5\ny=-40, 0, +10, +40",
                xy=(115.5, 40), xytext=(45, 38), fontsize=7.8,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d62728", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#d62728", lw=1.0))
    ax.annotate("SMA 底馈孔组 (x=20 / 220, y=±10)\n中心孔 Ø4.2 + 安装孔 2×Ø2.6 (距12.2)",
                xy=(20, -10), xytext=(28, -52), fontsize=7.8,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#1f77b4", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.0))
    ax.set_xlim(-10, 250); ax.set_ylim(-70, 72); ax.set_aspect("equal")
    ax.set_title("(a) 铝半板 + CFRP 半板 1.5 mm 加工孔位总图 (单位: mm)", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)"); ax.grid(True, ls=":", alpha=0.4)
    ax.legend(loc="upper right", fontsize=7.5)

    ax = fig.add_subplot(gs[0, 1])
    ax.add_patch(patches.Rectangle((-8, -68), POM_L, POM_W, fc="#f4f1ea", ec="#444444", lw=1.6, label="POM 外框 256×136×10 mm"))
    ax.add_patch(patches.Rectangle((-0.2, -60.2), POCKET_L, POCKET_W, fc="#ffffff", ec="#1b365d", lw=1.2, ls="--", label="顶面沉槽 240.4×120.4 (深1.5)"))
    for gx in (X_SMA_L, X_SMA_R):
        for gy in SMA_Y:
            ax.add_patch(patches.Circle((gx, gy), D_SMA_BOTTOM_CLEAR / 2.0, fc="#fff3cd", ec="#cc8800", lw=1.2))
    for gx in (X_FAST_L, X_FAST_R):
        for gy in FASTENER_Y:
            ax.add_patch(patches.Circle((gx, gy), D_NUT_BOTTOM_CLEAR / 2.0, fc="#fde2e2", ec="#d62728", lw=1.0))
    for gy in DOWEL_Y:
        ax.add_patch(patches.Circle((120.0, gy), D_DOWEL_PIN / 2.0, fc="#d4edda", ec="#1e7e34", lw=1.2))
    ax.text(20, -29, "4×Ø18 SMA\n底部穿线孔", fontsize=7.2, ha="center", color="#996600")
    ax.text(120, -24, "8×Ø6.5\n螺母避让孔", fontsize=7.2, ha="center", color="#b02a37")
    ax.text(142, 52, "2×Ø2.0 气隙销孔\n(深6mm, y=±54)", fontsize=7.2, color="#1e7e34")
    ax.set_xlim(-18, 266); ax.set_ylim(-80, 82); ax.set_aspect("equal")
    ax.set_title("(b) POM 绝缘定位底座 (嘉立创 CNC, 10 mm 厚)", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)"); ax.grid(True, ls=":", alpha=0.4)
    ax.legend(loc="lower right", fontsize=7.2)

    ax = fig.add_subplot(gs[1, 0])
    ax.add_patch(patches.Rectangle((0, 12), STRAP_L, STRAP_W, fc="#dbe9f6", ec="#1b365d", lw=1.5))
    for hx in STRAP_HOLE_X:
        ax.add_patch(patches.Circle((STRAP_L / 2.0 + hx, 12 + STRAP_W / 2.0), D_M3_HOLE / 2.0, fc="white", ec="#d62728", lw=1.2))
    ax.text(16, 14.5, "跨缝紧固件短接条 (03_Al_FastenerStrap)\n14.0 × 5.0 × 1.5 mm, 2×Ø3.2 通孔 (孔距 9.0 mm)", fontsize=8.5, va="center")
    ax.add_patch(patches.Rectangle((0, 0), 40.0, 4.0, fc="#fff3cd", ec="#b8860b", lw=1.4))
    for ny in (20.0 - 11.1, 20.0 - 8.9, 20.0 + 8.9, 20.0 + 11.1):
        ax.add_patch(patches.Wedge((ny, 4.0), 0.55, 180, 360, fc="white", ec="#cc0000", lw=1.0))
    ax.text(0, 6.2, "PMI 低介电泡沫导线支架剖面 (宽 40 mm × 高 4.0 mm, 4 道 R0.55 半圆槽)", fontsize=8.3, color="#8a6300")
    ax.set_xlim(-2, 52); ax.set_ylim(-2, 21); ax.set_aspect("equal")
    ax.set_title("(c) 紧固件短接条 & PMI 泡沫导线支架详图", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax.set_xlabel("局部坐标 (mm)"); ax.set_ylabel("mm"); ax.grid(True, ls=":", alpha=0.4)

    ax = fig.add_subplot(gs[1, 1])
    ax.add_patch(patches.Rectangle((0, 15), 50, 50, fc="#e2e2e2", ec="#333333", lw=1.4, hatch="///"))
    ax.add_patch(patches.Rectangle((60, 15), 50, 50, fc="#e2e2e2", ec="#333333", lw=1.4, hatch="///"))
    ax.text(25, 40, "50×50 mm\n四线范德堡法\n电导率标定片 #1", ha="center", va="center", fontsize=8.2, bbox=dict(fc="white", ec="none", alpha=0.88))
    ax.text(85, 40, "50×50 mm\n同批次标定片 #2\n(复测备用)", ha="center", va="center", fontsize=8.2, bbox=dict(fc="white", ec="none", alpha=0.88))
    ax.set_xlim(-6, 118); ax.set_ylim(-2, 82); ax.set_aspect("equal")
    ax.set_title("(d) 同批次准各向同性 CFRP 电导率标定片 (2片)", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)"); ax.grid(True, ls=":", alpha=0.4)

    fig.suptitle("E7 金属–CFRP 拼缝 VNA 测试试件 CAD 加工图纸核对单（1.5 mm 国内标准现货版）",
                 fontsize=12.5, fontweight="bold", color="#1b365d", y=0.98)
    fig.savefig(OUT_DIR / "E7_1p5mm_工程图纸总览.png", bbox_inches="tight", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    # Clean any temporary file from earlier test
    (OUT_DIR / "_export_step_tmp.lua").unlink(missing_ok=True)
    generate_all_dxf()
    generate_all_step()
    generate_blueprint_png()
    print("\n=== ALL CAD FILES READY ===")
    for f in sorted(OUT_DIR.iterdir()):
        print(f"  {f.name:44s}  {f.stat().st_size:8,d} bytes")
