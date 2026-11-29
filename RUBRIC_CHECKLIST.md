# Deliverable 3 rubric checklist

Presentation on Saturday, December 5, 2026. The evidence below maps to the course rubric and leaves scoring to the instructor.

| Rubric criterion | Points | Evidence |
| --- | ---: | --- |
| Correctness and functionality | 30 | All four methods return valid closed tours within their configured evaluation ceilings. Pytest checks the depot return edge, unique moves, accepted transitions, restart accounting and six supported input sizes up to 200 locations. AppTest exercises map generation, coordinate editing, depot changes, clearing, example reset and the search buttons. |
| Informative visualization | 20 | Algorithm Explorer replays real candidate decisions, accepted longer moves, and stop reasons. Changed links are highlighted. Comparison charts show current and best distance on separate axes against evaluations, with an annealing temperature chart and restart boundaries. Storage is bounded by sampled frames on larger searches. |
| Evaluation and comparison | 25 | The same map, start, neighborhood and evaluation ceiling are passed to each selected method. Comparison reports returned distance, improvement, time, evaluations, accepted moves and exact gap when available. The benchmark contains 1,200 measured rows and paired summaries. Held–Karp is verified against brute force. |
| Interface and usability | 10 | Five pages with shared settings and persistent per-session map state. The Plotly map supports pan, zoom and label visibility. The map editor uses a point selector and coordinate fields. Stale results are suppressed until the active configuration is run. |
| Demonstration and understanding | 15 | Four seeded scenarios are verified in the test suite. Scenario C records a longer move at evaluation 2 and the first new best at 3. The demo guide includes a six-minute walkthrough, offline instructions, expected questions and a team contribution template. |

## Validation references

- [Test suite](tests/) covers model, local search, exact optimization, metrics, benchmark data and Streamlit sessions.
- [Project status](PROJECT_STATUS.md) records completed local and browser checks.
- [Demo guide](DEMO_GUIDE.md) contains the presentation walkthrough.
- [Requirements traceability](REQUIREMENTS_TRACEABILITY.md) records implementation locations and documented limits.
