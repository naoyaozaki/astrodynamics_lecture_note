# Interactive Makie results

These viewers use actual outputs of the Astrodynamics classroom notebooks. **WGLMakie + Bonito** provide the interactive HTML; **CairoMakie** generates the PNG and PDF fallback from the same data and plotting function. GLMakie is not required, so no native graphics window or GPU runtime is needed.

## View

Download an HTML file and open it in Chrome or Edge. Images, JavaScript, plot data, and recorded slider states are embedded in the file. No Julia server, Colab connection, or separate asset folder is needed to use the exported viewer. The closing lecture exercises now embed the three mission-design viewers below; the four original viewers remain available as foundational examples. PDF slides show the corresponding CairoMakie image.

| Viewer | Control | Meaning |
|---|---|---|
| `hohmann.html` | Final circular radius | Transfer geometry, total delta-v, flight time, and remaining mass |
| `propagation.html` | Perturbation direction and magnitude | Earth-centered trajectory and X/Y/Z displacement relative to the reference |
| `correction.html` | Corrections applied, 0–3 | Endpoint offset and error from an independent state-only propagation |
| `dp.html` | Cost of B → E | Optimal route, cost-to-go at each node, and total cost |

These are **stored computed cases**, not a solver running in JavaScript. To change other inputs, rerun a notebook and export again. The graph can have tied optimal actions; its displayed route follows the notebook's deterministic tie-breaking order. The trajectory examples use illustrative Earth-centered inertial initial states and no calendar epoch; axis units and equal spatial scaling are preserved. They are not dated flight designs.

## Regenerate locally

Use Julia 1.12.6 with the committed `Project.toml` and `Manifest.toml`, plus Python with the classroom requirements and `nbformat`:

```sh
python export_results.py /path/to/notebooks/astrodynamics results.json
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. render.jl results.json output
```

The Python exporter executes the original computation cells and preserves their parameters, tolerances, and nonlinear checks. It adds comparison cases for visualization. No trajectory optimization is performed. The committed JSON provides the exact inputs to the committed HTML and static figures.

For long workstation builds, use a named GNU screen session and a log, for example:

```sh
screen -dmS orbit-makie sh -c 'julia --project=. render.jl results.json output > render.log 2>&1'
screen -r orbit-makie
# Detach with Ctrl-A, then D. Inspect render.log for EXPORTED messages.
```

Do not start a duplicate job while the same named session is running. To resume after a failed export, resolve the error and run the same command; outputs are regenerated.

## Export changed results from Colab

Each of the four classroom notebooks now ends with an optional Makie section:

1. Run the calculation with your chosen inputs.
2. Run the JSON export cell. It writes the current results and comparison cases.
3. To generate HTML inside the notebook, set `RUN_MAKIE_EXPORT = True` and run the final cell. It installs Julia 1.12.6 and the pinned Makie environment, then writes HTML, PNG, and PDF to `makie_output/`.
4. Download the HTML using Colab's Files sidebar. The notebook also attempts an embedded iframe preview.

The first Julia setup and compilation take several minutes and require internet access. This optional step is disabled by default so **Run all** remains suitable for the short classroom exercises. The required Julia source and environment files are included in each notebook; no private-repository download or credential is needed. The export cell can also produce only JSON for local rendering.

## Validation boundary

The classroom computations, JSON export, Julia renderer, CairoMakie images, and offline browser interactions were checked locally. The optional Julia installation and iframe preview inside **hosted Google Colab have not been executed**. If Colab restricts the iframe preview, use the downloaded HTML. The static PDF is a fallback for browsers without WebGL.

References: [WGLMakie export and recorded states](https://docs.makie.org/stable/explanations/backends/wglmakie), [JuliaPkg Python interface](https://github.com/JuliaPy/pyjuliapkg).

## Closing mission-design viewers

The current closing slides embed `geo.html` (Part 1, 75), `midcourse.html` (Part 2, 59), and `primer.html` (Part 3, 75). These extend the original analytical, STM and DP examples. See [models, default answers, rebuilding and validation](missions/README.md).

The current Part 3 closing viewer is primer-vector rendezvous. [Indirect-method model and verification](primer/README.md). The orbit-tour viewer remains available as an optional example.
