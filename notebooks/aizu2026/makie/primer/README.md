# Primer-vector rendezvous: an indirect-method classroom implementation

Notebook `08_primer_vector.ipynb` replaces the orbit-tour task at the end of Part 3. Slides 73–74 introduce the conditions, slide 75 embeds the Makie comparison, and slide 76 links to Colab. The former DP orbit-tour notebook 07 remains optional; DP/DDP lecture material is retained.

## Mission and model

The chief follows a circular Earth orbit of radius 7000 km. The chaser initially lies 1 km radially below it, with zero relative velocity in the rotating LVLH frame. It must reach zero relative position and velocity at a fixed time. The default dimensionless duration is nT = 5, approximately 77.303 minutes.

Planar Clohessy–Wiltshire dynamics use state [x, y, x′, y′], with x radially outward and y along-track. Time is scaled by 1/n, distance by the separation L, and velocity by nL. The objective is the sum of impulse magnitudes. Initial and final states and time are fixed; the interior burn has two free components and one free time. There are no collision-avoidance, maneuver-size, or finite-duration constraints. This is an idealized nearby-rendezvous design exercise, not an operational flight plan.

Earth is outside the relative-motion plot; its direction is indicated. The chief is marked at the origin. Red arrows show impulse vectors at 0.2 km of plotted length per m/s, not continuous thrust. Units and equal spatial scaling are retained. No calendar epoch is assigned.

## Indirect implementation

With Φ(t) = exp(At), B the impulse-to-state map, and q = x_f − Φ(T)x_0, the two endpoint burns solve E u = q, E = [Φ(T)B, B]. Endpoint burn directions determine a terminal multiplier λ through Eᵀλ = [u_0/|u_0|, u_f/|u_f|]. The primer is p(t) = BᵀΦ(T−t)ᵀλ. The multiplier sign is explicitly chosen so the primer points in the burn direction.

An interior magnitude exceeding one indicates that inserting a burn can improve the two-burn plan. The code then solves three stationarity equations: primer/burn alignment (two components), and zero derivative of primer magnitude at the interior burn (one scalar). Endpoint burns are retargeted for every trial so the full terminal state remains satisfied. A root finder solves these indirect conditions; there is no direct minimization of trajectory cost. This is the user's requested primer-vector method, not a standard MSJL/SNOPT run.

A root alone can be nonoptimal. The implementation checks the complete primer history and quantifies a linear-model primal–dual gap. A bound on the derivative of the primer produces a conservative upper bound U between samples; scaling λ by max(1,U) provides a dual-feasible lower bound on the impulse cost. The reported gap therefore goes beyond checking only grid points, subject to the documented floating-point tolerances. It does not certify the nonlinear orbital problem.

## Default results

| Quantity | Result |
|---|---:|
| Two-burn total ΔV | 3.136349 m/s |
| Two-burn peak sampled primer magnitude | 4.15236 |
| Interior-burn time | 37.213636 min |
| Three-burn magnitudes | 1.984257, 0.330345, 0.087609 m/s |
| Three-burn total ΔV | 2.402211 m/s |
| ΔV reduction | 23.41% |
| Indirect-equation residual norm | about 1.7e-12 |
| Independently propagated linear endpoint norm | about 3.0e-13, dimensionless |
| Continuous primer upper bound | about 1.0001614 |
| Linear relative optimality-gap bound | about 1.61e-4 (0.0161%) |
| Nonlinear two-body arrival miss | about 1.7186 m |
| Nonlinear final relative speed | about 0.000289 m/s |

Nonlinear propagation executes the same impulses after converting them from LVLH to inertial coordinates; it does not retarget them. Its miss distance is a model-validity result, separate from the linear endpoint residual. All three impulses, including endpoint impulses, enter the ΔV total.

## Exercise and extensions

Predict whether two burns are sufficient. Inspect the primer. Run the indirect solve, inspect the extra burn, and report total ΔV, burn time, primer verification and arrival error. Prepared computations and plots keep the basic task within 10 minutes. Optional extensions change nT to 4 or 5.5, or separation to 5 km to reveal the nonlinear-model error. Three burns are not claimed sufficient for arbitrary initial conditions or flight times; failure or a remaining primer violation must not be reported as an optimum.

## Reproduce

The notebook is self-contained and uses NumPy, SciPy and pandas. Default code cells reproduce the computation and show a bundled CairoMakie image and WGLMakie HTML; no Julia installation is needed for this basic comparison. If recomputed results differ from the bundled data, the prepared viewer is hidden. The optional Julia cell exports the current JSON using Julia 1.12.6 and the pinned environment. The HTML replays stored computed cases, not an in-browser solver.

To run the calculation script outside Jupyter:

```python
from pathlib import Path
exec(Path("primer.py").read_text(), {"display": print})
```

Then render with `julia --project=. render.jl primer_results.json output`. For long workstation runs, use a named GNU screen session, first checking for existing jobs; redirect output to a log. Reconnect with `screen -r NAME`, detach with Ctrl-A then D, and check for `EXPORTED primer`. A failed export can be rerun after correcting the error.

## Validation

The notebook was run from a fresh local Python kernel. Checks include analytical STM versus matrix exponential, endpoint agreement with independent ODE integration, all burn-direction conditions, interior-time stationarity, continuous primer bound and a linear dual lower bound. Shorter/longer transfer and larger-separation variants were executed. CairoMakie output and offline HTML interaction were visually checked. Hosted Google Colab installation and iframe display have not been tested; download the HTML if inline display is unavailable.

Sources: [NASA, primer vector in linear relative-motion equations](https://ntrs.nasa.gov/citations/19800019595), [Prussing, primer-vector necessary conditions](https://prussing.ae.illinois.edu/ae508/lgp_chapter10.pdf), [WGLMakie export](https://docs.makie.org/stable/explanations/backends/wglmakie).
