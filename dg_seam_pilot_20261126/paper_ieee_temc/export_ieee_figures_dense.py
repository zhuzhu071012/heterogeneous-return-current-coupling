"""Compute exact 158-point FEKO benchmark error metrics and re-export IEEE T-EMC vector PDFs
(Figs. 2, 4, 5, 6, 7) with smooth continuous TC-DG-MTL curves and dense FEKO M1 reference dots.
"""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'font.size': 8.5,
    'axes.titlesize': 9.0,
    'axes.labelsize': 8.5,
    'legend.fontsize': 7.4,
    'xtick.labelsize': 7.8,
    'ytick.labelsize': 7.8,
    'axes.linewidth': 0.75,
})


def load_csv(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


def err(a, b):
    return 20.0 * np.log10(abs(a / b)), float(np.angle(a / b, deg=True))


def load_all_feko():
    feko = {}
    feko_m2 = {}
    for r in load_csv('feko_seam_responses.csv'):
        cname = f'{r["kind"]}_{r["seam"]}'
        key = (cname, r['mode'], round(float(r['f_Hz']), 1))
        if r['level'] == 'M1':
            feko[key] = r
        else:
            feko_m2[key] = r
    for r in load_csv('feko_holdout_responses.csv'):
        key = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        feko[key] = r
    for r in load_csv('feko_e6_responses.csv'):
        key = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        feko[key] = r
    for r in load_csv('feko_dense_responses.csv'):
        key = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        feko[key] = r
    n_m1_solves = len({(c, f) for c, _, f in feko})
    n_m2_solves = len({(c, f) for c, _, f in feko_m2})
    print(f'UNIFIED FEKO DATABASE: {n_m1_solves} unique M1 solves + {n_m2_solves} M2 solves = {n_m1_solves + n_m2_solves} total FEKO solves')
    return feko, feko_m2


def main():
    feko, feko_m2 = load_all_feko()

    # Load dense DG tables
    dg_fig2 = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in load_csv('dg_dense_fig2_responses.csv')}
    dg_hold = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in load_csv('dg_dense_holdout_responses.csv')}
    dg_e6_curve = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in load_csv('dg_e6_responses.csv')}
    dg_e6_exact = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in load_csv('dg_dense_e6_exact_responses.csv')}
    # Merge exact points into curve dict so every FEKO frequency exists cleanly
    dg_e6_all = dict(dg_e6_curve)
    dg_e6_all.update(dg_e6_exact)

    metrics = {}

    # ==========================================================================
    # 1. DENSE E4 BLIND HOLDOUT METRICS (60 unseen FEKO solves across 7 cases!)
    # ==========================================================================
    hold_cases = ['AC_edge2_Rc50m', 'AC_edge2_Rc500m', 'AC_asym3', 'AC_edge2_h8mm',
                  'AC_edge2_R200', 'AC_edge2_sig2k', 'AC_edge2_sig40k']
    hold_rows = []
    print('\n=== DENSIFIED E4 BLIND HOLDOUTS (All 7 Unseen Cases, 0.3-300 MHz) ===')
    for c in hold_cases:
        f_list = sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM')
        for mode in ('CM', 'DM'):
            sfx = '_c' if mode == 'CM' else '_d'
            for f in f_list:
                rf = feko[(c, mode, f)]
                rt = dg_hold[('TC_DG_MTL', c, mode, f)]
                rl = dg_hold[('Legacy_DG', c, mode, f)]
                tn, tnp = err(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                tf, tfp = err(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                ln, _ = err(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                lf, _ = err(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                hold_rows.append(dict(case=c, mode=mode, f_Hz=f, leg_NEXT=ln, leg_FEXT=lf,
                                      tc_NEXT=tn, tc_FEXT=tf, tc_Ndeg=tnp, tc_Fdeg=tfp))
        sub_cm = [r for r in hold_rows if r['case'] == c and r['mode'] == 'CM']
        sub_dm = [r for r in hold_rows if r['case'] == c and r['mode'] == 'DM']
        cm_mean = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in sub_cm])
        cm_max = max(max(abs(r['tc_NEXT']), abs(r['tc_FEXT'])) for r in sub_cm)
        dm_mean = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in sub_dm])
        dm_max = max(max(abs(r['tc_NEXT']), abs(r['tc_FEXT'])) for r in sub_dm)
        leg_max = max(max(abs(r['leg_NEXT']), abs(r['leg_FEXT'])) for r in sub_cm)
        print(f'  {c:16s} ({len(f_list)} pts) | Legacy CM max={leg_max:5.2f} dB | TC CM mean/max={cm_mean:4.2f}/{cm_max:4.2f} dB | TC DM mean/max={dm_mean:4.2f}/{dm_max:4.2f} dB')
        metrics['holdout_' + c] = dict(n_pts=len(f_list), leg_cm_max=round(float(leg_max), 2),
                                       tc_cm_mean=round(float(cm_mean), 2), tc_cm_max=round(float(cm_max), 2),
                                       tc_dm_mean=round(float(dm_mean), 2), tc_dm_max=round(float(dm_max), 2))

    for mode in ('CM', 'DM'):
        sub = [r for r in hold_rows if r['mode'] == mode]
        l_mn = np.mean([abs(r['leg_NEXT']) for r in sub])
        l_mf = np.mean([abs(r['leg_FEXT']) for r in sub])
        l_mx = max(max(abs(r['leg_NEXT']), abs(r['leg_FEXT'])) for r in sub)
        t_mn = np.mean([abs(r['tc_NEXT']) for r in sub])
        t_mf = np.mean([abs(r['tc_FEXT']) for r in sub])
        t_mx = max(max(abs(r['tc_NEXT']), abs(r['tc_FEXT'])) for r in sub)
        t_mp = np.mean([0.5 * (abs(r['tc_Ndeg']) + abs(r['tc_Fdeg'])) for r in sub])
        print(f'  AGGREGATE {mode} ({len(sub)} pts): Legacy={l_mn:.2f}/{l_mf:.2f} (max {l_mx:.2f}) | TC-DG={t_mn:.2f}/{t_mf:.2f} (max {t_mx:.2f}, phase {t_mp:.1f} deg)')
        metrics['holdout_ALL_' + mode] = dict(n_pts=len(sub), leg_N=round(float(l_mn), 2), leg_F=round(float(l_mf), 2),
                                              leg_max=round(float(l_mx), 2), tc_N=round(float(t_mn), 2),
                                              tc_F=round(float(t_mf), 2), tc_max=round(float(t_mx), 2), tc_deg=round(float(t_mp), 1))

    # ==========================================================================
    # 2. DENSE E6 BROADBAND & MULTI-SEAM METRICS (60 FEKO solves: 4 x 15 pts!)
    # ==========================================================================
    e6_cases = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
    e6_rows = []
    print('\n=== DENSIFIED E6 BROADBAND & MULTI-SEAM (4 Topologies x 15 pts = 60 FEKO pts, 0.3-500 MHz) ===')
    for c in e6_cases:
        f_list = sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM')
        for mode in ('CM', 'DM'):
            sfx = '_c' if mode == 'CM' else '_d'
            for f in f_list:
                rf = feko[(c, mode, f)]
                rt = dg_e6_all[('TC_DG_MTL', c, mode, f)]
                rl = dg_e6_all[('Legacy_DG', c, mode, f)]
                tn, tnp = err(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                tf, tfp = err(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                ln, _ = err(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                lf, _ = err(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                e6_rows.append(dict(case=c, mode=mode, f_Hz=f, leg_NEXT=ln, leg_FEXT=lf,
                                    tc_NEXT=tn, tc_FEXT=tf, tc_Ndeg=tnp, tc_Fdeg=tfp))
        s300 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM' and r['f_Hz'] <= 300.1e6]
        s500 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM']
        e300 = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in s300])
        e500 = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in s500])
        print(f'  {c:20s} ({len(f_list)} pts) | CM mean <=300MHz={e300:.2f} dB, <=500MHz={e500:.2f} dB')

    for btag, fmax in [('le300', 300.1e6), ('le500', 500.1e6)]:
        for grp, clist in [('All4', e6_cases), ('New3', e6_cases[1:])]:
            for mode in ('CM', 'DM'):
                sub = [r for r in e6_rows if r['mode'] == mode and r['case'] in clist and r['f_Hz'] <= fmax]
                l_mn = np.mean([abs(r['leg_NEXT']) for r in sub])
                l_mf = np.mean([abs(r['leg_FEXT']) for r in sub])
                l_mx = max(max(abs(r['leg_NEXT']), abs(r['leg_FEXT'])) for r in sub)
                t_mn = np.mean([abs(r['tc_NEXT']) for r in sub])
                t_mf = np.mean([abs(r['tc_FEXT']) for r in sub])
                t_mx = max(max(abs(r['tc_NEXT']), abs(r['tc_FEXT'])) for r in sub)
                t_mp = np.mean([0.5 * (abs(r['tc_Ndeg']) + abs(r['tc_Fdeg'])) for r in sub])
                print(f'  E6 {btag} {grp:4s} {mode} ({len(sub):2d} pts) | Legacy={l_mn:5.2f}/{l_mf:5.2f} (max {l_mx:5.2f}) | TC-DG={t_mn:4.2f}/{t_mf:4.2f} (max {t_mx:4.2f}, phase {t_mp:4.1f} deg)')
                metrics[f'e6_{btag}_{grp}_{mode}'] = dict(
                    n_pts=len(sub), leg_N=round(float(l_mn), 2), leg_F=round(float(l_mf), 2), leg_max=round(float(l_mx), 2),
                    tc_N=round(float(t_mn), 2), tc_F=round(float(t_mf), 2), tc_max=round(float(t_mx), 2), tc_deg=round(float(t_mp), 1)
                )

    # ==========================================================================
    # 3. DENSE FIG 2 ABLATION METRICS (AC_edge2 & AC_center1, 1-300 MHz, 10 pts each)
    # ==========================================================================
    print('\n=== DENSIFIED FIG 2 ABLATION (AC_edge2 & AC_center1, 1-300 MHz, 10 FEKO pts each) ===')
    for mode in ('CM', 'DM'):
        sfx = '_c' if mode == 'CM' else '_d'
        for mname in ('Legacy_DG', 'TC_DG_noLy', 'TC_DG_MTL'):
            errs_n, errs_f, errs_p = [], [], []
            for c in ('AC_edge2', 'AC_center1'):
                fl = sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6)
                for f in fl:
                    rf = feko[(c, mode, f)]
                    rm = dg_fig2[(mname, c, mode, f)]
                    dn, pn = err(z(rm, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                    df, pf = err(z(rm, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                    errs_n.append(abs(dn)); errs_f.append(abs(df)); errs_p.append(0.5 * (abs(pn) + abs(pf)))
            print(f'  Fig2 {mode} {mname:10s} ({len(errs_n)} pts): mean={np.mean(errs_n):.2f}/{np.mean(errs_f):.2f} dB, max={max(max(errs_n), max(errs_f)):.2f} dB, phase={np.mean(errs_p):.1f} deg')
            metrics[f'fig2_{mode}_{mname}'] = dict(n_pts=len(errs_n), mean_N=round(float(np.mean(errs_n)), 2),
                                                   mean_F=round(float(np.mean(errs_f)), 2),
                                                   max_dB=round(float(max(max(errs_n), max(errs_f))), 2),
                                                   phase=round(float(np.mean(errs_p)), 1))

    (ROOT / 'dense_158pt_metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')

    # ==========================================================================
    # FIGURE 2 (DENSE): Smooth curves + 10 FEKO M1 dots + M2 squares (1-300 MHz)
    # ==========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.9), sharex=True)
    panels = [
        (axes[0, 0], 'AC_edge2',   'CM', 'NEXT_c', '(a) AC_edge2: CM NEXT'),
        (axes[0, 1], 'AC_center1', 'CM', 'NEXT_c', '(b) AC_center1: CM NEXT'),
        (axes[1, 0], 'AC_edge2',   'DM', 'NEXT_d', '(c) AC_edge2: DM NEXT'),
        (axes[1, 1], 'AC_center1', 'DM', 'NEXT_d', '(d) AC_center1: DM NEXT'),
    ]
    for ax, c, mode, key, title in panels:
        f_dg = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == mode and k[3] >= 1e6 - 1))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6))
        f_fc = np.array(sorted(k[2] for k in feko if k[0] == 'AC_continuous' and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6))

        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_MTL', 'AC_continuous', mode, f)], key)) for f in f_dg],
                    'k:', lw=1.0, alpha=0.65, label='Continuous ref (TC-DG / FEKO)')
        ax.semilogx(f_fc / 1e6, [dB(z(feko[('AC_continuous', mode, f)], key)) for f in f_fc],
                    'k.', ms=4.0, alpha=0.65, ls='none')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('Legacy_DG', c, mode, f)], key)) for f in f_dg],
                    'r--', lw=1.35, label='Legacy DG (no transv.)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_noLy', c, mode, f)], key)) for f in f_dg],
                    'm-.', lw=1.35, label='TC-DG w/o $\\mathbf{L}_y$ (ablation)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_MTL', c, mode, f)], key)) for f in f_dg],
                    color='#1b9e77', lw=1.8, label='TC-DG-MTL (full, zero fit)')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, mode, f)], key)) for f in f_fk],
                    'ko', ms=4.4, mfc='white', mew=1.25, ls='none', zorder=6, label='FEKO M1 (10 pts, 7.1k unks)')
        if c == 'AC_edge2':
            ax.semilogx([10, 100], [dB(z(feko_m2[('AC_edge2', mode, f)], key)) for f in (10e6, 100e6)],
                        'ks', ms=6.8, mfc='none', mew=1.2, ls='none', zorder=7, label='FEKO M2 (20.9k unks)')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
        ax.set_ylabel('|NEXT| (dB)')
        ax.set_xlim(0.85, 340)

    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=True, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(OUT / 'fig2_seam_ablation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIGURE 4 (DENSE): 7 Blind Holdouts (smooth curves + 8-9 FEKO dots each!)
    # ==========================================================================
    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.45), constrained_layout=True)
    h_panels = [
        (axes[0, 0], 'AC_edge2_Rc50m',  '(a) $R_c = 50\\,\\mathrm{m}\\Omega$ (9 pts)'),
        (axes[0, 1], 'AC_edge2_Rc500m', '(b) $R_c = 500\\,\\mathrm{m}\\Omega$ (9 pts)'),
        (axes[0, 2], 'AC_asym3',        '(c) 3 Asym. Fasteners (8 pts)'),
        (axes[1, 0], 'AC_edge2_h8mm',   '(d) Wire Height $h=8$ mm (8 pts)'),
        (axes[1, 1], 'AC_edge2_R200',   '(e) Load $R_L = 200\\,\\Omega$ (8 pts)'),
    ]
    for ax, c, title in h_panels:
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
        fmin = f_fk[0]
        f_dg = np.array(sorted(k[3] for k in dg_hold if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= fmin - 1))
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg], 'r--', lw=1.25, label='Legacy DG')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#1b9e77', lw=1.7, label='TC-DG-MTL')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk], 'ko', ms=4.2, mfc='white', mew=1.2, ls='none', zorder=6, label='FEKO M1')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
    axes[0, 0].legend(loc='lower right', fontsize=6.4)
    axes[0, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')

    ax = axes[1, 2]
    short_lbl = ['Rc50m', 'Rc500m', 'asym3', 'h=8', 'R=200', '2k', '40k']
    x = np.arange(len(hold_cases)); w = 0.36
    leg_e = [np.mean([abs(r['leg_NEXT']) for r in hold_rows if r['case'] == c and r['mode'] == 'CM']) for c in hold_cases]
    tc_e = [np.mean([abs(r['tc_NEXT']) for r in hold_rows if r['case'] == c and r['mode'] == 'CM']) for c in hold_cases]
    ax.bar(x - w/2, leg_e, width=w, color='#d62728', label='Legacy DG')
    ax.bar(x + w/2, tc_e, width=w, color='#1b9e77', label='TC-DG-MTL')
    ax.set_xticks(x); ax.set_xticklabels(short_lbl, rotation=32, ha='right', fontsize=6.8)
    ax.set_title('(f) Mean |Error| (60 pts)', fontweight='bold')
    ax.set_ylabel('Mean |Err| (dB)')
    ax.set_ylim(0, 17.5)
    ax.grid(True, axis='y', ls='--', alpha=0.3)
    ax.legend(fontsize=6.4, loc='upper right')
    fig.savefig(OUT / 'fig4_holdout_validation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIGURE 5 (DENSE): Anisotropy & Zc with 9 FEKO dots per curve (0.3-300 MHz)
    # ==========================================================================
    aniso = load_csv('dg_anisotropy_zc_sweep.csv')
    f_dense = sorted({float(r['f_Hz']) for r in aniso})
    fd_MHz = [f / 1e6 for f in f_dense]
    def gan(lbl, mode, f):
        return [r for r in aniso if r['label'] == lbl and r['mode'] == mode and float(r['f_Hz']) == f][0]

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.95), constrained_layout=True)
    ax = axes[0]
    for lbl, sty, name in [
        ('Iso_2k',    'b--', 'Iso 2 kS/m (lower)'),
        ('UD_90deg',  'c-',  'UD-90$^\\circ$ ($\\sigma_x$=2k, $\\sigma_y$=40k)'),
        ('Iso_16p5k', 'k-',  'Iso 16.5 kS/m (base)'),
        ('UD_0deg',   'r-',  'UD-0$^\\circ$ ($\\sigma_x$=40k, $\\sigma_y$=2k)'),
        ('Iso_40k',   'g--', 'Iso 40 kS/m (upper)'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.45, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2_sig2k',  'bo', 'FEKO 2k/16.5k/40k (9 pts)'),
        ('AC_edge2',        'ko', None),
        ('AC_edge2_sig40k', 'gs', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [dB(z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=4.2, mfc='none', mew=1.15, ls='none', label=lbl_m)
    ax.annotate('Crossover\n(~6 MHz)', xy=(6.0, -42.5), xytext=(0.75, -32.0), fontsize=6.8,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.2))
    ax.set(title='(a) 20:1 Anisotropic CFRP Ply Orientation', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
    ax.legend(fontsize=6.1, loc='lower right')

    ax = axes[1]
    for lbl, sty, name in [
        ('Rc_0mOhm',    'k-',  'Ideal Al ($R_c\\approx 0$)'),
        ('Rc_50mOhm',   'b-',  '$R_c = 50\\,\\mathrm{m}\\Omega$'),
        ('Rc_500mOhm',  'r-',  '$R_c = 500\\,\\mathrm{m}\\Omega$'),
        ('Zc_500m_2nH', 'm--', '$500\\,\\mathrm{m}\\Omega + j\\omega(2\\,\\mathrm{nH})$'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.5, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2',        'ko', 'FEKO M1 (0, 50, 500 m$\\Omega$, 9 pts)'),
        ('AC_edge2_Rc50m',  'bs', None),
        ('AC_edge2_Rc500m', 'r^', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [dB(z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=4.2, mfc='none', mew=1.15, ls='none', label=lbl_m)
    ax.set(title='(b) Fastener Contact Impedance $Z_c = R_c + j\\omega L_c$', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
    ax.legend(fontsize=6.2, loc='lower right')
    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIGURE 6 (DENSE): E6 Broadband CM with 15 FEKO dots per panel (60 total!)
    # ==========================================================================
    titles = {
        'AC_edge2': '(a) Centered Seam ($x=120$ mm, edge2)',
        'AC_shift70_edge2': '(b) Shifted Seam ($x=70$ mm, edge2)',
        'ACA_double_edge2': '(c) Double Seam ($x=80,160$ mm, Al–CFRP–Al)',
        'ACA_double_stagger': '(d) Staggered Double (edge2 + center1)',
    }
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.95), sharex=True, sharey=True)
    for ax, c in zip(axes.ravel(), e6_cases):
        f_dg = np.array(sorted(k[3] for k in dg_e6_all if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#1f77b4', lw=1.6, label='TC-DG-MTL NEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('TC_DG_MTL', c, 'CM', f)], 'FEXT_c')) for f in f_dg], color='#d62728', lw=1.45, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#7f7f7f', lw=1.1, ls=':', label='Legacy DG NEXT')
        ax.scatter(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk], color='#1f77b4', edgecolor='black', s=21, lw=0.55, zorder=5, marker='o', label='FEKO M1 NEXT (15 pts)')
        ax.scatter(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'FEXT_c')) for f in f_fk], color='#d62728', edgecolor='black', s=23, lw=0.55, zorder=5, marker='^', label='FEKO M1 FEXT (15 pts)')
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)
        if c == 'AC_edge2':
            ax.text(370, -15.5, '$L>\\lambda/4$', fontsize=6.4, ha='center', va='top', color='#7f6000')
        sub300 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM' and r['f_Hz'] <= 300.1e6]
        sub500 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM']
        e300 = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in sub300])
        e500 = np.mean([0.5 * (abs(r['tc_NEXT']) + abs(r['tc_FEXT'])) for r in sub500])
        ax.text(0.03, 0.94, f'$\\leq 300$ MHz: {e300:.2f} dB\n$\\leq 500$ MHz: {e500:.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.7,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#bbbbbb', alpha=0.92))
        ax.set_title(titles[c], fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
        ax.set_xlim(0.1, 550); ax.set_ylim(-82, -10)
    axes[0, 0].legend(loc='lower left', fontsize=6.0, ncol=2, framealpha=0.92)
    axes[1, 0].set_xlabel('Frequency (MHz)'); axes[1, 1].set_xlabel('Frequency (MHz)')
    axes[0, 0].set_ylabel('CM Crosstalk (dB)'); axes[1, 0].set_ylabel('CM Crosstalk (dB)')
    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / 'fig6_e6_broadband_multiseam.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIGURE 7 (DENSE): E6 Multi-Seam Currents + 15-pt Broadband DM Validation
    # ==========================================================================
    cmap_data = np.load(ROOT / 'dg_e6_current_maps.npz')
    fig2, axes2 = plt.subplots(2, 2, figsize=(7.16, 4.95))
    cur_specs = [
        (axes2[0, 0], 'AC_shift70_edge2', '(a) Shifted Seam ($x=70$ mm) @ 100 MHz',
         [(69, 71, [(-42.5, -37.5), (37.5, 42.5)])]),
        (axes2[0, 1], 'ACA_double_stagger', '(b) Staggered Double ($80,160$ mm) @ 100 MHz',
         [(79, 81, [(-42.5, -37.5), (37.5, 42.5)]), (159, 161, [(-2.5, 2.5)])]),
    ]
    for ax, tag, title, seam_draw in cur_specs:
        x_mid = cmap_data[tag + '_x_mid'] * 1e3
        x_nodes = cmap_data[tag + '_x_nodes'] * 1e3
        sy = cmap_data[tag + '_strip_y'] * 1e3
        Jx = cmap_data[tag + '_Jx']
        Jy_nodes = cmap_data[tag + '_Jy_nodes']
        Jy_at_y = np.zeros((len(x_nodes), len(sy)), dtype=complex)
        Jy_at_y[:, 0] = Jy_nodes[:, 0]; Jy_at_y[:, -1] = Jy_nodes[:, -1]
        Jy_at_y[:, 1:-1] = 0.5 * (Jy_nodes[:, :-1] + Jy_nodes[:, 1:])
        Jy_mid = 0.5 * (Jy_at_y[:-1, :] + Jy_at_y[1:, :])
        for xL, xR, _ in seam_draw:
            Jy_mid[(x_mid > xL) & (x_mid < xR), :] = 0.0
        Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
        vmax = np.percentile(Jmag, 99.5)
        vmin = max(vmax * 1e-3, 1e-4)
        X, Y = np.meshgrid(x_mid, sy, indexing='ij')
        pc = ax.pcolormesh(X, Y, np.maximum(Jmag, vmin), norm=LogNorm(vmin=vmin, vmax=vmax),
                           cmap='inferno', shading='nearest', rasterized=True)
        cbar = fig2.colorbar(pc, ax=ax, pad=0.02)
        cbar.set_label('$|\\mathbf{J}_s|$ (A/m)', fontsize=7.5)
        ref_phase = np.angle(Jx[len(x_mid)//4, np.argmin(np.abs(sy + 10.0))])
        ux = np.real(Jx * np.exp(-1j * ref_phase))
        uy = np.real(Jy_mid * np.exp(-1j * ref_phase))
        unorm = np.hypot(ux, uy) + 1e-12
        ix = np.linspace(0, len(x_mid) - 1, 18, dtype=int)
        iy = np.arange(1, len(sy), 3)
        XX, YY = np.meshgrid(x_mid[ix], sy[iy], indexing='ij')
        J_sub = np.maximum(Jmag[np.ix_(ix, iy)], vmin)
        scale_mag = np.clip(np.log10(J_sub / vmin) / np.log10(vmax / vmin), 0.15, 1.0)
        ax.quiver(XX, YY, (ux[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag,
                  (uy[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag,
                  color='cyan', alpha=0.88, scale=22, width=0.0048)
        for xL, xR, bridges in seam_draw:
            ax.axvspan(xL, xR, color='white', alpha=0.85, zorder=4)
            for lo, hi in bridges:
                ax.fill_between([xL, xR], lo, hi, color='#00e676', alpha=0.95, zorder=5)
        ax.plot([20, 220], [-10, -10], color='#00ff00', ls='--', lw=1.0, zorder=6)
        ax.plot([20, 220], [10, 10], color='white', ls=':', lw=1.0, zorder=6)
        ax.set(title=title, xlabel='$x$ (mm)', ylabel='$y$ (mm)', xlim=(0, 240), ylim=(-60, 60))
        ax.set_title(title, fontweight='bold')

    dm_specs = [
        (axes2[1, 0], 'AC_shift70_edge2', '(c) Shifted Seam DM (0.1–500 MHz)'),
        (axes2[1, 1], 'ACA_double_edge2', '(d) Double Seam DM (0.1–500 MHz)'),
    ]
    for ax, c, title in dm_specs:
        f_dg = np.array(sorted(k[3] for k in dg_e6_all if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'DM'))
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg], color='#1f77b4', lw=1.6, label='TC-DG NEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('TC_DG_MTL', c, 'DM', f)], 'FEXT_d')) for f in f_dg], color='#d62728', lw=1.45, ls='--', label='TC-DG FEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6_all[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg], color='#7f7f7f', lw=1.1, ls=':', label='Legacy NEXT')
        ax.scatter(f_fk / 1e6, [dB(z(feko[(c, 'DM', f)], 'NEXT_d')) for f in f_fk], color='#1f77b4', edgecolor='black', s=21, lw=0.55, zorder=5, marker='o', label='FEKO NEXT (15 pts)')
        ax.scatter(f_fk / 1e6, [dB(z(feko[(c, 'DM', f)], 'FEXT_d')) for f in f_fk], color='#d62728', edgecolor='black', s=23, lw=0.55, zorder=5, marker='^', label='FEKO FEXT (15 pts)')
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)
        sub500 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'DM']
        en = np.mean([abs(r['tc_NEXT']) for r in sub500])
        ef = np.mean([abs(r['tc_FEXT']) for r in sub500])
        ax.text(0.03, 0.94, f'Mean |NEXT|: {en:.2f} dB\nMean |FEXT|: {ef:.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.7,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#bbbbbb', alpha=0.92))
        ax.set(title=title, xlabel='Frequency (MHz)', ylabel='DM Crosstalk (dB)', xlim=(0.1, 550), ylim=(-120, -25))
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
    axes2[1, 0].legend(loc='lower right', fontsize=6.0, ncol=2, framealpha=0.92)
    fig2.tight_layout(pad=0.6)
    fig2.savefig(OUT / 'fig7_e6_currents_dm.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig2)
    print('\nRE-EXPORTED DENSE VECTOR PDFS: fig2, fig4, fig5, fig6, fig7')


if __name__ == '__main__':
    main()
