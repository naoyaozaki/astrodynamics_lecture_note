# MMX-inspired Phobos rendezvous staging design

Source: Ozaki et al., *Trajectory Design of Martian Moons Exploration Mission*, 2018 conference preprint, [Jxiv 770](https://doi.org/10.51094/jxiv.770), Fig. 2, Sections 2.1–2.2, Appendix A.1. The paper distinguishes three-burn bi-elliptic Mars capture, co-orbit phase adjustment, and later QSO operations. This example resolves a new three-burn rendezvous staging calculation; it is not a reproduction of the paper's Table 1 or an operational MMX trajectory.

## Model and requirements

- Mars point-mass gravity: 42828.375214 km³/s²; reference radius 3389.5 km.
- Circular Phobos orbit: radius 9376 km. Mars-centered inertial xy plane is the idealized Phobos orbit plane, not ECLIPJ2000. No absolute epoch or planetary ephemeris is used; event times are relative to MOI-1.
- Paper-inspired geometry: 500 km capture periapsis altitude, 40-Mars-radius apoapsis ceiling, three burns, Isp 325 s.
- Chosen teaching inputs: incoming excess speed 2.6 km/s, asymptote declination 20 degrees, mass 2000 kg, fixed target phase 8 degrees beyond the analytic seed, staging point 100 km along the orbit behind Phobos. The chord distance is 99.9995 km in the ideal geometry. The incoming-plane inclination is derived from the paper's Appendix A.1 geometry (25.833 degrees).
- Arrival position and velocity match the **staging point**, not Phobos's center. Relative velocity is zero in the ideal rotating frame; the inertial velocity difference from Phobos is nonzero because of the spatial separation. Real QSO operations are not modeled.

## Formulation and numerical evidence

Direct Single Shooting with SciPy SLSQP retains the explicitly requested teaching/Colab method. This is not standard MSJL/SNOPT optimization. Nine variables: speed after the first tangential capture burn, two 3-D burn vectors, and two coast durations. Six equality constraints match the moving staging-point state. Periapsis/apoapsis constraints use exact osculating Kepler elements of both full ellipses. Numerical bounds keep the search near the bi-elliptic seed: each coast is 85–105% of its nominal half-period, burn components are bounded by 0.6 velocity units, and the post-capture speed lies within 0.04 velocity units below the nominal value. These bounds define a local teaching problem, not a global architecture search.

One 18-iteration SLSQP run met the predeclared validation thresholds (position <0.1 km; velocity <0.01 m/s; orbit-bound violation <1e-6 length units), so no additional reoptimization was needed. Objective: total of all three burn norms. The 40-Mars-radius apoapsis limit is active. The fixed capture periapsis also lies at the altitude bound.

Computed duration 159.7697 h; burns 738.017, 99.175, 786.843 m/s; total 1.624035 km/s; final mass 1201.525 kg. The analytic seed misses the staging point by 1308.073 km. Independent RK45 propagation (versus DOP853 in the solve) gives 0.530 m position error and 0.000088 m/s velocity error. A one-period post-arrival coast checks nearly constant separation in the same ideal model. These residuals measure numerical consistency, not flight navigation accuracy. Phobos gravity, Mars J2, finite burns, navigation, safety corridors, and QSO stability remain unresolved.

## Reproduction

1. `python solve.py` solves and exports `result.json` (NumPy/SciPy).
2. `julia --project=. render.jl result.json figures` exports CairoMakie PNG/PDF figures.
3. `python build_html.py` builds `preview.html`, with trajectory-time controls and two CairoMakie views.

Notebook `14_phobos_rendezvous.ipynb` exposes the same numerical functions and exports JSON only. It was executed top-to-bottom (13 cells). Rendering and HTML code remain separate. The same trajectory samples drive the animation's curve and marker.

Long jobs: GNU screen sessions `aizu-phobos-compute`, `aizu-phobos-notebook`, `aizu-phobos-figures-final`. Reconnect with `screen -r NAME`, detach with Ctrl-a d; inspect preserved solve/notebook/render logs before resuming. Run from a completed saved result to render again without rerunning optimization.

## Incoming hyperbola
The figure and HTML now include the inbound two-body hyperbola from 60,000 km Mars-centered radius to MOI-1. It uses the same 2.6 km/s excess speed, 500 km periapsis altitude, and incoming-plane inclination as the optimized capture problem. Hyperbolic anomaly defines both position and time; the arrival position is continuous at MOI-1 and the velocity changes by the capture impulse. Negative event times precede MOI-1. The curve and animated marker use the same samples.
