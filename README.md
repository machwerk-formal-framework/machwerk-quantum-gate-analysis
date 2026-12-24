# MACHWERK Quantum Gate Analysis

**Python tools for structural identifiability, model discrimination and experimental design in repeated phase-channel measurements.**

An independent research companion to Stefan Schwarz's *MACHWERK*, second expanded edition, [DOI 10.5281/zenodo.25557750](https://doi.org/10.5281/zenodo.25557750) (450 pp., German, open access).

**Hardcover (second expanded edition):** 458 pages · ISBN 979-8-1563-2007-3 · [Amazon](https://www.amazon.de/dp/B0HXLKZNP7)

The [Formal Core v2.0.0](https://github.com/machwerk-formal-framework/machwerk-relational-physics/releases/tag/v2.0.0) defines the underlying mathematical framework. This repository provides a reproducible, application-focused Python interface for the final quantum computing research case. It does not duplicate the monograph or claim arbitrary quantum process reconstruction.

## Scientific question

Can distinct error mechanisms produce the same measured single-gate observable? Which additional measurement can distinguish the models?

We compare three explicitly defined phase-channel models, acting on an initial +X state in a calibrated frame. With rotation angle θ, stochastic Z probability p and n repeated gates, write the complex transverse Bloch factor as gₙ:

| Model | gₙ |
|---|---|
| Coherent rotation | exp(i n θ) |
| Independent stochastic phase flip | (1 − 2p)ⁿ |
| Sign fixed per experimental run, randomly ±θ | cos(n θ) |

The measurement convention is X = Re(gₙ), Y = Im(gₙ). The X-error probability is (1 − X)/2. These idealized channels exclude state-preparation/readout errors and other unmodeled effects.

For θ = π/3 and p = 1/4, all three yield identical single-gate X-error probability (25%). Two gates separate the independent stochastic model (37.5%) from the other two (75%). Phase-sensitive Y separates the coherent from the run-constant sign model; X-only repetition cannot distinguish those two. The example is constructed analytically, not fitted to hardware.

![Constructed repeated-gate model comparison](examples/model_comparison.svg)

## Quick start

Python 3, standard library only. Clone or download the repository and run from its root:

    python3 -m machwerk_quantum compare
    python3 -m machwerk_quantum compare --theta 1.0471975511965976 --p 0.25 --max-n 6 --format csv
    python3 -m machwerk_quantum fiber -- 1/2 -1/2
    python3 -m machwerk_quantum fiber 1/2 1/4 --y 0
    python3 -m machwerk_quantum trd 0,1,5/4 1,2,5/4 0,2,25/16
    python3 -m machwerk_quantum reference
    python3 -m machwerk_quantum contrast --values .00057 .0020 .0040 --errors .00007 .0001 .0001

JSON output is the default; model comparisons can also be exported as CSV. Use --help for parameter information.

## Exact observation fibers and Schwarz boundaries

For the specified phase-channel family |g| ≤ 1 and observations a = Re(g), b = Re(g²), a candidate exists exactly when |a| ≤ 1 and 2a² − 1 ≤ b ≤ a². It then satisfies Im(g)² = a² − b. The reconstruction is generally two-valued until the sign of Im(g) is measured; phase at g = 0 is undefined. The calculator preserves rational input constraints exactly, representing irrational roots by their squares.

This distinguishes the four typed Schwarz boundary diagnostics: one-sided zero, directed sign/phase transition, observational ambiguity (type O), and an undefined evaluation (type P). Undefined phase is not assigned the value zero.

The finite-model functions in machwerk_quantum/core.py implement the singleton/multiple/undefined source partition, factorization of measured quantities, directed type-2 transitions and the greatest recursively closed reconstructible domain m₂. See the [mathematical definitions](https://github.com/machwerk-formal-framework/machwerk-relational-physics/tree/v2.0.0).

The TRD calculator accepts distinct positive comparison edges Xᵢⱼ = Rᵢ/Rⱼ and tests path-independent global realization using exact rationals. A completed minimum TRD has three distinct comparison edges forming a simple cycle. An acyclic graph can be consistent without providing any independent internal closure test; cycle rank is reported. Experimental independence and calibration must be established separately.

## Published experimental reference

Primary source: F. Marxer et al., *PRX Quantum* **7**, 020333 (2026), [DOI 10.1103/n86s-2b88](https://doi.org/10.1103/n86s-2b88). Numeric reference: [arXiv:2508.16437v1](https://arxiv.org/abs/2508.16437v1), Fig. 3(a/c), sections III.C and V.B, appendix H.

[data/marxer_2026_reference_estimates.csv](data/marxer_2026_reference_estimates.csv) contains **published experiment-derived fitted estimates and rounded effective parameters**, not raw experimental data or measurements performed by the author. A blank uncertainty field means no uncertainty was transcribed from the cited location.

For n = 1, 3, 5, the reported fitted error estimates are 0.00057, 0.0020 and 0.0040. Their second finite difference K = ε₅ − 2ε₃ + ε₁ is 0.00057, compared to K = 0 for an affine dependence on repetition number.

Using the marginal error bars as ranges gives a sensitivity interval [0.00020, 0.00094]. This is **not a guaranteed confidence interval or a mechanism identification**. The separately reported propagated standard error assumes independent marginal standard errors; the true covariance is not established by these estimates. The CLI contrast command also accepts the user's own three equally spaced observations and marginal errors. The model comparison and finite differences are distinct analyses; no constructed model has been fitted to these hardware estimates.

## Reproduce the book and test the implementation

    python3 examples/reproduce_book.py
    python3 -m unittest discover -s tests -v
    python3 examples/plot_models.py

- [Example constructed model results](examples/model_comparison.csv)
- [Exact published-reference contrast](examples/reference_contrast.json)
- 33 automated tests, including 4,096 graph assignments, reversed orientations, 256 partial maps with 24 source recodings each, explicit directed crossings, and checks of the quantum model interfaces.
- The book reproduction additionally checks 4,221 rational admissibility cases, finite fixed points, simple experiment designs and arithmetic review of the reference estimates.

The scripts are finite checks and scoped model calculations. Neither passing tests nor arithmetic agreement proves a general physical theory or independent experimental validation.

## Citation and relationship to MACHWERK

Stefan Schwarz (2026). *MACHWERK: Formale Bedingungen physikalischer Beschreibbarkeit und Three-Reaction Dynamics*. Second, expanded edition. Zenodo. [10.5281/zenodo.25557750](https://doi.org/10.5281/zenodo.25557750).

- [Author ORCID](https://orcid.org/0009-0002-2093-8525)
- [Formal Core release v2.0.0](https://github.com/machwerk-formal-framework/machwerk-relational-physics/releases/tag/v2.0.0)
- [Reproduction material in the Formal Core](https://github.com/machwerk-formal-framework/machwerk-relational-physics/tree/v2.0.0/reproduction)

The Zenodo monograph is CC BY 4.0. The Python files are a standalone research companion derived from the versioned reproduction implementation, with the additional documented model and contrast interfaces.

## License and contributions

The software and original repository documentation are released under the [MIT License](LICENSE). The monograph and cited external research data retain their respective licenses and attribution requirements. Issues, reproducible counterexamples and pull requests are welcome.

For reusable general-purpose graph and finite identifiability tools, see [MACHWERK Relational Python](https://github.com/machwerk-formal-framework/machwerk-relational-python).
