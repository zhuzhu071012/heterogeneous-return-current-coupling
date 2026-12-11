"""Rotgerink 2021 single-layer MTL-DG and PEC/free-space controls.

Run numerical work ONLY on the authorized server. e^(+jwt); +z currents.
No imported project RLGC, no fitted inputs, no new GI formula silently assumed.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import json
import hashlib
import platform
import time
import sys
from pathlib import Path
import numpy as np
import scipy
from scipy import linalg, special

MU0 = 4e-7 * np.pi
EPS0 = 8.8541878128e-12
ROOT = Path(__file__).resolve().parent


def wire_geometry(cfg):
    d, a = cfg["pair_center_separation_m"], cfg["intrapair_separation_m"]
    x = np.array([-d/2-a/2, -d/2+a/2, d/2-a/2, d/2+a/2])
    return np.column_stack((x, np.full(4, cfg["wire_height_above_ground_top_m"])))


def geometry(cfg, ng=0):
    xy = wire_geometry(cfg)
    radius = np.full(4, cfg["wire_radius_m"])
    if ng:
        dg = cfg["ground_thickness_m"]  # Single layer ONLY; do not generalize Eq9 blindly.
        gx = (np.arange(ng) - (ng-1)/2) * dg
        xy = np.vstack((xy, np.column_stack((gx, np.full(ng, -dg/2)))))
        radius = np.r_[radius, np.full(ng, dg/2)]
    return xy, radius


def free_reference_lc(xy, radius, cfg):
    """Paper Eq7 with far-away dummy reference. No implicit PEC plane."""
    d0 = np.linalg.norm(xy - np.asarray(cfg["dummy_xy_m"]), axis=1)
    dij = np.linalg.norm(xy[:, None] - xy[None, :], axis=2)
    np.fill_diagonal(dij, radius)
    L = MU0/(2*np.pi)*np.log(d0[:, None]*d0[None, :]/(dij*cfg["dummy_radius_m"]))
    C = MU0*EPS0*cfg["relative_permittivity"]*linalg.inv(L)
    return L, C


def pec_lc(cfg):
    """Paper Eq11, all four wires at equal height, PEC plane at y=0."""
    xy = wire_geometry(cfg)
    h = cfg["wire_height_above_ground_top_m"]
    dx = np.abs(xy[:, None, 0] - xy[None, :, 0])
    np.fill_diagonal(dx, 1.0)
    L = MU0/(4*np.pi)*np.log1p(4*h*h/(dx*dx))
    np.fill_diagonal(L, MU0/(2*np.pi)*np.log(2*h/cfg["wire_radius_m"]))
    return L, MU0*EPS0*cfg["relative_permittivity"]*linalg.inv(L)


def cylinder_z(f, diameter, sigma):
    """Equivalent modified-Bessel implementation of Eq9; Omega/m."""
    a = diameter/2
    k = np.sqrt(1j*2*np.pi*f*MU0*sigma)
    ka = k*a
    return k/(2*np.pi*a*sigma)*special.ive(0, ka)/special.ive(1, ka)


def cylinder_z_kelvin(f, diameter, sigma):
    """Literal Eq9 for single layer dg=tg, for independent formula check."""
    delta = 1/np.sqrt(np.pi*f*MU0*sigma)
    q = np.sqrt(2)*diameter/(2*delta)
    b, _, bp, _ = special.kelvin(q)
    den = bp.imag**2 + bp.real**2
    rg = 2*q/(sigma*np.pi*diameter**2)*(b.real*bp.imag-b.imag*bp.real)/den
    lg = MU0/(2*np.pi*q)*(b.imag*bp.imag+b.real*bp.real)/den
    return rg+1j*2*np.pi*f*lg


def terminations(cfg, ng):
    """Eq5: isolated differential loads and floating star of Rg arms."""
    Y = np.zeros((4+ng, 4+ng))
    for k in (0, 2):
        Y[k:k+2, k:k+2] = np.array([[1., -1.], [-1., 1.]])/cfg["differential_termination_ohm"]
    if ng:
        Y[4:, 4:] = (np.eye(ng)-np.ones((ng, ng))/ng)/cfg["ground_star_arm_ohm"]
    return Y


def equilibrated_floating_solve(matrix, rhs, loads, ends=1):
    """Orthogonal change of variables and diagonal scaling; no added grounding.

    Separates zero-current floating modes from 1/Rg ground-star differences.
    This is numerical conditioning, not a change in physical terminations.
    """
    _, q = linalg.eigh(loads)
    Q = linalg.block_diag(*([q]*ends))
    transformed = Q.T@matrix@Q
    scale = np.sqrt(np.maximum(np.abs(np.diag(transformed)), 1e-30))
    normalized = transformed/scale[:, None]/scale[None, :]
    x = linalg.solve(normalized, (Q.T@rhs)/scale)
    return Q@(x/scale)


def terminal_admittance(Z, Y, length):
    """Own exact uniform-MTL boundary solver. Derivation in METHOD.md.

    j0=+I(0), jL=-I(l); no cascade transfer-matrix growth for long lossy modes.
    exp(-gamma*l) avoids overflowing hyperbolic functions.
    """
    ev, S = linalg.eig(Z@Y)
    gamma = np.sqrt(ev.astype(complex))
    gamma = np.where(gamma.real < 0, -gamma, gamma)
    invS = linalg.inv(S)
    w = gamma*length
    e = np.exp(-w)
    den = -np.expm1(-2*w)
    fc = gamma*(1+e*e)/den
    fs = 2*gamma*e/den
    A = linalg.solve(Z, (S*fc)@invS)
    B = -linalg.solve(Z, (S*fs)@invS)
    return np.block([[A, B], [B, A]])


def response(Z, Y, cfg, ng):
    n = len(Z)
    network = terminal_admittance(Z, Y, cfg["length_m"])
    loads = terminations(cfg, ng)
    rhs = np.zeros(2*n, complex)
    rhs[:2] = np.array([-1, 1])*cfg["source_voltage_V"]/cfg["differential_termination_ohm"]
    system = network + linalg.block_diag(loads, loads)
    v = equilibrated_floating_solve(system, rhs, loads, ends=2)
    j = network@v
    relative_residual = np.linalg.norm(system@v-rhs)/np.linalg.norm(rhs)
    reciprocity = np.linalg.norm(network-network.T)/max(np.linalg.norm(network), 1e-30)
    # Internal diagnostic only, NOT independent physics validation.
    power_error = max(0., -float(np.vdot(v, j).real))
    out = {"V0": v[:n], "VL": v[n:], "I0": j[:n], "IL": -j[n:]}
    out["NEXT"] = (v[3]-v[2])/(v[1]-v[0])
    out["FEXT"] = (v[n+3]-v[n+2])/(v[1]-v[0])
    out["Zin_DM"] = (v[1]-v[0])/((j[1]-j[0])/2)
    return out, {"boundary_relative_residual": float(relative_residual),
                 "reciprocity_relative": float(reciprocity), "negative_real_power_W": power_error}


def direct_expm_response(Z, Y, cfg, ng):
    """Separate numerical realization for spot checks, not full-wave truth."""
    n = len(Z)
    P = linalg.expm(np.block([[np.zeros_like(Z), -Z], [-Y, np.zeros_like(Y)]])*cfg["length_m"])
    ys = terminations(cfg, ng)
    src = np.zeros(n, complex)
    src[:2] = np.array([-1., 1.])*cfg["source_voltage_V"]/cfg["differential_termination_ohm"]
    # I0=src-YS*V0; IL=YL*VL, current is positive z at both ends.
    T0 = P[:, :n]-P[:, n:]@ys
    b = P[:, n:]@src
    v0 = equilibrated_floating_solve(T0[n:]-ys@T0[:n], ys@b[:n]-b[n:], ys)
    vl = T0[:n]@v0+b[:n]
    return np.r_[v0, vl]


def run_case(cfg, name, ng, kind, frequencies, outdir):
    tic = time.perf_counter()
    xy, radius = geometry(cfg, ng)
    L, C = pec_lc(cfg) if kind == "pec" else free_reference_lc(xy, radius, cfg)
    assert np.linalg.eigvalsh(L).min() > 0 and np.linalg.eigvalsh(C).min() > 0
    arrays = {k: [] for k in ("V0", "VL", "I0", "IL", "NEXT", "FEXT", "Zin_DM")}
    metrics = []
    for f in frequencies:
        Z = 1j*2*np.pi*f*L
        if ng:
            zg = cylinder_z(f, cfg["ground_thickness_m"], 4*cfg["ground_conductivity_S_m"]/np.pi)
            Z[4:, 4:] += zg*np.eye(ng)
        ans, checks = response(Z, 1j*2*np.pi*f*C, cfg, ng)
        for k in arrays:
            arrays[k].append(ans[k])
        metrics.append(checks)
    np.savez_compressed(outdir/f"{name}.npz", f_Hz=frequencies, xy_m=xy, radius_m=radius,
                        L_H_m=L, C_F_m=C, **{k: np.array(v) for k, v in arrays.items()})
    meta = {"name": name, "kind": kind, "ground_conductors": ng,
            "ground_width_m": ng*cfg["ground_thickness_m"], "configuration": cfg,
            "seconds": time.perf_counter()-tic,
            "max_diagnostics": {k: max(row[k] for row in metrics) for k in metrics[0]},
            "fullwave_validated": False}
    (outdir/f"{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(name, "seconds", round(meta["seconds"], 3), meta["max_diagnostics"], flush=True)
    return meta


def main():
    if platform.node().upper() != "DESKTOP-730NDTB":
        raise RuntimeError("Numerical runs are restricted to the authorized simulation server.")
    cfg = json.loads((ROOT/"config.json").read_text(encoding="utf-8"))
    run_name = sys.argv[1] if len(sys.argv) > 1 else "results_initial"
    if not run_name.startswith("results_") or not run_name.replace("_", "").isalnum():
        raise ValueError("Use a simple unique results_* directory name")
    outdir = ROOT/run_name
    outdir.mkdir(exist_ok=False)  # Never overwrite an earlier run.
    start = time.perf_counter()
    freq = np.geomspace(cfg["frequency_start_Hz"], cfg["frequency_stop_Hz"], cfg["frequency_count"])
    fs = np.array([1e5, 1e6, 1e7, 31.08e6, 1e8, 2e8])
    sigma = 4*cfg["ground_conductivity_S_m"]/np.pi
    z1 = cylinder_z(fs, cfg["ground_thickness_m"], sigma)
    z2 = cylinder_z_kelvin(fs, cfg["ground_thickness_m"], sigma)
    checks = {"bessel_kelvin_relative_max": float(np.max(np.abs(z1-z2)/np.abs(z2))), "expm_checks": []}
    for kind, ng in [("free", 0), ("pec", 0), ("dg", 50)]:
        xy, radii = geometry(cfg, ng)
        L, C = pec_lc(cfg) if kind == "pec" else free_reference_lc(xy, radii, cfg)
        for f in (1e5, 1e7):
            Z = 1j*2*np.pi*f*L
            if ng:
                Z[4:, 4:] += cylinder_z(f, cfg["ground_thickness_m"], sigma)*np.eye(ng)
            Y = 1j*2*np.pi*f*C
            sol, _ = response(Z, Y, cfg, ng)
            v = np.r_[sol["V0"], sol["VL"]]
            vr = direct_expm_response(Z, Y, cfg, ng)
            checks["expm_checks"].append({"case": kind, "f_Hz": f,
                "V_max_abs_difference": float(np.max(abs(v-vr))),
                "relative_vector_difference": float(np.linalg.norm(v-vr)/np.linalg.norm(v))})
            n = len(Z)
            # Retain the full vectors: the dummy-reference gauge can be poorly conditioned.
            np.savez_compressed(outdir/f"check_{kind}_{int(f)}.npz", modal_v=v, expm_v=vr)
            pair = np.array([v[1]-v[0], v[3]-v[2], v[n+1]-v[n], v[n+3]-v[n+2]])
            pair_r = np.array([vr[1]-vr[0], vr[3]-vr[2], vr[n+1]-vr[n], vr[n+3]-vr[n+2]])
            checks["expm_checks"][-1]["pair_voltages_relative_max"] = float(np.max(abs(pair-pair_r)/np.maximum(abs(pair),1e-12)))
            checks["expm_checks"][-1]["pair_voltages_absolute_max_V"] = float(np.max(abs(pair-pair_r)))
    (outdir/"implementation_checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps(checks), flush=True)
    assert checks["bessel_kelvin_relative_max"] < 1e-10
    assert max(c["relative_vector_difference"] for c in checks["expm_checks"]) < 1e-6
    results = []
    for name, ng, kind in [("free_space", 0, "free"), ("pec_infinite", 0, "pec"),
                           ("cfrp_ng20", 20, "dg"), ("cfrp_ng50", 50, "dg"), ("cfrp_ng150", 150, "dg")]:
        results.append(run_case(cfg, name, ng, kind, freq, outdir))
    for y in (-50., -200.):
        variant = dict(cfg, dummy_xy_m=[0., y])
        results.append(run_case(variant, "dummy_"+str(int(abs(y))), 50, "dg", fs, outdir))
    results.append(run_case(cfg, "cfrp_ng50_keypoints", 50, "dg", fs, outdir))
    environment = {"host": platform.node(), "python": platform.python_version(), "numpy": np.__version__,
                   "scipy": scipy.__version__, "elapsed_seconds": time.perf_counter()-start,
                   "blas_threads_requested": 1, "cases": results,
                   "inputs_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in (Path(__file__), ROOT/"config.json")}}
    (outdir/"run_manifest.json").write_text(json.dumps(environment, indent=2), encoding="utf-8")
    print("COMPLETE", environment["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
