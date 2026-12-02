"""Supplementary budget experiment for the final report.

Reruns the 50-, 100- and 200-location benchmark maps with three paired trials per map
at budgets of 80,000, 320,000 and 1,000,000 evaluations. Annealing's cooling is refitted
to each budget. Run with: python -m experiments.budget_sweep --output data/budget_sweep
"""

import argparse
from pathlib import Path

import pandas as pd

from src.experiments import BENCHMARK_SETTINGS, budget_settings, map_suite, run_experiments

BUDGETS = (80_000, 320_000, 1_000_000)
SIZES = (50, 100, 200)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/budget_sweep"))
    parser.add_argument("--trials", type=int, default=3)
    args = parser.parse_args()
    maps = [m for m in map_suite() if len(m.instance.points) in SIZES]
    frames = []
    for budget in BUDGETS:
        settings = budget_settings(BENCHMARK_SETTINGS, budget)
        frame = run_experiments(maps, args.trials, settings, separate_timing=False,
                                on_map_done=lambda map_id, b=budget: print(f"{b:,}: completed {map_id}", flush=True))
        frame["budget"] = budget
        frames.append(frame)
    args.output.mkdir(parents=True, exist_ok=True)
    pd.concat(frames).to_csv(args.output / "budget_sweep.csv", index=False)
    print(f"Wrote {sum(len(f) for f in frames):,} runs to {args.output}.")


if __name__ == "__main__":
    main()
