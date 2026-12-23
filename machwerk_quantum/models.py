"""Analytical coherent, independent stochastic, and run-constant sign models."""
import cmath
import math


def _validate(theta, n):
    if not math.isfinite(theta):
        raise ValueError("theta must be finite")
    if type(n) is not int or n < 0:
        raise ValueError("n must be a nonnegative integer")


def channel_factors(theta, n, p=None):
    """Return g_n for the three declared phase-channel models.

    theta is in radians. By default p = sin(theta/2)^2, so the coherent
    and independent stochastic models have the same single-pass X signal.
    The temporally correlated model draws one sign per run and keeps it
    for all n repeated gates. These are idealized models without SPAM.
    """
    _validate(theta, n)
    if p is None:
        p = math.sin(theta / 2) ** 2
    if not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError("p must lie in [0,1]")
    # Reduce before multiplication to avoid overflow for finite, huge theta.
    angle = math.remainder(theta, math.tau)
    return {
        "coherent": cmath.exp(1j * math.remainder(n * angle, math.tau)),
        "stochastic": complex((1 - 2*p)**n, 0),
        "run_constant_sign": complex(math.cos(math.remainder(n*angle, math.tau)), 0),
    }


def observables(theta, n, p=None):
    """X and Y signals and X-error probability for an initial +X state.

    Convention: g = X+iY in a calibrated frame, not a generic gate fidelity.
    """
    return {name: {"x": g.real, "y": g.imag,
                   "x_error_probability": min(1., max(0., (1-g.real)/2))}
            for name,g in channel_factors(theta,n,p).items()}
