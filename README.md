# Delivery Route Optimization Lab

An interactive symmetric Euclidean Travelling Salesperson Problem lab for **CS246/346 Artificial Intelligence**, American University of Armenia, Fall 2026.

Roman Ghukasyan · Elen Aydinyan · Levon Hakobyan · Rafayel Torosyan  
Live presentation on **Saturday, December 5, 2026**

Build a map, choose one shared initial tour, and compare steepest, first-choice and random-restart hill climbing with simulated annealing. Replay decisions, view both current and best-so-far routes, and check small instances against an exact Held–Karp reference. Distances are abstract coordinate units.

## Run locally

From the repository root, using Python 3.12 on Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS or Linux:

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit, typically `http://localhost:8501`. The application, its maps, Plotly charts and bundled results work offline after dependency installation. It uses no secrets, external data service or map tiles.

## Explore the lab

| Page | What you can do |
| --- | --- |
| Route Playground | Load one of four scenarios, generate or edit a 5–200-location map, change the depot, import or export JSON/CSV, and run one or more methods. |
| Algorithm Explorer | Play and pause saved traces, step or seek through evaluations, and switch among current, best-so-far, initial and returned routes. |
| Compare Algorithms | Compare methods on the same map and start, inspect routes and stopping reasons, and review quality, runtime and evaluation counts. |
| Experiments and Insights | Explore 1,200 genuine benchmark rows, run smaller experiments, compare paired results, and export CSVs or interactive offline charts. |
| Learn and About | Read the model, move rules, pseudocode and metrics used in the lab. |

The map editor uses a location selector and X/Y fields. Use Plotly’s map controls to pan, zoom or reset the view. The first point added to an empty map becomes the depot.

## Tests and experiments

With the environment created above, run these commands on Windows. On macOS or Linux substitute `./.venv/bin/python`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m experiments.run --output data --plots
.\.venv\Scripts\python.exe -m experiments.run --quick --output .local\quick --plots
```

`data/benchmark.csv`, `summary.csv`, `paired_vs_steepest.csv` and `methodology.json` contain the recorded full benchmark. The optional offline HTML export embeds Plotly. Runtime varies with hardware and system load. The full run evaluates 30 maps at five sizes, with 10 paired trials per map and an 80,000-evaluation ceiling per method. [Methodology and implementation decisions](IMPLEMENTATION_NOTES.md)

## Deploy to Streamlit Community Cloud

1. Create a GitHub repository and push this project to its `main` branch. If starting from this workspace without Git metadata, use these commands after creating an empty GitHub repository. Replace the URL with your repository's clone URL.

   ```bash
   git init -b main
   git add .
   git commit -m "Build Delivery Route Optimization Lab"
   git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
   git push -u origin main
   ```

2. Sign in to Streamlit Community Cloud with access to that GitHub repository. Select **Create app**, then **Yup, I have an app**. [Community Cloud workspace](https://share.streamlit.io/)
3. Enter your repository, branch `main`, and main file path `app.py`. In **Advanced settings**, select **Python 3.12**, leave secrets empty, and save.
4. Select **Deploy**. After it loads, open **Route Playground**, run scenario A, and confirm results appear in **Compare Algorithms**. [Official deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

The entry point is `app.py`. Runtime dependency pins are in `requirements.txt`, and the theme and upload cap are in `.streamlit/config.toml`. Reference PDFs stay local under `project_docs/`.

## Project handoff

- [Demo guide](DEMO_GUIDE.md) covers the December 5 walkthrough and offline setup.
- [Requirements traceability](REQUIREMENTS_TRACEABILITY.md) maps Deliverable 2 commitments to the implementation and checks.
- [Rubric checklist](RUBRIC_CHECKLIST.md) records evidence for all five Deliverable 3 criteria.
- [Project status](PROJECT_STATUS.md) records the results and remaining handoff.
