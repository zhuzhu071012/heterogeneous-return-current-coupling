# 2026-11-16 full200 finiteCFRP FEKO — RUNNING

User explicitly removed runtime limits and requested the complete200-point scan to10GHz. This newly authorizes work beyond the prior closed recovery campaign. Do not restart old campaigns or duplicate this controller.

Server: `F:/CodexResearch/rotgerink_feko_full200_10ghz_20261116`.
Controller: `run_sweep.py`, launched through `launch.ps1`, foreground SSH tool session27708. Native server `state.json` and per-frequency launch/result logs are authoritative. Read-only watch/monitor scripts may be used safely. Do not kill its SSH/controller session merely because it runs longer than earlier budgets.

-200 logfrequencies0.1MHz–10GHz, finite1.8m×1mCFRP paper reconstruction; original PEC four-wire geometry/material/three-segment bridge/100Ω differential endpoints unchanged.
-No field or export wall-clock cutoff. Native iterationlimit5000, residual1e-6, doubleprecision, MLFMM0.35λ boxes for larger meshes. DirectMoM at the frozen small-mesh threshold. Resourceguards remain, and unrelatedANSYS jobs are untouched.
-Eight field workers maximum (2lower/6higher frequency). At startup853GiB memory and189GiB disk free,192physicalcores, no activeFEKO job.
-All200finite-sheet frequencies are new solves under the selected strict settings. Reuse frozenMTL at exactmatching200indices and existing free-space200outputs. The previous loose10GHz response is not substituted for strict completion.
-`responses.csv` is written incrementally only after native accepted completion and four-load export verification. Do not interpolate missing frequencies or label partial results a complete curve.
-Need follow through to full output, inspect actual failure if any, archive/hash evidence, plot NEXT/FEXT and MTL differences, report runtime/resources and numerical/physical limits. No Git push requested.
