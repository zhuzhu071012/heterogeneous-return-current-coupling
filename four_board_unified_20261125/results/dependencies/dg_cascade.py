"""Server-only two-section DG-MTL comparison with frozen FEKO cases."""
import os
for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[key] = '1'
from pathlib import Path
import sys
import json
import csv
import hashlib
import platform
import time
import numpy as np
from scipy import linalg
import scipy
import psutil

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'dependencies'))
import baseline as old
import run_validation as validation

NG = 92
FREQUENCIES = [1e5, 1e6, 3e6, 1e7, 3e7, 1e8]
CONFIG = dict(length_m=.2, pair_center_separation_m=.02, intrapair_separation_m=.0022,
              wire_radius_m=.00055, wire_height_above_ground_top_m=.004,
              ground_thickness_m=.0013, ground_conductivity_S_m=16500.,
              relative_permittivity=1., differential_termination_ohm=100.,
              ground_star_arm_ohm=.001, dummy_xy_m=[0., -100.],
              dummy_radius_m=.00055, source_voltage_V=1.)

def save(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(temp, path)

def section_admittance(z, y, length, method):
    if method == 'modal':
        return old.terminal_admittance(z, y, length)
    n = len(z)
    zero = np.zeros_like(z)
    p = linalg.expm(np.block([[zero, -z/100.], [-100.*y, zero]])*length)
    u = linalg.solve(p[:n, n:], np.eye(n))
    return np.block([[-u@p[:n, :n], u],
                     [-p[n:, :n]+p[n:, n:]@u@p[:n, :n], -p[n:, n:]@u]])/100.

def make_geometry(cfg):
    xy, radius = old.geometry(cfg, NG)
    q, loads = validation.exact_load_basis(cfg, NG)
    lc = {}
    for name, points, radii, basis in [('all', xy, radius, q),
                                     ('ground', xy[4:], radius[4:], q[4:, 4:])]:
        inductance, capacitance = old.free_reference_lc(points, radii, cfg)
        lc[name] = (basis.T@inductance@basis, basis.T@capacitance@basis, basis)
    return lc, loads

def solve(cfg, model, kind, frequency, method='modal', unsegmented=False):
    lc, old_loads = make_geometry(cfg)
    n = 4 + NG
    if model == 'legacy':
        nodes = ['all']*(2 if unsegmented else 3)
        spans = [(0, 1, .2, kind[0])] if unsegmented else [(0, 1, .1, kind[0]), (1, 2, .1, kind[1])]
        wire_ends = [0, len(nodes)-1]
    else:
        nodes = ['ground', 'all', 'all', 'all', 'ground']
        spans = [(0, 1, .02, kind[0]), (1, 2, .1, kind[0]),
                 (2, 3, .1, kind[1]), (3, 4, .02, kind[1])]
        wire_ends = [1, 3]
    sizes = [n if name == 'all' else NG for name in nodes]
    offsets = np.r_[0, np.cumsum(sizes)]
    system = np.zeros((offsets[-1], offsets[-1]), complex)
    rhs = np.zeros(offsets[-1], complex)
    networks = []
    q = lc['all'][2]
    omega = 2*np.pi*frequency
    for left, right, length, material in spans:
        section_type = 'ground' if nodes[left] == 'ground' or nodes[right] == 'ground' else 'all'
        inductance, capacitance, basis = lc[section_type]
        count = len(inductance)
        sigma = 3.5e7 if material == 'A' else 16500.
        zg = old.cylinder_z(frequency, cfg['ground_thickness_m'], 4*sigma/np.pi)
        resistance = np.zeros(count, complex)
        resistance[-NG:] = zg
        z = 1j*omega*inductance + np.diag(resistance)
        y = 1j*omega*capacitance
        network = section_admittance(z, y, length, method)
        indices = []
        for node in (left, right):
            start = offsets[node] + (4 if section_type == 'ground' and nodes[node] == 'all' else 0)
            indices.extend(range(start, start+count))
        indices = np.array(indices)
        system[np.ix_(indices, indices)] += network
        networks.append((indices, network))
    for node in wire_ends:
        start = offsets[node]
        system[start+1, start+1] += 2/cfg['differential_termination_ohm']
        system[start+3, start+3] += 2/cfg['differential_termination_ohm']
    for node in (0, len(nodes)-1):
        start = offsets[node] + (4 if nodes[node] == 'all' else 0)
        ids = np.arange(start+1, start+NG)
        system[ids, ids] += 1/cfg['ground_star_arm_ohm']
    source = validation.sources(cfg, n)
    start = offsets[wire_ends[0]]
    rhs[start:start+n] = q.T@source
    potentials, conditioning = validation.scaled_solve(system, rhs)
    span_currents = np.concatenate([network@potentials[indices] for indices, network in networks])
    node_potentials = np.concatenate([lc[name][2]@potentials[offsets[i]:offsets[i+1]] for i,name in enumerate(nodes)])
    v0 = node_potentials[offsets[wire_ends[0]]:offsets[wire_ends[0]]+n]
    vl = node_potentials[offsets[wire_ends[1]]:offsets[wire_ends[1]]+n]
    drive = v0[1]-v0[0]
    observables = dict(NEXT=(v0[3]-v0[2])/drive, FEXT=(vl[3]-vl[2])/drive,
                       drive_V=drive, Zin_ohm=drive/((1-drive)/100.))
    diagnostics = dict(boundary_residual=conditioning['residual_relative'],
                       condition_scaled=conditioning['condition_scaled'],
                       reciprocity=np.linalg.norm(system-system.T)/np.linalg.norm(system),
                       minimum_real_power=float(np.vdot(potentials,system@potentials).real))
    return dict(v=node_potentials, i=span_currents, node_sizes=sizes, node_offsets=offsets,
                transformed_v=potentials, observables=observables, diagnostics=diagnostics)

def relative(a, b):
    return float(np.linalg.norm(a-b)/max(np.linalg.norm(b),1e-300))

def main():
    assert platform.node().upper() == 'DESKTOP-730NDTB'
    out = ROOT/'results'
    out.mkdir(exist_ok=False)
    start = time.time()
    save(ROOT/'environment.json',dict(host=platform.node(),python=sys.version,numpy=np.__version__,
                                    scipy=scipy.__version__,available_GiB=psutil.virtual_memory().available/2**30))
    save(ROOT/'config.json',CONFIG)
    rows, checks, sensitivity, uniform = [], [], [], []
    for model in ('legacy','overhang'):
        for kind in ('AA','CC','AC','CA'):
            for frequency in FREQUENCIES:
                a = solve(CONFIG, model, kind, frequency)
                b = solve(CONFIG, model, kind, frequency, 'expm')
                tag = f'{model}_{kind}_{int(frequency)}'
                np.savez_compressed(out/(tag+'.npz'), node_voltage=a['v'],span_current_transformed=a['i'],
                                    node_sizes=a['node_sizes'],node_offsets=a['node_offsets'])
                check = dict(model=model,kind=kind,f_Hz=frequency,
                             V_relative=relative(a['v'],b['v']),I_relative=relative(a['i'],b['i']),
                             **a['diagnostics'])
                for channel in ('NEXT','FEXT'):
                    check[channel+'_numerical_complex_difference']=abs(a['observables'][channel]-b['observables'][channel])
                checks.append(check)
                row = dict(model=model,kind=kind,f_Hz=frequency)
                for name,value in a['observables'].items():
                    row[name+'_real']=float(value.real)
                    row[name+'_imag']=float(value.imag)
                rows.append(row)
                shifted = dict(CONFIG,dummy_xy_m=[0.,-200.])
                c = solve(shifted,model,kind,frequency)
                sensitivity.append(dict(model=model,kind=kind,f_Hz=frequency,
                    NEXT_relative=abs(c['observables']['NEXT']/a['observables']['NEXT']-1),
                    FEXT_relative=abs(c['observables']['FEXT']/a['observables']['FEXT']-1)))
                if model == 'legacy' and kind in ('AA','CC'):
                    c = solve(CONFIG,model,kind,frequency,unsegmented=True)
                    sigma = 3.5e7 if kind=='AA' else 16500.
                    cfg = dict(CONFIG,ground_conductivity_S_m=sigma)
                    z,y=validation.matrices(cfg,'dg',NG,frequency)
                    p0,_ = validation.solve_parity(z,y,cfg,NG)
                    p0v = np.r_[p0['V0'],p0['VL']]
                    edge_v = np.r_[a['v'][:4+NG],a['v'][-(4+NG):]]
                    uniform.append(dict(kind=kind,f_Hz=frequency,V_relative_to_unsplit=relative(edge_v,c['v']),
                                        V_relative_to_P0=relative(edge_v,p0v)))
                save(ROOT/'progress.json',dict(completed=len(rows),total=48,last=tag))
                print('DONE',tag,'Vcross',check['V_relative'],flush=True)
    with (ROOT/'responses.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    save(ROOT/'checks.json',dict(numerical=checks,dummy_sensitivity=sensitivity,uniform=uniform,
                               seconds=time.time()-start))
    save(ROOT/'manifest.json',dict(sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in list((ROOT/'dependencies').glob('*.py'))+[ROOT/'run_cascade.py',ROOT/'PROTOCOL.md']},
        outputs={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in list(out.glob('*.npz'))+[ROOT/'responses.csv',ROOT/'checks.json',ROOT/'config.json']}))
    print('COMPLETE',len(rows),'seconds',time.time()-start,flush=True)

if __name__=='__main__':
    main()
