# Direct Single Shooting: Earth–Mars encounter

The current Part 3 exercise uses a Sun-centered coplanar two-body model, fixed 350-day flight, arrival position at 1.524 au and 150 degrees from departure, and free arrival velocity. Planet phases are selected for the endpoint, without a calendar ephemeris or capture maneuver.

Four decision variables are two planar impulse vectors. The spacecraft is propagated from its initial state, then given a DSM and propagated to arrival. Intermediate states are never optimization variables. The objective is the sum of both impulse magnitudes, with two equality constraints on arrival position. All costs use heliocentric departure excess speed rather than a parking-orbit burn.

This educational, self-contained Colab example explicitly implements **direct Single Shooting with SciPy SLSQP**, not standard MultipleShooting.jl/SNOPT. The separate production multiple-shooting workflow is outside this exercise. Impulse-component bounds of ±1 canonical velocity unit are numerical bounds and are verified inactive. No adjoints are integrated.

## Reproduce

Run `python single_shooting.py` (NumPy/SciPy) to write `single_shooting_results.json`. Run `julia --project=. render.jl single_shooting_results.json figures` with Julia 1.12.6 and the committed environment, then `python build_html.py`. Open `single-shooting.html`; the selector compares stored cases and does not rerun the optimizer.

Notebook 11 contains the computation and JSON export only. Its cells were executed top-to-bottom in a fresh local Python kernel. Hosted Colab execution is not claimed. CairoMakie renders the static figures; the separate HTML builder packages them for case selection and enlargement.

For longer runs use a named GNU screen session, preserve a log, reconnect with `screen -r NAME`, and detach with Ctrl-A D. Inspect the log for `EXPORTED single shooting`. Check for an existing job before resuming the command.

## Returned-solution validation

All three SLSQP runs terminated successfully. Each returned point is checked for scaled arrival residual below 1e-8, inactive decision bounds, and no material cost increase over the feasible reference (canonical tolerance 1e-7). Independent state propagation uses RK45 at rtol 2e-12 versus DOP853 at rtol 2e-10 in the optimization; each independent arrival miss is below 1 km. Coast energy variation is below 1e-8 in canonical units, checked separately on each side of the burn. This is a same-physics numerical check, not a higher-fidelity mission validation. No global-optimality claim is made.

| Prescribed DSM day | Departure ΔV (km/s) | DSM ΔV (km/s) | Total ΔV (km/s) | Saving (m/s) | Independent miss (m) |
|---|---:|---:|---:|---:|---:|
| 70 | 10.9398 | 0.1448 | 11.0846 | 0.59 | 35.99 |
| 122.5 | 10.1023 | 0.9548 | 11.0571 | 28.11 | 41.14 |
| 175 | 11.0852 | approximately zero | 11.0852 | approximately zero | 62.65 |

Departure-only reference: 11.085223 km/s. The unsmoothed norm is nondifferentiable at zero; interpret the almost-zero-DSM case as numerically indistinguishable from the reference. Different initial guesses or finer optimization of maneuver time can yield other local solutions.
