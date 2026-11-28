# Aizu 2026: programming exercises

English Python companions for the three-part astrodynamics lecture on 2 December 2026.

| Notebook | Exercise | Lecture connection | Launch |
|---|---|---|---|
| 01 | Rocket equation and Hohmann transfer | Part 1: 19, 52–55; final exercise 71 (optional 63–69) | [Open in Colab](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/aizu2026/01_hohmann.ipynb) |
| 02 | Orbit propagation and perturbations | Part 2: 10–17; final exercise 56 (optional 54) | [Open in Colab](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/aizu2026/02_propagation.ipynb) |
| 03 | STM and trajectory correction | Part 2: 31–49; final exercise 58 | [Open in Colab](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/aizu2026/03_stm_correction.ipynb) |
| 04 | Dynamic programming | Part 3: 41–54; final exercise 70 | [Open in Colab](https://colab.research.google.com/github/naoyaozaki/astrodynamics_lecture_note/blob/main/notebooks/aizu2026/04_dynamic_programming.ipynb) |

## Run in Google Colab

1. Open a notebook using its Colab link and sign in to Google if prompted.
2. Use a **Python 3 / CPU** runtime. A GPU is not needed.
3. Choose **Runtime → Run all** to reproduce the worked example.
4. Change values in **Parameters**, then run all cells again.
5. Save a copy to Drive if you want to keep your edits. Mounting Drive is not required.

The four notebooks are self-contained: no repository clone, local files, SPICE kernel download, or proprietary optimizer is required. They use NumPy, SciPy, and Matplotlib. A setup cell installs a package only if it is missing. Do not install the legacy repository-wide requirements for these exercises.

## Teaching sequence

| Exercise | In-class activity | What to record |
|---|---|---|
| 01 | Check the hand calculation, then change the outer orbit radius or specific impulse | Two impulses, transfer time, remaining mass |
| 02 | Propagate the reference; perturb each initial velocity component by 1 m/s | Final state, conservation drift, endpoint displacement for each direction |
| 03 | Read the STM; solve for the correction; repropagate and iterate | Delta-v, first nonlinear position error, final independently verified error |
| 04 | Solve the graph by hand first; run the backward recursion; change one edge cost | Cost-to-go, optimal route, and policy at other nodes |

Notebook 02's CR3BP section and notebook 01's Earth–Mars departure section are optional. Notebook 04 is a finite-state graph exercise, not DDP or a spacecraft trajectory optimizer.

## Sources and deliberate changes

Source revision: `6e40690a0d7cd5752725b811e73b95ad0ec3ee08` of `naoyaozaki/astrodynamics_lecture_note`.

| Classroom notebook | Reused material | Changes for this lecture |
|---|---|---|
| 01 | `mars_mission_design.ipynb`, rocket equation and Hohmann/departure formulas | English instructions; Earth-orbit worked example; units, plots, and conservation checks. PyKEP/Lambert/porkchop sections are outside this exercise. |
| 02 | `propagation.ipynb`, two-body and CR3BP equations | `solve_ivp` interface; classroom initial conditions; conservation and velocity-perturbation checks; labeled plots. |
| 03 | `state_transition_matrix.ipynb`, variational equations and maneuver-time sensitivity | Classroom initial speed 3.0747 km/s (not exactly circular); linear solves and conditioning checks instead of determinant tests/inverses; finite differences and nonlinear correction. |
| 04 | Existing DP graph in Part 3, slides 42–48 | New short Python implementation, with exhaustive-path validation. |

The original notebooks remain available. The original `trajectory_optimization.ipynb` uses a Julia kernel and machine-specific SPICE paths; the Python classroom exercises do not rely on it. This integration does not claim that every legacy notebook is now Colab-compatible.

## Verification

All four notebooks were executed from fresh local Python 3.12 kernels; saved outputs are included. Validation environment: NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2. The hosted Google Colab runtime was not used for these numerical checks.

| Check | Default result |
|---|---|
| Hohmann transfer | 2.337 + 1.434 = 3.771 km/s; 5.33 h |
| Reference endpoint | (-42164.322, -359.093, 0.000) km |
| Energy / angular momentum drift | Both below 1e-7 relative error |
| STM velocity block versus finite differences | Relative discrepancy about 3.1e-7 |
| First correction | 46.533 m/s; nonlinear position error 28.498 km |
| After three corrections | Independent state-only endpoint error about 3.8e-6 km |
| Graph cost | 8; route S → B → E → G; verified by enumerating every path |

The worksheets use a 1e-3 km terminal-position tolerance for the default correction example. Numerical last digits can vary across library versions. The original exercise values shown in the lecture are reproduced to their displayed precision, with the linearization-error table and finite-difference accuracy updated to this implementation.

[Lecture repository](https://github.com/naoyaozaki/astrodynamics_lecture_textbook) · [Official Colab guidance](https://research.google.com/colaboratory/faq.html)

## Makie HTML visualization

Each notebook now ends with a JSON export of the current results and an optional Makie export cell. Set `RUN_MAKIE_EXPORT = True` to generate WGLMakie HTML and CairoMakie PNG/PDF. The first Julia setup can take several minutes, so it is disabled during a normal **Run all**. The source and pinned environment are included in the notebook.

[Ready-made interactive viewers](https://github.com/naoyaozaki/astrodynamics_lecture_textbook/tree/main/interactive) · [Local regeneration and Colab instructions](makie/README.md). The 33 default code cells, local Julia rendering, and offline HTML interactions were checked; hosted Colab installation and iframe preview have not been tested.
