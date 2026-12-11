# 10 GHz finite CFRP solver recovery, 2026-11-16

User explicitly requested explaining non-convergence and attempting to obtain 10 GHz results. Reuse the authorized server, separate directory, preserve the original failed run.

Original run stopped at 900.95 s, not an out-of-memory exception or maximum-iteration failure. It completed only 10/500 BiCGSTAB iterations, normalized residual fluctuating 0.93–1.35, final1.19424 versus requested0.003. Native allocation8.341 GB. This documents slow iterations and early stagnation, not a proven physical cause or impossibility of eventual convergence.

Keep the exact original PRE geometry/material/excitation/load cards and identical521472-triangle CFM; 950segments per main wire,3per bridge. All solving is on server. No MTL updates or fits.

Controls:
1. `double`: double matrix precision, default0.23-wavelength MLFMM boxes and sparse LU preconditioning; residual target1e-6,500iterations,3600s,150GiB process-tree cap. The tighter residual changes the termination test, not the pre-convergence iterate trajectory.
2. `box035`: same double precision and target, only MLFMM box size increased to0.35wavelength. The native FM card is exported by installed CADFEKO2020 rather than guessed. Physical surface/wire mesh unchanged; boxing and sparse near-field/preconditioning structure change. Same caps.

At most two single-core field jobs. Available physical memory exceeded800GiB before starting. Other HFSS jobs are left untouched. Stops must verify owned PID/create-time/command. Successful iteration convergence is not spatial convergence or thin-sheet model validity; record any warnings, complex outputs and controls separately.

The installed2020 MLFMMSolverSettings API has box-size and integration controls but not the newer additional-stabilisation API option. No newer-version flag is silently injected. Larger boxes and double precision are documented solver controls; their success would identify numerical sensitivity, not establish material modelling accuracy.

## Adaptive solver change

Double precision BiCGSTAB reproduced the original early residual trajectory rather than reducing it. It was stopped with PID/create-time/command checks and replaced with RGMRES on the same0.23-box, double-precision,1e-6-target input. The CG12 selector from the original FEKO manual was first confirmed against native2020 output in a30.21s 1GHz control. That control agreed with archived BiCGSTAB double results to max0.0122% complex load-current difference and0.000784dB. This small control temporarily occupied a third single core; the large jobs remain at most two. No statement that one iteration method must converge is assumed. Both alternative solvers are observed to completion or the same3600s cap. Original geometry/material/terminal lines remain byte-identical after excluding only numerical-control cards.

Default-box RGMRES restart residuals grew2.88→25.88→58.98. This run was stopped with the same ownership checks, and replaced with RGMRES using the0.35box. This last combination tests the observed useful preconditioner change together with the previously1GHz-checked alternative solver. The two completed-control files remain available. No additional mesh or frequency scan is scheduled. Maximum two large simultaneous jobs and same150GiB/3600s initial caps.

## Bounded extension of the improving run

The BiCGSTAB0.35 run reduced the residual below0.005 before its initial3600s cap, after a prolonged plateau. Its existing field process was therefore retained and the cap extended to10800s (150GiB unchanged). `extend_running.py` verifies process identities, suspends only this campaign's Python timeout controller, monitors the already-running field process, and resumes the original controller in a `finally` block for normal export/closure. It neither restarts the field solution nor changes its PRE, residual target, or iteration limit. The extension audit records the exact time, residual, and process identities. This is an adaptive increase in computational budget, not an unchanged pre-registered time budget.

The resumed original wrapper may record its obsolete3600s time-budget flag even after a native completed solve; final interpretation must retain that raw record and use the extension audit, native completion, return code and actual residual together. No failed or interrupted iterate is accepted as a port response.

## Separate original-tolerance output control

The0.35-box RGMRES control also failed to make useful progress (five restart cycles, residual still above1), and was stopped with ownership checks. Its slot is reused for `box035_default`: same double-precision BiCGSTAB0.35 physical/mesh input, but the **original paper-extension run's default residual0.003**,5400s cap. This separate exploratory output run attempts to obtain native final port values while the strict1e-6 job continues. It does not relax the strict acceptance criterion: archive metadata and plots must distinguish native completion at0.003 from strict1e-6 acceptance. No interrupted iterate is exported as a completed result. This additional control was decided during execution, and is not described as pre-registered.

The first output-control input erroneously also changed EG's geometric tolerance to0.003. Native FEKO rejected it before iteration (ERROR240,8.06s). Preserve `box035_default` as a setup failure, not a same-geometry field control. The correction is a new named run, `box035_original_tol`: EG geometric tolerance remains1e-6, only CG's residual changes to0.003. An explicit comparison of all EG fields except the final matrix-precision flag prevents recurrence. Independent final collection also checks this fact in every saved PRE, overriding any overly broad earlier `physics_text_identical` metadata in the failed setup.

Final records supersede the progress snapshots: RGMRES0.35 produced a sixth restart report0.73934 before termination, after the fifth observed1.35853. The corrected original-tolerance output completed3329.82s/63iterations/finalresidual0.00296194644. StrictBiCGSTAB0.35 stopped at its10800s extended cap (recorded10802.86s),260iterations/finalresidual3.358092e-6; it did not meet1e-6 and was not exported as a completed port response. All owned field processes and the extension controller have exited. No further budget extension or physical change was made.
