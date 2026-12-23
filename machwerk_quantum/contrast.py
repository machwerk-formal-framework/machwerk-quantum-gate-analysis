"""Exact finite-difference contrast and explicitly conditional uncertainties."""
from fractions import Fraction as F
import math
import csv
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "data" / "marxer_2026_reference_estimates.csv"


def affine_contrast(values, errors=None):
    """K=y3-2*y2+y1 for equally spaced repetition counts.

    Report an interval obtained by treating marginal error bars as ranges.
    It is not a confidence interval. Under additionally assumed independent
    standard errors, report the corresponding propagated standard error.
    """
    y = tuple(F(x) for x in values)
    if len(y) != 3 or any(not 0 <= x <= 1 for x in y):
        raise ValueError("three error-probability estimates in [0,1] are required")
    k = y[2] - 2*y[1] + y[0]
    out = {"contrast_exact": str(k), "contrast_decimal": float(k),
           "affine_central_values": k == 0}
    if errors is not None:
        u = tuple(F(x) for x in errors)
        if len(u) != 3 or any(x < 0 for x in u):
            raise ValueError("three nonnegative marginal errors are required")
        d = u[0]+2*u[1]+u[2]
        var = u[0]**2+4*u[1]**2+u[2]**2
        out.update({"sensitivity_interval_exact": [str(k-d),str(k+d)],
                    "sensitivity_interval_decimal": [float(k-d),float(k+d)],
                    "interval_excludes_zero": k-d>0 or k+d<0,
                    "independent_standard_error_assumption": math.sqrt(float(var)),
                    "scope": "Sensitivity interval, not a confidence interval. Standard error assumes independent marginal standard errors; covariance is not established."})
    return out


def published_reference():
    """Load published fitted estimates from Marxer et al., not laboratory raw data."""
    with REFERENCE.open(newline="") as stream:
        rows = {r["quantity"]:r for r in csv.DictReader(stream)}
    keys = [f"CZ_block_error_n{n}" for n in (1,3,5)]
    out = affine_contrast([rows[k]["value"] for k in keys],
                          [rows[k]["uncertainty"] for k in keys])
    out.update({"repetition_counts": [1,3,5],
                "source": "Marxer et al., PRX Quantum 7, 020333 (2026); arXiv:2508.16437v1 Fig. 3(a)",
                "doi": "10.1103/n86s-2b88", "data_kind": "published experiment-derived fit estimates"})
    return out
