"""Audit & Plot Engineering Application (Option A):
HV Power Bus (r=1.5 mm, h=6 mm, 50/10 Ohm) -> CAN Signal Pair (r=0.4 mm, h=4 mm, 60/60 Ohm)
across a 4-fastener 1.5-mm Al-CFRP bulkhead (Rc = 50 mOhm): Healthy 4-bolt vs. Faulted Open Bolt.

Verifies BOTH:
  1. Broadband frequency-domain accuracy (0.15 - 300 MHz, 31 exact FEKO MoM frequencies per case);
  2. Exact harmonic-by-harmonic time-domain 800-V SiC PWM transient waveform (f0=2.5 MHz, 25 odd
     harmonics 2.5..122.5 MHz, tr=15 ns, V_CM=400 V step) — ZERO frequency interpolation error!
Exports figures/fig10p_power_app.pdf (1x2 crisp IEEE two-column vector figure).
"""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

CAMP = Path(__file__).resolve().parent
PAPER = CAMP.parent / 'paper_ieee_temc'
OUT = PAPER / 'figures'


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def zc(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def synthesize_pwm_waveform(t_s, f_harm, H_harm, V_step_cm=400.0, T0=400e-9, tr=15e-9, t0=25e-9):
    """Exact Fourier synthesis of 50%-duty trapezoidal PWM switching transient (e^{+j w t} convention)."""
    A = 0.5 * V_step_cm
    f0 = 1.0 / T0
    v = np.zeros_like(t_s, dtype=float)
    v_src = np.zeros_like(t_s, dtype=float)
    for f, H in zip(f_harm, H_harm):
        k = int(round(f / f0))
        Ck = (-1j * (4.0 * A / (np.pi * k)) * np.sinc(k * tr / T0)) * np.exp(-1j * 2.0 * np.pi * f * t0)
        phasor = np.exp(1j * 2.0 * np.pi * f * t_s)
        v_src += np.real(Ck * phasor)
        v += np.real((H * Ck) * phasor)
    return v_src, v


def main():
    feko = {(r['case'], round(float(r['f_Hz']), 1)): r
            for r in csv.DictReader((CAMP / 'feko_1p5mm_power_app.csv').open())}
    dg = {(r['method'], r['case'], round(float(r['f_Hz']), 1)): r
          for r in csv.DictReader((CAMP / 'dg_1p5mm_power_app.csv').open())}

    f_all = sorted({k[1] for k in feko if k[0] == 'PWR_healthy4'})
    f_harm = np.array([(2 * k + 1) * 2.5e6 for k in range(25)], dtype=float)
    f_smooth = sorted({k[2] for k in dg if k[0] == 'TC_DG_MTL' and k[1] == 'PWR_healthy4'})

    summary = {'n_feko_solves': len(feko), 'n_freqs_per_case': len(f_all)}

    # 1. Frequency-domain accuracy across all 31 FEKO points (0.15 - 300 MHz): BOTH H_oc and loaded XT!
    for case in ('PWR_healthy4', 'PWR_fault_open'):
        for mname in ('Legacy_DG', 'TC_DG_MTL'):
            for metric_tag, kN, kF in [('H_oc', 'H_next_oc', 'H_fext_oc'), ('XT', 'XT_next_c', 'XT_fext_c')]:
                eN, eF, pN, pF = [], [], [], []
                for f in f_all:
                    rf = feko[(case, f)]
                    rp = dg[(mname, case, f)]
                    zn_f, zn_p = zc(rf, kN), zc(rp, kN)
                    zf_f, zf_p = zc(rf, kF), zc(rp, kF)
                    eN.append(abs(dB(zn_p) - dB(zn_f)))
                    eF.append(abs(dB(zf_p) - dB(zf_f)))
                    pN.append(abs(wrap_deg(deg(zn_p) - deg(zn_f))))
                    pF.append(abs(wrap_deg(deg(zf_p) - deg(zf_f))))
                summary[f'{case}_{mname}_{metric_tag}_31pts'] = dict(
                    mean_N_dB=round(float(np.mean(eN)), 2),
                    mean_F_dB=round(float(np.mean(eF)), 2),
                    max_dB=round(float(max(max(eN), max(eF))), 2),
                    mean_N_deg=round(float(np.mean(pN)), 2),
                    max_N_deg=round(float(np.max(pN)), 2),
                    mean_F_deg=round(float(np.mean(pF)), 2),
                    max_F_deg=round(float(np.max(pF)), 2),
                )

    # Fault lift (Fault - Healthy) across 0.15 - 300 MHz
    lifts_fk, lifts_tc = [], []
    for f in f_all:
        lf = dB(zc(feko[('PWR_fault_open', f)], 'H_next_oc')) - dB(zc(feko[('PWR_healthy4', f)], 'H_next_oc'))
        lt = dB(zc(dg[('TC_DG_MTL', 'PWR_fault_open', f)], 'H_next_oc')) - dB(zc(dg[('TC_DG_MTL', 'PWR_healthy4', f)], 'H_next_oc'))
        lifts_fk.append(lf); lifts_tc.append(lt)
    summary['fault_lift_freq_dB'] = dict(
        feko_min=round(float(min(lifts_fk)), 2), feko_max=round(float(max(lifts_fk)), 2),
        tc_min=round(float(min(lifts_tc)), 2), tc_max=round(float(max(lifts_tc)), 2),
        max_lift_err_dB=round(float(max(abs(a - b) for a, b in zip(lifts_fk, lifts_tc))), 2),
    )

    # 2. Exact harmonic-by-harmonic time-domain 800-V SiC PWM transient (0-120 ns window + full 400 ns period)
    t_ns = np.linspace(0.0, 120.0, 1201)
    t_s = t_ns * 1e-9
    t_full_s = np.linspace(0.0, 400.0, 4000, endpoint=False) * 1e-9
    waves = {}
    td_stats = {}
    for case in ('PWR_healthy4', 'PWR_fault_open'):
        H_fk = np.array([zc(feko[(case, float(f))], 'H_next_oc') for f in f_harm])
        H_tc = np.array([zc(dg[('TC_DG_MTL', case, float(f))], 'H_next_oc') for f in f_harm])
        H_lg = np.array([zc(dg[('Legacy_DG', case, float(f))], 'H_next_oc') for f in f_harm])
        v_src, v_fk = synthesize_pwm_waveform(t_s, f_harm, H_fk)
        _, v_tc = synthesize_pwm_waveform(t_s, f_harm, H_tc)
        _, v_lg = synthesize_pwm_waveform(t_s, f_harm, H_lg)
        _, v_fk_full = synthesize_pwm_waveform(t_full_s, f_harm, H_fk)
        _, v_tc_full = synthesize_pwm_waveform(t_full_s, f_harm, H_tc)
        waves[case] = (v_src, v_fk, v_tc, v_lg)
        pk_fk = float(np.max(np.abs(v_fk)))
        pk_tc = float(np.max(np.abs(v_tc)))
        pk_lg = float(np.max(np.abs(v_lg)))
        rmse_tc = float(np.sqrt(np.mean((v_tc - v_fk) ** 2)))
        rel_l2_tc = 100.0 * float(np.linalg.norm(v_tc - v_fk) / np.linalg.norm(v_fk))
        rmse_full = float(np.sqrt(np.mean((v_tc_full - v_fk_full) ** 2)))
        rel_l2_full = 100.0 * float(np.linalg.norm(v_tc_full - v_fk_full) / np.linalg.norm(v_fk_full))
        td_stats[case] = dict(
            peak_FEKO_V=round(pk_fk, 3),
            peak_TC_V=round(pk_tc, 3),
            peak_SegDG_V=round(pk_lg, 3),
            peak_TC_err_pct=round(100.0 * (pk_tc - pk_fk) / pk_fk, 2),
            peak_SegDG_err_pct=round(100.0 * (pk_lg - pk_fk) / pk_fk, 1),
            waveform_RMSE_120ns_V=round(rmse_tc, 4),
            waveform_rel_L2_120ns_pct=round(rel_l2_tc, 2),
            waveform_RMSE_400ns_V=round(rmse_full, 4),
            waveform_rel_L2_400ns_pct=round(rel_l2_full, 2),
        )
    td_stats['fault_peak_increase_FEKO_pct'] = round(
        100.0 * (td_stats['PWR_fault_open']['peak_FEKO_V'] - td_stats['PWR_healthy4']['peak_FEKO_V']) / td_stats['PWR_healthy4']['peak_FEKO_V'], 1
    )
    td_stats['fault_peak_increase_TC_pct'] = round(
        100.0 * (td_stats['PWR_fault_open']['peak_TC_V'] - td_stats['PWR_healthy4']['peak_TC_V']) / td_stats['PWR_healthy4']['peak_TC_V'], 1
    )
    summary['time_domain_SiC_PWM'] = td_stats

    (CAMP / 'power_app_audit.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))

    # 3. Export Publication-Grade 1x3 Vector Figure (fig10p_power_app.pdf):
    #    (a) Harness & Termination Schematic (showing explicit CAN 60-Ohm-to-chassis split-ground CM load!)
    #    (b) Frequency-Domain CM Transfer (0.15-300 MHz)
    #    (c) 25-Harmonic Fourier-Series Time-Domain Transient + Seg-DG Inset
    from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
    plt.rcParams.update({'font.family': 'serif', 'font.size': 7.5, 'axes.labelsize': 7.5, 'axes.titlesize': 7.7})
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.42), gridspec_kw={'width_ratios': [1.08, 1.10, 1.10]}, constrained_layout=True)

    # --- Panel (a): Explicit Cross-Section & Termination Schematic ---
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(-0.3, 8.4); ax.axis('off')
    ax.set_title('(a) Mixed-Gauge Harness & Loads', fontweight='bold', fontsize=8.0)
    # Plate & seam fasteners at bottom
    ax.add_patch(Rectangle((0.3, 1.15), 9.4, 0.52, fc='#d9e2ec', ec='#334e68', lw=0.9))
    for bx, lbl, is_fault in [(1.1, '$-45$', False), (3.1, '$-15$', True), (6.9, '$+15$', False), (8.9, '$+45$', False)]:
        fc = '#ffe3e3' if is_fault else '#2b8a3e'
        ec = '#c92a2a' if is_fault else '#1b5e20'
        ax.add_patch(Rectangle((bx - 0.34, 0.94), 0.68, 0.94, fc=fc, ec=ec, lw=0.85, ls='--' if is_fault else '-', zorder=3))
        if is_fault:
            ax.plot([bx - 0.28, bx + 0.28], [1.02, 1.80], color='#c92a2a', lw=0.95, zorder=4)
            ax.plot([bx - 0.28, bx + 0.28], [1.80, 1.02], color='#c92a2a', lw=0.95, zorder=4)
            ax.text(bx, 0.56, '$-15$ (open)', ha='center', va='center', fontsize=5.8, color='#c92a2a', fontweight='bold')
        else:
            ax.text(bx, 0.56, lbl, ha='center', va='center', fontsize=6.0, color='#334e68')
    ax.text(5.0, 1.41, 'Al–CFRP\n$50\\,$m$\\Omega$/bolt', ha='center', va='center', fontsize=5.7, color='#102a43',
            bbox=dict(fc='#f0f4f8', ec='none', pad=0.6), zorder=4)
    ax.text(5.0, 0.02, 'Fastener $y$ (mm)  |  $t_g=1.5\\,$mm', ha='center', va='center', fontsize=5.8, color='#486581')

    # HV Power Pair box (strictly x in [0.15, 4.70])
    ax.add_patch(FancyBboxPatch((0.15, 5.50), 4.55, 2.55, boxstyle='round,pad=0.10', fc='#fff5f5', ec='#c92a2a', lw=0.8))
    ax.text(2.42, 7.72, 'HV Power (Aggr.)', ha='center', va='center', fontsize=6.2, fontweight='bold', color='#a61e1e')
    ax.text(2.42, 6.62, '$r_w=1.5\\,$mm, $h=6\\,$mm\nNear: $50\\,\\Omega$/line\nFar: $10\\,\\Omega$/line', ha='center', va='center', fontsize=5.7, linespacing=1.20)
    for wx in (2.5, 3.7):
        ax.add_patch(Circle((wx, 4.45), 0.33, fc='#e03131', ec='#7f1d1d', lw=0.8, zorder=5))
    ax.plot([2.5, 3.1, 3.7], [4.45, 3.50, 4.45], color='#a61e1e', lw=0.9)
    ax.plot([3.1, 3.1], [3.50, 1.67], color='#a61e1e', lw=0.9)
    ax.text(1.45, 3.10, '$50\\,\\Omega$ / $10\\,\\Omega$\nto chassis', ha='center', va='center', fontsize=5.7, color='#a61e1e')

    # CAN Victim Pair box (strictly x in [5.30, 9.85])
    ax.add_patch(FancyBboxPatch((5.30, 5.50), 4.55, 2.55, boxstyle='round,pad=0.10', fc='#e7f5ff', ec='#1971c2', lw=0.8))
    ax.text(7.58, 7.72, 'CAN Pair (Vict.)', ha='center', va='center', fontsize=6.2, fontweight='bold', color='#1864ab')
    ax.text(7.58, 6.62, '$r_w=0.4\\,$mm, $h=4\\,$mm\n$60\\,\\Omega$/leg to node $N$\n($120\\,\\Omega$ DM, $30\\,\\Omega$ CM)', ha='center', va='center', fontsize=5.7, linespacing=1.20)
    for wx in (6.6, 7.2):
        ax.add_patch(Circle((wx, 3.70), 0.17, fc='#1c7ed6', ec='#0b3d91', lw=0.8, zorder=5))
    ax.plot([6.6, 6.9, 7.2], [3.70, 2.85, 3.70], color='#1864ab', lw=0.9)
    ax.plot([6.9, 6.9], [2.85, 1.67], color='#1864ab', lw=0.9)
    ax.text(8.55, 2.85, '$60\\,\\Omega$/leg\n($30\\,\\Omega$ CM)', ha='center', va='center', fontsize=5.7, color='#1864ab')
    ax.annotate('', xy=(6.55, 4.92), xytext=(3.75, 4.92), arrowprops=dict(arrowstyle='<->', lw=0.7, color='#555555'))
    ax.text(5.15, 5.18, '30 mm', ha='center', va='center', fontsize=5.8, color='#333333')

    # --- Panel (b): Frequency-domain CM transfer gain |V_CAN,CM / V_oc,pwr| (0.15 - 300 MHz) ---
    ax = axes[1]
    fs_MHz = np.array(f_smooth) / 1e6
    fk_MHz = np.array(f_all) / 1e6
    # Shade the 25-harmonic synthesis band (2.5-122.5 MHz) so non-uniform sampling is explicit
    ax.axvspan(2.5, 122.5, color='#edf7ed', alpha=0.55, zorder=0)
    ax.text(16.0, -20.2, '25 odd harmonics (2.5–122.5 MHz)', fontsize=5.5, color='#2b6b2b', ha='center', va='top')
    ax.semilogx(fs_MHz, [dB(zc(dg[('Legacy_DG', 'PWR_healthy4', f)], 'H_next_oc')) for f in f_smooth],
                color='#1f77b4', lw=1.05, ls='--', alpha=0.85, label='Hlth. Seg-DG')
    ax.semilogx(fs_MHz, [dB(zc(dg[('Legacy_DG', 'PWR_fault_open', f)], 'H_next_oc')) for f in f_smooth],
                color='#d62728', lw=1.05, ls='--', alpha=0.85, label='Fault Seg-DG')
    ax.semilogx(fs_MHz, [dB(zc(dg[('TC_DG_MTL', 'PWR_healthy4', f)], 'H_next_oc')) for f in f_smooth],
                color='#1f77b4', lw=1.55, ls='-', label='Hlth. TC-DG')
    ax.semilogx(fs_MHz, [dB(zc(dg[('TC_DG_MTL', 'PWR_fault_open', f)], 'H_next_oc')) for f in f_smooth],
                color='#d62728', lw=1.55, ls='-', label='Fault TC-DG')
    ax.semilogx(fk_MHz, [dB(zc(feko[('PWR_healthy4', f)], 'H_next_oc')) for f in f_all],
                'o', color='#1f77b4', ms=2.8, mfc='white', mew=0.85, ls='none', zorder=6, label='Hlth. FEKO')
    ax.semilogx(fk_MHz, [dB(zc(feko[('PWR_fault_open', f)], 'H_next_oc')) for f in f_all],
                's', color='#d62728', ms=2.7, mfc='white', mew=0.85, ls='none', zorder=6, label='Fault FEKO')
    ax.set(title='(b) CM Transfer $H_{\\mathrm{oc}}$ (0.15–300 MHz)',
           xlabel='Frequency (MHz)', ylabel='$|V_{\\mathrm{CAN,CM}} / V_{\\mathrm{oc,pwr}}|$ (dB)',
           xlim=(0.14, 330), ylim=(-78, -18.5))
    ax.grid(True, which='both', ls='--', alpha=0.26)
    ax.legend(fontsize=5.6, ncol=2, loc='lower right', framealpha=0.92, columnspacing=0.6)
    ax.tick_params(labelsize=6.8)

    # --- Panel (c): 25-Harmonic Fourier-Series Time-Domain Transient + Seg-DG Inset ---
    ax = axes[2]
    _, v_fk_h, v_tc_h, v_lg_h = waves['PWR_healthy4']
    _, v_fk_f, v_tc_f, v_lg_f = waves['PWR_fault_open']
    ax.plot(t_ns, v_fk_h, color='#1f77b4', lw=2.3, ls='-', alpha=0.45, label='Hlth. FEKO (Fourier)')
    ax.plot(t_ns, v_tc_h, color='#1f77b4', lw=1.25, ls='--', label='Hlth. TC-DG (Fourier)')
    ax.plot(t_ns, v_fk_f, color='#d62728', lw=2.3, ls='-', alpha=0.45, label='Fault FEKO (Fourier)')
    ax.plot(t_ns, v_tc_f, color='#d62728', lw=1.25, ls='--', label='Fault TC-DG (Fourier)')
    pk_h_fk = td_stats['PWR_healthy4']['peak_FEKO_V']
    pk_f_fk = td_stats['PWR_fault_open']['peak_FEKO_V']
    ax.annotate(f'+{td_stats["fault_peak_increase_FEKO_pct"]:.1f}%\n({pk_h_fk:.2f}$\\to${pk_f_fk:.2f} V)',
                xy=(30.5, 1.66), xytext=(9.5, 1.76), fontsize=5.8,
                color='#b2182b', fontweight='bold',
                arrowprops=dict(arrowstyle='->', lw=0.75, color='#b2182b'))
    ax.set(title='(c) Transient (25-Harm. Fourier)',
           xlabel='Time $t$ (ns)', ylabel='Induced $v_{\\mathrm{CAN,CM}}(t)$ (V)',
           xlim=(8.0, 92.0), ylim=(-0.35, 2.28))
    ax.grid(True, ls='--', alpha=0.26)
    ax.legend(fontsize=5.6, loc='upper right', framealpha=0.92)
    ax.tick_params(labelsize=6.8)

    ax_in = ax.inset_axes([0.50, 0.14, 0.46, 0.42])
    ax_in.plot(t_ns, v_lg_f, color='#d62728', lw=0.95, ls=':')
    ax_in.plot(t_ns, v_lg_h, color='#1f77b4', lw=0.95, ls=':')
    ax_in.plot(t_ns, v_fk_f, color='#d62728', lw=1.1, ls='-', alpha=0.75)
    ax_in.plot(t_ns, v_fk_h, color='#1f77b4', lw=1.1, ls='-', alpha=0.75)
    ax_in.set(xlim=(10.0, 75.0), ylim=(-1.2, 10.6))
    ax_in.set_title('w/ Seg-DG', fontsize=5.7, pad=1.2)
    ax_in.tick_params(labelsize=5.5, length=2)
    ax_in.grid(True, ls='--', alpha=0.25)
    ax_in.text(42, 6.0, f'Seg-DG\n{td_stats["PWR_fault_open"]["peak_SegDG_V"]:.2f} V', fontsize=5.5, color='#b2182b', ha='left')

    fig.savefig(OUT / 'fig10p_power_app.pdf', bbox_inches='tight')
    plt.close(fig)
    print('EXPORTED figures/fig10p_power_app.pdf CLEANLY!')


if __name__ == '__main__':
    main()
