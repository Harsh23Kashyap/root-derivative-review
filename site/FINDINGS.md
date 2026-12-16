# Root accuracy and derivative review

## Finding

On 1,920 authored quadratic cases, a condition-based priority rule left 590 derivative failures, compared with 730 for residual-based selection. Both recomputed exactly 480 cases at higher precision. The difference is 140 failures, or 7.2917 percentage points of this finite grid. Paired case comparison shows 415 fixes and 275 regressions, so the condition rule is not uniformly preferable. The stable binary64 quadratic control had zero failures under the same assessment. The priority rule therefore improves this budgeted comparison but does not improve on the strongest control tested.

## What was measured

The grid crosses two base precisions, real and complex intended roots, six centers, sixteen gap settings and five coefficient scales. Assessment uses the actual binary coefficients after rounding. Of the represented problems, 645 have two real roots, 620 have complex roots, and 655 have a repeated root. A repeated-root derivative is undefined; reporting a finite derivative there counts as a failure. Explicitly returning undefined is correct. Zero failures for the stable control does not mean every problem has a finite derivative.

A simple-root derivative fails if it is missing, nonfinite, or differs from the independently computed analytic branch derivative by more than one percent. Twenty complex Newton iterations are recorded per case. The fixed branch is the larger real root or positive imaginary root; assessment does not rematch to whichever branch makes the result look better.

| Method | Failures / 1,920 |
|---|---:|
| Newton implicit derivative | 1,070 |
| Newton backpropagated derivative | 1,070 |
| Residual-priority recomputation | 730 |
| Condition-priority recomputation | 590 |
| Fixed-seed random recomputation | 779 |
| Stable binary64 analytic control | 0 |

The source-equation diagnostic also records 363 rows for t²+c=0 at three iteration budgets. An independent analytic derivative recurrence agreed with the recorded backpropagated derivatives to a maximum relative discrepancy of 4.37e-16. These diagnostics are an equation-level investigation, not a reproduction of the paper's full cubic or collision experiments.

## First-run precision deviation

The first collector computed part of the float32 priority expression using NumPy float32 scalar arithmetic, despite the protocol specifying binary64 priority arithmetic. The first validation failure and original outputs remain unchanged. A separately saved deterministic arithmetic review recomputed priority expressions with native binary64 floats and performed fresh high-precision solves. Its 480 selected cases were identical to the original selected set; all returned derivatives, failure labels and aggregate counts were unchanged. Independent validation passed for both the as-executed record and the arithmetic review. This correction review is not a fresh prospective replication.

## Application

A derivative review desk can show a saved Newton trajectory, its residual, the represented discriminant, and the derivative decision side by side. It can help distinguish inaccurate iteration from a genuinely undefined repeated-root derivative. Exports should retain the case identifier, binary coefficients, chosen method and assessment. A geometric collision interpretation would require additional interval and geometry checks and was not tested here.

## Scope and source

The cases are deliberately constructed, not sampled from a deployment population. No population confidence interval is claimed. Residual and condition scores are heuristics, not certified error bounds. The stable control is particularly strong for this quadratic setting; the result does not establish an advantage for general polynomial solvers, physical simulations or automatic differentiation systems.

Daniel Johnson and Ronald Fedkiw, *Addressing Discontinuous Root-Finding for Subsequent Differentiability in Machine Learning, Inverse Problems, and Control*. The read source is the 79-page May 16, 2023 author preprint at https://physbam.stanford.edu/papers/stanford2023-04.pdf. The faculty homepage separately lists the 2024 journal publication. All pages and 46 figures were reviewed; figures were interpreted qualitatively, not digitized. The study protocol and code were frozen before numerical collection at commit 79d5dce2581b81b961ed7dc73db366c478fb800d.
