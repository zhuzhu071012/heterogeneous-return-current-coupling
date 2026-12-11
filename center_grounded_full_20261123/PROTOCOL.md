# Grounded center-tap comparison, 2026-11-23

User-authorized recalculation: 1 MHz--2.5 GHz, 100 equally spaced frequencies; AA, CC, AC, CA boards; DM and CM excitation; direct FEKO, DG-MTL, GI-MTL. All new solves and parameter calculations run on DESKTOP-730NDTB. Old floating-port results are not reused.

Geometry is frozen from the grounded pilot: four PEC wires of length 200 mm/radius 0.55 mm at height 4 mm, pair separation 20 mm and intrapair separation 2.2 mm. Board is 240 x 120 mm with SK3 conductivity/thickness 1.3 mm, Al 3.5e7 S/m and scalar effective CFRP 16500 S/m. The x=120 mm material seam is ideally conducting and conformal, without a contact resistor. Each endpoint has two separate 50-ohm loaded 1.1 mm arms meeting at N, and a 4 mm unloaded vertical wire from N to a real plate vertex; arm and ground-lead radius 55 um.

Sources at the two driven-near arms: DM=(-0.5,+0.5) V, CM=(+0.5,+0.5) V. Mode definitions: Vd=Vupper-Vlower, Vc=(Vupper+Vlower)/2, Id=(Iupper-Ilower)/2, Ic=Iupper+Ilower. Peak-phasor available source power is 1.25 mW in both cases.

FEKO baseline M2: 4 mm x 2 mm conformal plate grid, 7200 triangles, 64 main-wire segments, 3 segments per arm/ground wire. All frequency points are direct solutions, without frequency interpolation. Two active source basis columns of an eight-port S request may be used, only after comparison against direct DM/CM pilot solves; six receiver ports remain loaded 50 ohms. Other six S columns are NOT computed and are not represented as a complete S matrix.

Observable: loaded-feed-gap voltages combined into modes, divided by actual driven feed-gap modal voltage. In particular this is not an absolute main-wire-to-plate CM voltage. V=(I+S)e/2 for the two-source S-basis reconstruction with uniform 50-ohm references. Transfer phases and complex errors are retained, including near cancellations.

MTL: two 100 mm spans, original section matrices, complete transformed-state retention. Four explicit N nodes, eight 50-ohm arms, four ground branches. Baseline ideal endpoint and an unfitted geometry-L approximation are both saved. Endpoint-L uses uniform-current Neumann integrals regularized by the physical radius and a PEC image. It omits terminal capacitance, retardation and coupling to the longitudinal core; its use on CFRP is an approximation. It is not a validated broadband endpoint extraction.

DG retains the legacy 1 milliohm floating transverse end-star, and injects the point contact into adjacent ground filaments by linear interpolation. This is a stated approximation of transverse return-current closure; it does not independently resolve local plate spreading. GI uses its distributed ground-return impedance, not a spatial finite-plate ground solution. The 20 mm plate overhang at each end is absent from these two-section MTL cores.

Do not equate FEKO normal exit/no warnings with spatial convergence. Any selected finer mesh checks must be reported separately; 100-point sampling is insufficient to certify the depth or exact location of an arbitrarily narrow GHz notch. No LC, material, delay, source or terminal values are fitted to FEKO.
