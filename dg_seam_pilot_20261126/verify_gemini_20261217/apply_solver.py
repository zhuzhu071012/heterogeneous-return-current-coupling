from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
def read(n): return (D/'backup'/n).read_text(encoding='utf-8-sig')
def write(n,s):
 compile(s,n,'exec')
 (C/n).write_text(s,encoding='utf-8')
n='recompute_all_unified_sk3.py'
s=read(n).replace("mode_trans='full', shared_Ly=None):","mode_trans='full', shared_Ly=None, *, unclipped=False):",1)
s=s.replace('        self.mode_trans = mode_trans','''        self.mode_trans = mode_trans
        self.unclipped = unclipped
        self._unbroken = None
        self._n_sub_half = n_sub_half
        if unclipped and shared_Ly is not None:
            raise ValueError("Cannot reuse a clipped inductance matrix on a continuous plate")''',1)
s=s.replace('or m == self.idx_seam_R) else','or (not unclipped and m == self.idx_seam_R)) else',1).replace('or m == self.idx_seam_L) else','or (not unclipped and m == self.idx_seam_L)) else',1)
s=s.replace('extract_currents=False, check_algebraic=False):','''extract_currents=False, check_algebraic=False, *, end_ties=None, clip_virtual=False):
        """Continuous plates tile the full length. clip_virtual is only for the legacy sensitivity test.
        end_ties=None preserves each baseline. Override it to hold the end network fixed.
        """
        if self.unclipped and (seam_type != 'continuous' or clip_virtual):
            raise ValueError("Unclipped geometry requires a continuous sheet")
        if seam_type == 'continuous' and not self.unclipped and not clip_virtual and self.mode_trans != 'none':
            if self._unbroken is None:
                self._unbroken = UnifiedSingleSeamModel(strip_edges=self.strip_edges,
                    n_sub_half=self._n_sub_half, wire_h=self.wire_h,
                    mode_trans=self.mode_trans, unclipped=True)
            return self._unbroken.solve(seam_type, f_Hz, sig_L_xy, sig_R_xy, sig_B, R_load,
                Zc_extra_per_fastener, extract_currents, check_algebraic, end_ties=end_ties)
        if end_ties is None:
            end_ties = self.mode_trans == 'none' ''',1)
s=s.replace('        else:\n            Rg = 0.001','        if end_ties:\n            Rg = 0.001',1)
assert 'if end_ties:' in s and s.count('not unclipped and m')==2
write(n,s)
n='run_rigorous_revision_audits.py'
s=read(n)
s=s[:s.index('    m_unbroken = rec.')]+'''    m_unbroken = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, mode_trans='full', unclipped=True)
    assert np.isclose(m_unbroken.dx_eff.sum(), 0.240)
    assert np.isclose(m_vsplit.dx_eff.sum(), 0.238)
'''+s[s.index('    cont_red = {}'):]
s=s.replace("m_vsplit.solve('continuous', f,", "m_vsplit.solve('continuous', f, clip_virtual=True,")
write(n,s)
n='run_peec_topdown_and_harmonics.py'
s=read(n).replace('plate-plate P_3D entries','plate-plate C_3D couplings with diagonal compensation').replace('(directly isolating C_gap!)','(all opposite-bank pairs, including remote cells)').replace('        C_gap_cut = self.C_3D.copy()','        self.cross_plate_mask = is_cross_plate\n        C_gap_cut = self.C_3D.copy()')
write(n,s)
