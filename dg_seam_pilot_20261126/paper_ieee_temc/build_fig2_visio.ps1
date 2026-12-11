# Build native editable Microsoft Visio (.vsdx) schematic for Fig. 2 (Complete TC-DG-MTL Equivalent Circuit)
# Exact IEEE two-column width: 7.16 in x 3.25 in so 8.0-9.0 pt Times New Roman renders at true print size!
# Synchronized 100% with the unified Section II symbol ledger:
#   Longitudinal p.u.l.: L^lon_x, C^lon_x, Z_{s,Lx}/w_k, Z_{s,Rx}/w_k; nodal spans: Y_{x,span}^(m-1), Y_{x,span}^(m+1)
#   Transverse lumped:   Z_{y,int}, L_{y,pp}, M_{pq}=L_{y,pq}; nodal network: Y_{y,n}
#   Fastener & Ports:    Z_c = R_c + jw L_c, Y_term (V_s, R_L, L_arm, L_gnd)
#   Explicit physical callout: L_xy = 0 (coupled via common KCL nodes)
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$figDir = Join-Path $scriptDir 'figures'
if (!(Test-Path $figDir)) { New-Item -ItemType Directory -Path $figDir | Out-Null }
$vsdxPath = Join-Path $figDir 'fig2_tc_dg_mtl_circuit.vsdx'
$pdfPath  = Join-Path $figDir 'fig2_tc_dg_circuit.pdf'

try {
    $app = New-Object -ComObject Visio.InvisibleApp
} catch {
    $app = New-Object -ComObject Visio.Application
    $app.Visible = $false
}
$app.AlertResponse = 1

try {
    $doc = $app.Documents.Add("")
    $page = $doc.Pages.Item(1)
    $ps = $page.PageSheet

    $ps.CellsU("PageWidth").FormulaU  = "7.16 in"
    $ps.CellsU("PageHeight").FormulaU = "3.26 in"
    $ps.CellsU("PageLeftMargin").FormulaU   = "0 in"
    $ps.CellsU("PageRightMargin").FormulaU  = "0 in"
    $ps.CellsU("PageTopMargin").FormulaU    = "0 in"
    $ps.CellsU("PageBottomMargin").FormulaU = "0 in"
    $ps.CellsU("PrintPageOrientation").FormulaU = "2"

    $tnrId = $doc.Fonts.Item("Times New Roman").ID

    function Set-ShapeStyle($s, [string]$lineRgb="RGB(0,0,0)", [double]$lwPt=1.0, [int]$linePat=1,
                            [string]$fillRgb=$null, [int]$fillPat=0) {
        $s.CellsU("LinePattern").FormulaU = "$linePat"
        if ($linePat -ne 0) {
            $s.CellsU("LineColor").FormulaU = $lineRgb
            $s.CellsU("LineWeight").FormulaU = "${lwPt} pt"
        }
        $s.CellsU("FillPattern").FormulaU = "$fillPat"
        if ($fillPat -ne 0 -and $fillRgb) {
            $s.CellsU("FillForegnd").FormulaU = $fillRgb
        }
    }

    function Add-RichLabel([double]$x1, [double]$y1, [double]$x2, [double]$y2, $runs,
                           [int]$hAlign=1, [int]$vAlign=1, [string]$bgRgb=$null, [string]$ecRgb=$null) {
        $s = $page.DrawRectangle($x1, $y1, $x2, $y2)
        if ($bgRgb -and $ecRgb) {
            Set-ShapeStyle $s -lineRgb $ecRgb -lwPt 0.65 -linePat 1 -fillRgb $bgRgb -fillPat 1
        } elseif ($bgRgb) {
            Set-ShapeStyle $s -linePat 0 -fillRgb $bgRgb -fillPat 1
        } else {
            Set-ShapeStyle $s -linePat 0 -fillPat 0
        }
        $s.CellsU("TopMargin").FormulaU    = "0 pt"
        $s.CellsU("BottomMargin").FormulaU = "0 pt"
        $s.CellsU("LeftMargin").FormulaU   = "0 pt"
        $s.CellsU("RightMargin").FormulaU  = "0 pt"
        $s.CellsU("VerticalAlign").FormulaU = "$vAlign"
        $s.CellsU("Para.HorzAlign").FormulaU = "$hAlign"

        $full = ""
        foreach ($r in $runs) { $full += $r.t }
        $s.Text = $full

        $pos = 0
        foreach ($r in $runs) {
            $len = $r.t.Length
            if ($len -gt 0) {
                $ch = $s.Characters
                $ch.Begin = $pos
                $ch.End   = $pos + $len
                $ch.CharProps(0) = $tnrId
                $ch.CharProps(53) = $tnrId
                $ch.CharProps(54) = $tnrId
                $style = 0
                if ($r.b) { $style = $style -bor 1 }
                if ($r.i) { $style = $style -bor 2 }
                $ch.CharProps(2) = $style
                $sz = if ($r.sz) { $r.sz } else { 8.5 }
                $ch.CharProps(7) = $sz
                $cpos = 0
                if ($r.sup) { $cpos = 1 }
                elseif ($r.sub) { $cpos = 2 }
                $ch.CharProps(16) = 0 # visCharacterLetterspace
                $ch.CharProps(4) = $cpos # visCharacterPos: normal / superscript / subscript
            }
            $pos += $len
        }
        $nRows = $s.RowCount(3)
        for ($ri = 0; $ri -lt $nRows; $ri++) {
            try { $s.CellsSRC(3, $ri, 0).FormulaU = 'FONT("Times New Roman")' } catch {}
            try { $s.CellsSRC(3, $ri, 53).FormulaU = 'FONT("Times New Roman")' } catch {}
            try { $s.CellsSRC(3, $ri, 17).FormulaU = '0 pt' } catch {}
        }
        $rowIdx = 0
        foreach ($r in $runs) {
            if ($r.t.Length -gt 0) {
                if ($r.rgb -and $rowIdx -lt $nRows) {
                    try { $s.CellsSRC(3, $rowIdx, 1).FormulaU = $r.rgb } catch {}
                }
                $rowIdx++
            }
        }
        return $s
    }

    function Add-Line([double]$x1, [double]$y1, [double]$x2, [double]$y2,
                      [string]$rgb="RGB(0,0,0)", [double]$lw=1.0, [int]$pat=1) {
        $l = $page.DrawLine($x1, $y1, $x2, $y2)
        Set-ShapeStyle $l -lineRgb $rgb -lwPt $lw -linePat $pat -fillPat 0
        return $l
    }

    function Add-Dot([double]$cx, [double]$cy, [double]$r=0.028,
                     [string]$lineRgb="RGB(0,0,0)", [string]$fillRgb="RGB(0,0,0)", [double]$lw=0.9) {
        $d = $page.DrawOval($cx - $r, $cy - $r, $cx + $r, $cy + $r)
        Set-ShapeStyle $d -lineRgb $lineRgb -lwPt $lw -linePat 1 -fillRgb $fillRgb -fillPat 1
        return $d
    }

    function Add-ResistorH([double]$x1, [double]$x2, [double]$y, [double]$h=0.082,
                           [string]$ec="RGB(8,48,107)", [string]$fc="RGB(255,255,255)", [double]$lw=1.0) {
        $cx = 0.5 * ($x1 + $x2); $w = ($x2 - $x1) * 0.64
        Add-Line $x1 $y ($cx - 0.5*$w) $y $ec $lw | Out-Null
        Add-Line ($cx + 0.5*$w) $y $x2 $y $ec $lw | Out-Null
        $box = $page.DrawRectangle($cx - 0.5*$w, $y - 0.5*$h, $cx + 0.5*$w, $y + 0.5*$h)
        Set-ShapeStyle $box -lineRgb $ec -lwPt $lw -linePat 1 -fillRgb $fc -fillPat 1
        return $box
    }

    function Add-ResistorV([double]$x, [double]$y1, [double]$y2, [double]$w=0.078,
                           [string]$ec="RGB(27,120,55)", [string]$fc="RGB(229,245,224)", [double]$lw=1.0) {
        $cy = 0.5 * ($y1 + $y2); $h = ($y2 - $y1) * 0.62
        Add-Line $x $y1 $x ($cy - 0.5*$h) $ec $lw | Out-Null
        Add-Line $x ($cy + 0.5*$h) $x $y2 $ec $lw | Out-Null
        $box = $page.DrawRectangle($x - 0.5*$w, $cy - 0.5*$h, $x + 0.5*$w, $cy + 0.5*$h)
        Set-ShapeStyle $box -lineRgb $ec -lwPt $lw -linePat 1 -fillRgb $fc -fillPat 1
        return $box
    }

    function Add-InductorH([double]$x1, [double]$x2, [double]$y, [int]$n=3, [double]$r=0.048,
                           [string]$ec="RGB(0,0,0)", [double]$lw=1.0) {
        $tot = 2.0 * $n * $r; $cx = 0.5 * ($x1 + $x2); $xs = $cx - 0.5 * $tot; $xe = $cx + 0.5 * $tot
        Add-Line $x1 $y $xs $y $ec $lw | Out-Null
        Add-Line $xe $y $x2 $y $ec $lw | Out-Null
        for ($k = 0; $k -lt $n; $k++) {
            $ax1 = $xs + 2.0 * $k * $r; $ax2 = $ax1 + 2.0 * $r; $am = $ax1 + $r
            $arc = $page.DrawArcByThreePoints($ax1, $y, $ax2, $y, $am, $y + $r)
            Set-ShapeStyle $arc -lineRgb $ec -lwPt $lw -linePat 1 -fillPat 0
        }
        return $xs
    }

    function Add-InductorV([double]$x, [double]$y1, [double]$y2, [int]$n=3, [double]$r=0.036,
                           [int]$side=1, [string]$ec="RGB(27,120,55)", [double]$lw=1.0) {
        $tot = 2.0 * $n * $r; $cy = 0.5 * ($y1 + $y2); $ys = $cy - 0.5 * $tot; $ye = $cy + 0.5 * $tot
        Add-Line $x $y1 $x $ys $ec $lw | Out-Null
        Add-Line $x $ye $x $y2 $ec $lw | Out-Null
        for ($k = 0; $k -lt $n; $k++) {
            $ay1 = $ys + 2.0 * $k * $r; $ay2 = $ay1 + 2.0 * $r; $am = $ay1 + $r
            $arc = $page.DrawArcByThreePoints($x, $ay1, $x, $ay2, $x + $side * $r, $am)
            Set-ShapeStyle $arc -lineRgb $ec -lwPt $lw -linePat 1 -fillPat 0
        }
    }

    function Add-CapacitorV([double]$x, [double]$y1, [double]$y2, [double]$pw=0.105, [double]$gap=0.036,
                            [string]$ec="RGB(0,0,0)", [double]$lw=0.95) {
        $cy = 0.5 * ($y1 + $y2)
        Add-Line $x $y1 $x ($cy - 0.5*$gap) $ec $lw | Out-Null
        Add-Line $x ($cy + 0.5*$gap) $x $y2 $ec $lw | Out-Null
        Add-Line ($x - 0.5*$pw) ($cy - 0.5*$gap) ($x + 0.5*$pw) ($cy - 0.5*$gap) $ec ($lw*1.2) | Out-Null
        Add-Line ($x - 0.5*$pw) ($cy + 0.5*$gap) ($x + 0.5*$pw) ($cy + 0.5*$gap) $ec ($lw*1.2) | Out-Null
    }

    function Add-VSource([double]$cx, [double]$cy, [double]$r=0.068, [string]$ec="RGB(192,32,32)", [double]$lw=1.05) {
        $cir = $page.DrawOval($cx - $r, $cy - $r, $cx + $r, $cy + $r)
        Set-ShapeStyle $cir -lineRgb $ec -lwPt $lw -linePat 1 -fillRgb "RGB(255,255,255)" -fillPat 1
        $a1 = $page.DrawArcByThreePoints($cx - 0.56*$r, $cy, $cx, $cy, $cx - 0.28*$r, $cy + 0.32*$r)
        Set-ShapeStyle $a1 -lineRgb $ec -lwPt ($lw*0.95) -linePat 1 -fillPat 0
        $a2 = $page.DrawArcByThreePoints($cx, $cy, $cx + 0.56*$r, $cy, $cx + 0.28*$r, $cy - 0.32*$r)
        Set-ShapeStyle $a2 -lineRgb $ec -lwPt ($lw*0.95) -linePat 1 -fillPat 0
    }

    function Add-Bracket([double]$x1, [double]$x2, [double]$y, [double]$h=0.055, [string]$ec="RGB(68,68,68)") {
        Add-Line $x1 ($y - $h) $x1 $y $ec 0.85 | Out-Null
        Add-Line $x1 $y $x2 $y $ec 0.85 | Out-Null
        Add-Line $x2 $y $x2 ($y - $h) $ec 0.85 | Out-Null
    }

    function Add-MutualArc([double]$x1, [double]$y1, [double]$xm, [double]$ym, [double]$x2, [double]$y2,
                           [string]$ec="RGB(106,61,154)", [double]$lw=1.15, [int]$pat=1) {
        $arc = $page.DrawArcByThreePoints($x1, $y1, $x2, $y2, $xm, $ym)
        Set-ShapeStyle $arc -lineRgb $ec -lwPt $lw -linePat $pat -fillPat 0
        $arc.CellsU("BeginArrow").FormulaU = "4"
        $arc.CellsU("EndArrow").FormulaU   = "4"
        $arc.CellsU("BeginArrowSize").FormulaU = "1"
        $arc.CellsU("EndArrowSize").FormulaU   = "1"
        return $arc
    }

    # =========================================================================
    # 1. SHADED REGIONS & TOP BRACKETS (NO top banner, NO bottom gray bar!)
    # =========================================================================
    $bL = $page.DrawRectangle(0.05, 0.06, 0.80, 2.94)
    Set-ShapeStyle $bL -lineRgb "RGB(91,124,153)" -lwPt 0.85 -linePat 2 -fillRgb "RGB(234,241,247)" -fillPat 1

    $bR = $page.DrawRectangle(6.36, 0.06, 7.11, 2.94)
    Set-ShapeStyle $bR -lineRgb "RGB(91,124,153)" -lwPt 0.85 -linePat 2 -fillRgb "RGB(234,241,247)" -fillPat 1

    $bAl = $page.DrawRectangle(0.86, 0.06, 2.34, 2.88)
    Set-ShapeStyle $bAl -lineRgb "RGB(122,167,207)" -lwPt 0.8 -linePat 2 -fillRgb "RGB(230,243,252)" -fillPat 1

    $bSeam = $page.DrawRectangle(2.40, 0.06, 4.76, 2.88)
    Set-ShapeStyle $bSeam -lineRgb "RGB(217,123,56)" -lwPt 0.85 -linePat 2 -fillRgb "RGB(254,242,232)" -fillPat 1

    $bCf = $page.DrawRectangle(4.82, 0.06, 6.30, 2.88)
    Set-ShapeStyle $bCf -lineRgb "RGB(122,167,207)" -lwPt 0.8 -linePat 2 -fillRgb "RGB(230,243,252)" -fillPat 1

    # Top segment brackets using exact new symbol ledger: Y_{x,n} and Y_{y,n}!
    Add-Bracket 0.89 2.31 2.98 0.05 "RGB(50,75,105)"
    Add-RichLabel 0.78 2.99 2.42 3.24 @(
        @{t='Al Span '; b=$true; sz=9.0; rgb='RGB(15,35,65)'},
        @{t='Y'; b=$true; sz=9.0; rgb='RGB(15,35,65)'},
        @{t='x,n'; i=$true; sub=$true; sz=8.0; rgb='RGB(15,35,65)'},
        @{t=' ('; sz=8.5; rgb='RGB(15,35,65)'},
        @{t='Z'; i=$true; sz=8.5; rgb='RGB(15,35,65)'},
        @{t='s,Lx'; i=$true; sub=$true; sz=7.5; rgb='RGB(15,35,65)'},
        @{t=')'; sz=8.5; rgb='RGB(15,35,65)'}
    ) 1 1 | Out-Null

    Add-Bracket 2.44 4.72 2.98 0.05 "RGB(179,84,18)"
    Add-RichLabel 2.34 2.99 4.82 3.24 @(
        @{t='Seam ('; b=$true; sz=9.0; rgb='RGB(140,45,4)'},
        @{t='g'; b=$true; i=$true; sz=9.0; rgb='RGB(140,45,4)'},
        @{t=') & Transverse Network '; b=$true; sz=9.0; rgb='RGB(140,45,4)'},
        @{t='Y'; b=$true; sz=9.0; rgb='RGB(140,45,4)'},
        @{t='y,n'; b=$true; i=$true; sub=$true; sz=8.0; rgb='RGB(140,45,4)'}
    ) 1 1 | Out-Null

    Add-Bracket 4.85 6.27 2.98 0.05 "RGB(50,75,105)"
    Add-RichLabel 4.74 2.99 6.38 3.24 @(
        @{t='CFRP Span '; b=$true; sz=9.0; rgb='RGB(15,35,65)'},
        @{t='Y'; b=$true; sz=9.0; rgb='RGB(15,35,65)'},
        @{t='x,n'; i=$true; sub=$true; sz=8.0; rgb='RGB(15,35,65)'},
        @{t=' ('; sz=8.5; rgb='RGB(15,35,65)'},
        @{t='Z'; i=$true; sz=8.5; rgb='RGB(15,35,65)'},
        @{t='s,Rx'; i=$true; sub=$true; sz=7.5; rgb='RGB(15,35,65)'},
        @{t=')'; sz=8.5; rgb='RGB(15,35,65)'}
    ) 1 1 | Out-Null

    # Port headers
    Add-RichLabel 0.05 2.58 0.80 2.93 @(
        @{t="Near-End`n("; b=$true; sz=8.3; rgb='RGB(31,78,121)'},
        @{t='x'; b=$true; i=$true; sz=8.3; rgb='RGB(31,78,121)'},
        @{t='wL'; i=$true; sub=$true; sz=7.4; rgb='RGB(31,78,121)'},
        @{t=')'; b=$true; sz=8.3; rgb='RGB(31,78,121)'}
    ) 1 1 | Out-Null

    Add-RichLabel 6.36 2.58 7.11 2.93 @(
        @{t="Far-End`n("; b=$true; sz=8.3; rgb='RGB(31,78,121)'},
        @{t='x'; b=$true; i=$true; sz=8.3; rgb='RGB(31,78,121)'},
        @{t='wR'; i=$true; sub=$true; sz=7.4; rgb='RGB(31,78,121)'},
        @{t=')'; b=$true; sz=8.3; rgb='RGB(31,78,121)'}
    ) 1 1 | Out-Null

    # =========================================================================
    # 2. CONDUCTOR Y-COORDINATES & OVERHEAD CYLINDRICAL WIRES
    # =========================================================================
    $yw1 = 2.34; $yw2 = 1.96; $yg3 = 1.48; $yg2 = 0.90; $yg1 = 0.34
    $xPortL = 0.62; $xPortR = 6.54
    $xCapL  = 2.02; $xCapR  = 5.98
    $xBankL = 2.90; $xBankR = 4.26

    # Core electromagnetic decoupling callout prominently inside seam zone (above wires!)
    Add-RichLabel 2.50 2.63 4.66 2.84 @(
        @{t='L'; b=$true; sz=8.2; rgb='RGB(84,39,143)'},
        @{t='xy'; b=$true; i=$true; sub=$true; sz=7.2; rgb='RGB(84,39,143)'},
        @{t=' = 0  (coupled via KCL nodes '; b=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='V'; b=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t=')'; b=$true; sz=8.0; rgb='RGB(84,39,143)'}
    ) 1 1 "RGB(246,240,252)" "RGB(158,132,196)" | Out-Null

    Add-RichLabel 0.87 2.63 2.33 2.84 @(
        @{t='Cyl. Wires ('; b=$true; sz=8.2; rgb='RGB(165,15,21)'},
        @{t='N'; b=$true; i=$true; sz=8.2; rgb='RGB(165,15,21)'},
        @{t='w'; i=$true; sub=$true; sz=7.4; rgb='RGB(165,15,21)'},
        @{t=', '; b=$true; sz=8.2; rgb='RGB(165,15,21)'},
        @{t='r'; b=$true; i=$true; sz=8.2; rgb='RGB(165,15,21)'},
        @{t='w'; i=$true; sub=$true; sz=7.4; rgb='RGB(165,15,21)'},
        @{t=')'; b=$true; sz=8.2; rgb='RGB(165,15,21)'}
    ) 1 1 | Out-Null

    Add-RichLabel 0.88 ($yw1 + 0.04) 1.24 ($yw1 + 0.22) @(@{t='Agg.'; b=$true; sz=8.0; rgb='RGB(165,15,21)'}) 0 2 | Out-Null
    Add-RichLabel 0.88 ($yw2 + 0.04) 1.24 ($yw2 + 0.22) @(@{t='Vic.'; b=$true; sz=8.0; rgb='RGB(8,81,156)'}) 0 2 | Out-Null

    foreach ($yw in @($yw1, $yw2)) {
        Add-Line $xPortL $yw 1.24 $yw "RGB(20,20,20)" 1.1 | Out-Null
        $xsL = Add-InductorH 1.24 1.82 $yw 3 0.048 "RGB(20,20,20)" 1.05
        Add-Dot ($xsL - 0.045) ($yw + 0.062) 0.019 "RGB(0,0,0)" "RGB(0,0,0)" | Out-Null
        Add-Line 1.82 $yw 3.24 $yw "RGB(20,20,20)" 1.1 | Out-Null
        Add-InductorH 3.24 3.92 $yw 3 0.048 "RGB(20,20,20)" 1.05 | Out-Null
        Add-Line 3.92 $yw 5.16 $yw "RGB(20,20,20)" 1.1 | Out-Null
        $xsR = Add-InductorH 5.16 5.74 $yw 3 0.048 "RGB(20,20,20)" 1.05
        Add-Dot ($xsR - 0.045) ($yw + 0.062) 0.019 "RGB(0,0,0)" "RGB(0,0,0)" | Out-Null
        Add-Line 5.74 $yw $xPortR $yw "RGB(20,20,20)" 1.1 | Out-Null
    }

    foreach ($xc in @($xCapL, $xCapR)) {
        Add-CapacitorV $xc $yw2 $yw1 0.105 0.036 "RGB(20,20,20)" 0.95
        Add-CapacitorV $xc $yg3 $yw2 0.105 0.036 "RGB(20,20,20)" 0.95
        Add-Dot $xc $yw1 0.024 | Out-Null
        Add-Dot $xc $yw2 0.024 | Out-Null
        Add-Dot $xc $yg3 0.024 | Out-Null
    }

    # Longitudinal p.u.l. parameters use a roman superscript lon.
    Add-RichLabel 1.32 ($yw1 + 0.07) 1.78 ($yw1 + 0.26) @(@{t='L'; b=$true; sz=8.5}, @{t='x'; i=$true; sub=$true; sz=7.5}, @{t='lon'; sup=$true; sz=7.0}) 1 1 | Out-Null
    Add-RichLabel 2.07 1.62 2.40 1.84 @(@{t='C'; b=$true; sz=8.4}, @{t='x'; i=$true; sub=$true; sz=7.4}, @{t='lon'; sup=$true; sz=7.0}) 0 1 | Out-Null
    Add-RichLabel 2.84 ($yw1 + 0.06) 4.32 ($yw1 + 0.26) @(
        @{t='L'; b=$true; sz=8.4}, @{t='x'; i=$true; sub=$true; sz=7.4}, @{t='lon'; sup=$true; sz=7.0},
        @{t=' (unbroken wires)'; sz=8.0; rgb='RGB(50,50,50)'}
    ) 1 1 | Out-Null
    Add-RichLabel 5.24 ($yw1 + 0.07) 5.70 ($yw1 + 0.26) @(@{t='L'; b=$true; sz=8.5}, @{t='x'; i=$true; sub=$true; sz=7.5}, @{t='lon'; sup=$true; sz=7.0}) 1 1 | Out-Null
    Add-RichLabel 6.03 1.62 6.36 1.84 @(@{t='C'; b=$true; sz=8.4}, @{t='x'; i=$true; sub=$true; sz=7.4}, @{t='lon'; sup=$true; sz=7.0}) 0 1 | Out-Null

    # =========================================================================
    # 3. LONGITUDINAL COPLANAR FLAT-STRIP GROUND MTL SPANS
    # =========================================================================
    $stripMeta = @(
        @{y=$yg3; idx=0; lbl='Strip '; s='k+1'},
        @{y=$yg2; idx=1; lbl='Strip '; s='k'},
        @{y=$yg1; idx=2; lbl='Strip '; s='k-1'}
    )
    foreach ($sm in $stripMeta) {
        $yg = $sm.y
        Add-Line $xPortL $yg 0.94 $yg "RGB(31,119,180)" 1.15 | Out-Null
        Add-ResistorH 0.94 1.42 $yg 0.080 "RGB(8,48,107)" "RGB(255,255,255)" 1.0 | Out-Null
        Add-InductorH 1.42 1.92 $yg 3 0.044 "RGB(8,48,107)" 1.0 | Out-Null
        Add-Line 1.92 $yg $xBankL $yg "RGB(31,119,180)" 1.15 | Out-Null

        Add-Line $xBankR $yg 4.90 $yg "RGB(31,119,180)" 1.15 | Out-Null
        Add-ResistorH 4.90 5.38 $yg 0.080 "RGB(8,48,107)" "RGB(255,255,255)" 1.0 | Out-Null
        Add-InductorH 5.38 5.88 $yg 3 0.044 "RGB(8,48,107)" 1.0 | Out-Null
        Add-Line 5.88 $yg $xPortR $yg "RGB(31,119,180)" 1.15 | Out-Null

        Add-RichLabel 0.88 ($yg - 0.25) 1.66 ($yg - 0.06) @(
            @{t=$sm.lbl; sz=8.0; rgb='RGB(8,48,107)'},
            @{t=$sm.s; i=$true; sz=8.0; rgb='RGB(8,48,107)'}
        ) 0 1 | Out-Null

        if ($sm.idx -eq 0) {
            Add-Line $xBankL $yg 3.16 $yg "RGB(11,94,11)" 1.3 | Out-Null
            Add-ResistorH 3.16 3.58 $yg 0.088 "RGB(11,94,11)" "RGB(229,245,224)" 1.1 | Out-Null
            Add-InductorH 3.58 4.02 $yg 3 0.048 "RGB(11,94,11)" 1.1 | Out-Null
            Add-Line 4.02 $yg $xBankR $yg "RGB(11,94,11)" 1.3 | Out-Null
            Add-RichLabel 2.82 ($yg + 0.09) 4.34 ($yg + 0.31) @(
                @{t='Fastener: '; b=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='Z'; b=$true; i=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='c'; i=$true; sub=$true; sz=7.5; rgb='RGB(11,94,11)'},
                @{t=' = '; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='R'; i=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='c'; i=$true; sub=$true; sz=7.5; rgb='RGB(11,94,11)'},
                @{t=' + j'; i=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t=[char]0x03C9; i=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='L'; i=$true; sz=8.5; rgb='RGB(11,94,11)'},
                @{t='c'; i=$true; sub=$true; sz=7.5; rgb='RGB(11,94,11)'}
            ) 1 1 | Out-Null
        } else {
            Add-Line $xBankL $yg 3.24 $yg "RGB(31,119,180)" 1.1 | Out-Null
            Add-Line 3.92 $yg $xBankR $yg "RGB(31,119,180)" 1.1 | Out-Null
            Add-Line 3.30 $yg 3.86 $yg "RGB(179,0,0)" 0.9 3 | Out-Null
            Add-Dot 3.24 $yg 0.032 "RGB(179,0,0)" "RGB(255,255,255)" 1.05 | Out-Null
            Add-Dot 3.92 $yg 0.032 "RGB(179,0,0)" "RGB(255,255,255)" 1.05 | Out-Null
            Add-RichLabel 3.10 ($yg + 0.04) 4.06 ($yg + 0.22) @(
                @{t='Open Gap ('; i=$true; sz=8.0; rgb='RGB(179,0,0)'},
                @{t='g'; i=$true; sz=8.0; rgb='RGB(179,0,0)'},
                @{t=')'; i=$true; sz=8.0; rgb='RGB(179,0,0)'}
            ) 1 1 | Out-Null
        }
    }

    Add-RichLabel 0.87 ($yg3 + 0.07) 1.54 ($yg3 + 0.27) @(
        @{t='Z'; i=$true; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='s,Lx'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'},
        @{t='/'; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='w'; i=$true; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='k'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'}
    ) 1 1 | Out-Null
    Add-RichLabel 1.54 ($yg3 + 0.07) 1.88 ($yg3 + 0.27) @(@{t='L'; b=$true; sz=8.4; rgb='RGB(8,48,107)'}, @{t='x'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'}, @{t='lon'; sup=$true; sz=7.0; rgb='RGB(8,48,107)'}) 1 1 | Out-Null

    Add-RichLabel 4.84 ($yg3 + 0.07) 5.50 ($yg3 + 0.27) @(
        @{t='Z'; i=$true; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='s,Rx'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'},
        @{t='/'; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='w'; i=$true; sz=8.2; rgb='RGB(8,48,107)'},
        @{t='k'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'}
    ) 1 1 | Out-Null
    Add-RichLabel 5.50 ($yg3 + 0.07) 5.84 ($yg3 + 0.27) @(@{t='L'; b=$true; sz=8.4; rgb='RGB(8,48,107)'}, @{t='x'; i=$true; sub=$true; sz=7.2; rgb='RGB(8,48,107)'}, @{t='lon'; sup=$true; sz=7.0; rgb='RGB(8,48,107)'}) 1 1 | Out-Null

    foreach ($xc in @($xCapL, $xCapR)) {
        Add-CapacitorV $xc $yg2 $yg3 0.095 0.034 "RGB(40,40,40)" 0.9
        Add-CapacitorV $xc $yg1 $yg2 0.095 0.034 "RGB(40,40,40)" 0.9
        Add-Dot $xc $yg2 0.024 | Out-Null
        Add-Dot $xc $yg1 0.024 | Out-Null
    }

    # =========================================================================
    # 4. ORTHOGONAL TRANSVERSE COUPLING LADDERS (Z_{y,int} + jw L_y)
    # =========================================================================
    foreach ($bk in @(
        @{x=$xBankL; side=-1; lbl='x'; sub='sL'; tag=' (Al)'},
        @{x=$xBankR; side=1;  lbl='x'; sub='sR'; tag=' (CFRP)'}
    )) {
        $xm = $bk.x
        Add-Dot $xm $yg3 0.030 | Out-Null
        Add-Dot $xm $yg2 0.030 | Out-Null
        Add-Dot $xm $yg1 0.030 | Out-Null

        foreach ($seg in @(@($yg2, $yg3), @($yg1, $yg2))) {
            $ylo = $seg[0]; $yhi = $seg[1]; $ym = 0.5 * ($ylo + $yhi)
            Add-ResistorV $xm ($ym + 0.01) ($yhi - 0.02) 0.074 "RGB(27,120,55)" "RGB(229,245,224)" 1.05 | Out-Null
            Add-InductorV $xm ($ylo + 0.02) ($ym - 0.01) 3 0.034 $bk.side "RGB(27,120,55)" 1.05
            Add-Line $xm ($ym - 0.02) $xm ($ym + 0.02) "RGB(27,120,55)" 1.05 | Out-Null
            Add-Dot ($xm + $bk.side * 0.074) ($ym - 0.05) 0.018 "RGB(106,61,154)" "RGB(106,61,154)" | Out-Null
        }
        Add-RichLabel ($xm - 0.44) 0.08 ($xm + 0.44) 0.27 @(
            @{t=$bk.lbl; b=$true; i=$true; sz=8.2; rgb='RGB(140,45,4)'},
            @{t=$bk.sub; b=$true; i=$true; sub=$true; sz=7.2; rgb='RGB(140,45,4)'},
            @{t=$bk.tag; b=$true; sz=8.2; rgb='RGB(140,45,4)'}
        ) 1 1 | Out-Null
    }

    # Exact new symbol: Z_{y,int} and L_{y,pp}!
    Add-RichLabel 2.38 1.24 2.83 1.44 @(@{t='Z'; i=$true; sz=8.0; rgb='RGB(0,68,27)'}, @{t='y,int'; i=$true; sub=$true; sz=6.8; rgb='RGB(0,68,27)'}) 2 1 | Out-Null
    Add-RichLabel 2.38 0.95 2.81 1.15 @(@{t='L'; i=$true; sz=8.0; rgb='RGB(0,68,27)'}, @{t='y,pp'; i=$true; sub=$true; sz=6.8; rgb='RGB(0,68,27)'}) 2 1 | Out-Null

    Add-RichLabel 4.33 1.24 4.78 1.44 @(@{t='Z'; i=$true; sz=8.0; rgb='RGB(0,68,27)'}, @{t='y,int'; i=$true; sub=$true; sz=6.8; rgb='RGB(0,68,27)'}) 0 1 | Out-Null
    Add-RichLabel 4.35 0.95 4.78 1.15 @(@{t='L'; i=$true; sz=8.0; rgb='RGB(0,68,27)'}, @{t='y,pp'; i=$true; sub=$true; sz=6.8; rgb='RGB(0,68,27)'}) 0 1 | Out-Null

    # Purple mutual partial inductance coupling arcs
    Add-MutualArc 3.00 1.08 3.58 1.20 4.16 1.08 "RGB(106,61,154)" 1.15 1 | Out-Null
    Add-RichLabel 2.94 1.22 4.22 1.42 @(
        @{t='Antiparallel '; b=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='L'; b=$true; i=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='y,pq'; b=$true; i=$true; sub=$true; sz=7.0; rgb='RGB(84,39,143)'},
        @{t=' ('; b=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='L'; b=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='y'; b=$true; i=$true; sub=$true; sz=7.0; rgb='RGB(84,39,143)'},
        @{t=')'; b=$true; sz=8.0; rgb='RGB(84,39,143)'}
    ) 1 1 | Out-Null

    Add-MutualArc 3.00 0.54 3.58 0.64 4.16 0.54 "RGB(106,61,154)" 1.0 2 | Out-Null
    Add-RichLabel 2.96 0.66 4.20 0.85 @(
        @{t='Mutual '; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='L'; i=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='y,pq'; i=$true; sub=$true; sz=7.0; rgb='RGB(84,39,143)'},
        @{t=' ('; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='p'; i=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t=[char]0x2260; sz=8.0; rgb='RGB(84,39,143)'},
        @{t='q'; i=$true; sz=8.0; rgb='RGB(84,39,143)'},
        @{t=')'; sz=8.0; rgb='RGB(84,39,143)'}
    ) 1 1 | Out-Null

    Add-MutualArc 4.40 0.50 4.50 0.72 4.40 0.94 "RGB(106,61,154)" 0.95 2 | Out-Null
    Add-RichLabel 4.50 0.62 4.78 0.82 @(@{t='L'; b=$true; sz=8.0; rgb='RGB(84,39,143)'}, @{t='y'; b=$true; i=$true; sub=$true; sz=7.0; rgb='RGB(84,39,143)'}) 0 1 | Out-Null

    # =========================================================================
    # 5. NEAR-END & FAR-END VERTICAL TERMINATION RISERS (Y_term)
    # =========================================================================
    $xctL = 0.22
    Add-Line $xctL $yw1 0.28 $yw1 "RGB(192,32,32)" 1.05 | Out-Null
    Add-VSource 0.35 $yw1 0.066 "RGB(192,32,32)" 1.05
    Add-ResistorH 0.42 0.62 $yw1 0.068 "RGB(20,20,20)" "RGB(255,255,255)" 0.95 | Out-Null
    Add-RichLabel 0.22 ($yw1 + 0.07) 0.46 ($yw1 + 0.25) @(@{t='V'; b=$true; i=$true; sz=8.4; rgb='RGB(192,32,32)'}, @{t='s'; b=$true; i=$true; sub=$true; sz=7.2; rgb='RGB(192,32,32)'}) 1 1 | Out-Null
    Add-RichLabel 0.43 ($yw1 + 0.06) 0.70 ($yw1 + 0.24) @(@{t='R'; i=$true; sz=8.0}, @{t='L'; i=$true; sub=$true; sz=6.8}) 1 1 | Out-Null

    Add-Line $xctL $yw2 0.34 $yw2 "RGB(20,20,20)" 1.0 | Out-Null
    Add-ResistorH 0.34 0.62 $yw2 0.068 "RGB(20,20,20)" "RGB(255,255,255)" 0.95 | Out-Null
    Add-RichLabel 0.24 ($yw2 + 0.05) 0.80 ($yw2 + 0.23) @(@{t='R'; i=$true; sz=7.8}, @{t='L'; i=$true; sub=$true; sz=6.6}, @{t=',L'; i=$true; sz=7.8}, @{t='arm'; sub=$true; sz=6.6}) 1 1 | Out-Null

    Add-Line $xctL 1.38 $xctL $yw1 "RGB(20,20,20)" 1.05 | Out-Null
    Add-Dot $xctL (0.5*($yw1+$yw2)) 0.025 | Out-Null
    Add-RichLabel 0.04 (0.5*($yw1+$yw2)-0.10) 0.20 (0.5*($yw1+$yw2)+0.10) @(@{t='N'; b=$true; i=$true; sz=8.4}) 1 1 | Out-Null
    Add-InductorV $xctL $yg2 1.38 3 0.036 1 "RGB(20,20,20)" 1.0
    Add-Line $xctL $yg2 $xPortL $yg2 "RGB(31,119,180)" 1.1 | Out-Null
    Add-Dot $xPortL $yg2 0.026 | Out-Null
    Add-RichLabel 0.28 1.02 0.68 1.24 @(@{t='L'; i=$true; sz=8.2}, @{t='gnd'; sub=$true; sz=7.0}) 0 1 | Out-Null
    Add-Line $xPortL $yg1 $xPortL $yg3 "RGB(27,120,55)" 0.9 3 | Out-Null
    Add-RichLabel 0.10 0.44 0.64 0.66 @(@{t='Y'; b=$true; sz=8.6; rgb='RGB(31,78,121)'}, @{t='term'; sub=$true; sz=7.2; rgb='RGB(31,78,121)'}) 1 1 | Out-Null

    $xctR = 6.94
    Add-ResistorH $xPortR 6.82 $yw1 0.068 "RGB(20,20,20)" "RGB(255,255,255)" 0.95 | Out-Null
    Add-Line 6.82 $yw1 $xctR $yw1 "RGB(20,20,20)" 1.0 | Out-Null
    Add-ResistorH $xPortR 6.82 $yw2 0.068 "RGB(20,20,20)" "RGB(255,255,255)" 0.95 | Out-Null
    Add-Line 6.82 $yw2 $xctR $yw2 "RGB(20,20,20)" 1.0 | Out-Null
    Add-RichLabel 6.36 ($yw1 + 0.06) 6.94 ($yw1 + 0.24) @(@{t='R'; i=$true; sz=7.8}, @{t='L'; i=$true; sub=$true; sz=6.6}, @{t=',L'; i=$true; sz=7.8}, @{t='arm'; sub=$true; sz=6.6}) 1 1 | Out-Null
    Add-Line $xctR 1.38 $xctR $yw1 "RGB(20,20,20)" 1.05 | Out-Null
    Add-Dot $xctR (0.5*($yw1+$yw2)) 0.025 | Out-Null
    Add-RichLabel 6.96 (0.5*($yw1+$yw2)-0.10) 7.12 (0.5*($yw1+$yw2)+0.10) @(@{t='N'; b=$true; i=$true; sz=8.4}) 1 1 | Out-Null
    Add-InductorV $xctR $yg2 1.38 3 0.036 -1 "RGB(20,20,20)" 1.0
    Add-Line $xPortR $yg2 $xctR $yg2 "RGB(31,119,180)" 1.1 | Out-Null
    Add-Dot $xPortR $yg2 0.026 | Out-Null
    Add-RichLabel 6.48 1.02 6.88 1.24 @(@{t='L'; i=$true; sz=8.2}, @{t='gnd'; sub=$true; sz=7.0}) 2 1 | Out-Null
    Add-Line $xPortR $yg1 $xPortR $yg3 "RGB(27,120,55)" 0.9 3 | Out-Null
    Add-RichLabel 6.52 0.44 7.06 0.66 @(@{t='Y'; b=$true; sz=8.6; rgb='RGB(31,78,121)'}, @{t='term'; sub=$true; sz=7.2; rgb='RGB(31,78,121)'}) 1 1 | Out-Null

    $doc.SaveAs($vsdxPath)
    $doc.ExportAsFixedFormat(1, $pdfPath, 1, 0)
    $doc.Close()
    Write-Output "VISIO_FIG2_SUCCESS: $vsdxPath"
} finally {
    try { $app.Quit() } catch {}
}
