"""Ground impedance reconstructed from Wedepohl & Wasley 1966 Eqs8,21.

Not a literal numerical implementation of Rotgerink2021's dimensionally
incomplete printed n1. Scope: equal permeability, conductive finite slab,
nonconductive lower region; displacement currents neglected in extraction.
All dimensional inputs SI; exp(+jwt). No fitted material or termination.
"""
import numpy as np
from scipy.integrate import quad

MU0 = 4e-7*np.pi


def decay(alpha, omega, sigma):
    """q=sqrt(alpha^2+j*omega*mu*sigma), with nonnegative real part."""
    return np.sqrt(np.asarray(alpha)**2+1j*omega*MU0*sigma)


def surface_decay(alpha, omega, thickness, sigma, sigma_below=0.0):
    """Stable Eq21 equivalent; equal mu and sigma_below=0 for paper slab.

    Returns A=-E'(0)/E(0) [1/m] in downward depth coordinates.
    """
    q = decay(alpha, omega, sigma)
    qb = decay(alpha, omega, sigma_below)
    th = np.tanh(q*thickness)
    return q*(qb+q*th)/(q+qb*th)


def surface_decay_original21(alpha, omega, thickness, sigma, sigma_below=0.0):
    """Literal equal-mu hyperbolic form from 1966 Eq21, check only."""
    q = decay(alpha, omega, sigma)
    qb = decay(alpha, omega, sigma_below)
    s, c = np.sinh(thickness*q), np.cosh(thickness*q)
    return q/s*(c-q/(q*c+qb*s))


def surface_decay_boundary(alpha, omega, thickness, sigma, sigma_below=0.0):
    """Independent 2x2 interface calculation, E(0)=1 and E'(t)=-qb E(t)."""
    q = decay(alpha, omega, sigma)
    qb = decay(alpha, omega, sigma_below)
    em, ep = np.exp(-q*thickness), np.exp(q*thickness)
    mat = np.array([[1., 1.], [(qb-q)*em, (qb+q)*ep]], complex)
    a, b = np.linalg.solve(mat, np.array([1., 0.]))
    return q*(a-b)


def _integral(dx, hsum, f, thickness, sigma, epsabs, upper, split):
    omega = 2*np.pi*f
    def kernel(u):
        alpha = u/hsum
        A = surface_decay(alpha, omega, thickness, sigma)
        return np.cos(u*dx/hsum)*np.exp(-u)/(u+hsum*A)
    breaks = [0., 0.05, 0.2, 1., 4., 12., upper] if split else [0., upper]
    value, error = 0j, 0.
    for lo, hi in zip(breaks[:-1], breaks[1:]):
        re, er = quad(lambda u: float(kernel(u).real), lo, hi, epsabs=epsabs, epsrel=1e-10, limit=300)
        im, ei = quad(lambda u: float(kernel(u).imag), lo, hi, epsabs=epsabs, epsrel=1e-10, limit=300)
        value += re+1j*im
        error += er+ei
    return 1j*omega*MU0/np.pi*value, omega*MU0/np.pi*error


def ground_impedance(xy, f, thickness, sigma, epsabs=1e-10, upper=48., split=False):
    """Rotgerink Eq12 with source-derived Eq13; returns Zg [Ohm/m].

    Absolute impedance is undefined at sigma=0 (missing earth reference).
    Do not silently regularize that limit; use balanced combinations instead.
    """
    xy = np.asarray(xy, float)
    if f <= 0 or thickness <= 0 or sigma <= 0 or np.any(xy[:, 1] <= 0):
        raise ValueError("Positive frequency, thickness, sigma and heights required")
    n = len(xy)
    out, errors = np.zeros((n, n), complex), np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            out[i,j], errors[i,j] = _integral(xy[i,0]-xy[j,0], xy[i,1]+xy[j,1],
                                           f, thickness, sigma, epsabs, upper, split)
            out[j,i], errors[j,i] = out[i,j], errors[i,j]
    return out, errors
