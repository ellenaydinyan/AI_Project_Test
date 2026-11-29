# Deliverable 2 requirements traceability

Based on Deliverable 2 sections 1–2 and the Deliverable 3 course rubric.

| Commitment | Implementation | Verification |
| --- | --- | --- |
| Symmetric Euclidean TSP with fixed depot and a closed trip | `src/tsp.py`, `src/visualization.py` | `tests/test_tsp.py`, closure assertion in `tests/test_search.py` |
| Steepest, first-choice and random-restart hill climbing | `src/hill_climbing.py` | Full-scan, randomized first-improvement, local-minimum and restart-budget tests in `tests/test_search.py` |
| Simulated annealing, geometric cooling, editable parameters and best-found return | `src/simulated_annealing.py`, Run settings | Acceptance, cooling, reproducibility and best-found assertions in `tests/test_search.py` |
| Swap and 2-opt | `src/neighborhoods.py` | Move validity, uniqueness and delta equivalence tests in `tests/test_tsp.py` |
| Seeded random and nearest-neighbor starts, exact shared start between methods | `src/initialization.py`, `src/ui/state.py` | Starting-tour and pairing tests in `tests/test_tsp.py`, `tests/test_experiments.py` |
| Generate, edit, save and reload maps of up to 200 total locations | Playground and `src/maps.py` | Round trips and adversarial uploads in `tests/test_tsp.py`. AppTest covers point editing and map state. The editor uses selection and numeric coordinates in place of the proposed click/drag interaction. |
| Play, pause, step, seek and speed controls with explanatory decisions | Algorithm Explorer and recorded frames | Search replay invariants and AppTest controls. Large traces are sampled to bound memory. |
| Changed edges, accepted worsening moves and restart markers | `src/visualization.py`, Algorithm Explorer and comparison progress plots | Demo tests verify a longer move and subsequent improvement, and restart tests verify real boundaries. |
| Same-instance comparison, current/best distance graphs and SA temperature | Compare Algorithms | AppTest verifies same-batch comparison and chart creation. Decision tests verify current/best separation and cooling values. |
| Start/final distance, improvement, runtime, evaluations, accepts, worse accepts, exact gap and hit rate | `src/metrics.py`, comparison and experiment pages | Formula, unavailable-data, timing and benchmark checks in `tests/test_experiments.py` and `tests/test_search.py`. Python `perf_counter()` implements the requested timing change. |
| Exact optimum through 12 total locations | `src/held_karp.py` | Brute-force agreement through eight and configured-cap tests in `tests/test_tsp.py` |
| Thirty maps, ten paired trials per map, shared budget, warm-up and timed runs | `experiments/run.py`, `src/experiments.py`, `data/` | Full coverage, seed and pair checks in `tests/test_experiments.py`, with 1,200 delivered rows. |
| Method descriptions, TSP context, step log and local-minimum explanation | Learn and About and Algorithm Explorer | Page and verified scenario checks in `tests/test_app.py` and `tests/test_search.py` |
