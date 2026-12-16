# Root and gradient review — prospective protocol

This protocol is prepared before scientific measurement. The source is Johnson and Fedkiw's79-page author preprint, May16,2023, linked from the author's Stanford homepage under the2024JCPcitation. This is a numerical equation-level reproduction and extension, not the full cubic optimization study or a physical collision dataset. Source reading and46figure review are recorded separately.

## Question and fixed primary comparison

At an equal25%high-precision recomputation budget per base precision, does a roundoff-aware derivative-conditioning priority produce fewer wrong/unavailable root derivatives than residual-only priority? A stable binary64closed-form quadratic solver is a strong secondary control. No new theorem, calibrated probability, universal accuracy guarantee, or general autodifferentiation-failure claim.

The primary response for each case is whether the returned dc derivative has relative complex-norm error>1%against an80-decimal-digit oracle for the actual represented input coefficients. If the represented polynomial has a repeated root, its derivative is undefined: a finite answer is a failure, and an explicit unavailable answer is correct. If the represented root is simple, an unavailable answer is a failure. Thus rejecting all cases cannot win. Aggregate paired failure difference condition-policy minus residual-policy across the full1920-case deterministic census. Also show each960-case precision stratum separately, all raw cases, escalation lists and abstentions. No population confidence interval or significance test for this authored finite grid.

## Fixed cases

Centers z=-4,-1,0,1,4,16; half-gaps g=2^-j for j=0,2,...,30; positive leading scales a=2^k for k=-24,-12,0,12,24; intended real and complex-conjugate pairs; base dtype binary32/binary64. Coefficients a, b=-2az, c=a(z²-g²) for real and a(z²+g²) for complex are first formed as exact rational fractions, then converted to binary64 and optionally binary32. Save intended fractions and actual float.hex values. Total6*16*5*2*2=1920cases. No outcome-based exclusions/replacements. The exact actual represented coefficients, not intended center/gap, define oracle roots and derivatives. Intended/represented regime disagreement is separately reported.

## Base candidate and reproducibility

CPUonly, one Torch thread, NumPy/PyTorch/mpmath versions recorded. No model inference or GPU use. Complex Newton starts at -b/(2a)+1+0.1i, using the base dtype and20iterations, no epsilon or convergence-dependent branching. Keep nonfinite outputs as unavailable. Save both backpropagated dc derivative and the source-equation implicit estimate -1/(2at+b); the latter is the base answer used by both policies. This is an equation-level implementation, not a claim of author code execution. Branch target is the larger real root or positive-imaginary complex root. A wrong branch's derivative is compared to that specified target, not rematched favorably.

## Policies and controls

All priority calculations use binary64arithmetic on saved base candidate and actual coefficients, without oracle results. Let magnitude_scale=|a||t|²+|b||t|+|c|, residual=|at²+bt+c|, gamma16=16u/(1-16u), u=half machine epsilon of base dtype. Residual-only ranks residual/magnitude_scale. Proposed priority ranks 2|a|(residual+gamma16*magnitude_scale)/|2at+b|². Nonfinite/missing or zero problematic denominator receives+infinity. These are priority proxies, not rigorously directed-rounding certificates. Ties lexical caseID. Exactly240cases per dtype escalated to a fresh80-digit solve; no new cases or iterations after outcomes. Random-budget control uses NumPydefault_rng seed2026121608 independently for sorted cases per dtype. Also report base implicit, base backpropagation, stable64closed-form/implicit, and all80-digit reference controls. Do not hide a stronger baseline that removes the proposed policy's advantage.

The oracle uses actual binary coefficients exactly via their float values at80decimaldigits. It computes discriminant/complex square root analytically, plus target root(-b+sqrt(D))/(2a), derivative-1/sqrt(D), with NoneforD=0. Each escalated policy genuinely recomputes the selected cases rather than reading cached oracle answers. Ground truth and policy execution are separated in code and timing. Repeated-root undefined is not replaced with the paper's bounded optimization surrogate.

## Source equation reproduction

Separately reimplement the Figure1equation t²+c=0 with t0=1, binary64, c=-10^-k, k=0,.25,...,30, at7/20/50Newtoniterations. Compare actual backpropagation, source implicit estimate and high-precision derivative for representedc. Save roots, derivatives, errors and counts. The initial guess, grid and environment are ours because exact author arrays/settings are not released in the material inspected; call it an equation-level reproduction, not pixel-identical figure replication. No measurements used to choose primary grid/budget.

## Stops and review application

One collection attempt, refusal to overwrite first-results,900-second wall-time limit, retained failures. Hash this protocol, case file, collector and all source-reading receipts before execution; commit before sampling. Independent checker must recompute oracle classification and summary from raw saved values. No tuned rerun or policy/budget changes on outcomes. A useful site will show saved root/derivative cases, actual numerical iteration traces, policy selections and review exports. It will distinguish mathematical roots from verified physical collisions, exact derivatives from clipped search directions, and finite authored diagnostics from real-world validation.
