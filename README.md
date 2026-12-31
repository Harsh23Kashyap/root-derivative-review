# Root / derivative review

[Open the interactive study](https://harsh23kashyap.github.io/root-derivative-review/)

A saved-computation review desk after Johnson and Fedkiw's discontinuous root-finding work. Inspect 1,920 authored quadratic cases, Newton trajectories, represented coefficients and derivative assessments.

Condition-priority recomputation leaves 590 failures versus 730 for residual priority at the same 25% budget, with 415 fixes and 275 regressions. The stable binary64 control has zero failures. This is a finite-grid diagnostic, not a general solver advance.

Read FINDINGS.md for the first-run priority-precision deviation and independently checked correction. Original measurements remain unchanged. The separate corrected arithmetic selects the identical cases.

Run `python3 scripts/check_saved.py`, `python3 scripts/build_site.py`, then `python3 -m http.server 8000 --directory _site`. Study reproduction needs NumPy, mpmath and PyTorch; the website and saved-evidence checks use no third-party runtime dependencies. `study/collect.py` preserves the first-run arithmetic; `study/review_priority_arithmetic.py` records the separate correction.

Source paper: https://physbam.stanford.edu/papers/stanford2023-04.pdf . Source authors retain their research attribution. No upstream implementation or paper PDF is redistributed.

Native local checks covered desktop/390px layout, case selection, fix/regression filters, note retention, finite playback and the export action. The browser exposed no download path, so exported-file contents remain unverified. Spoken screen-reader use, operating-system reduced motion and a complete interaction matrix are not claimed.
