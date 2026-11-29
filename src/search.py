"""Shared configuration, runtime measurement and bounded search snapshots."""

from dataclasses import dataclass, replace
from math import ceil, isfinite, ulp
from random import Random
from time import perf_counter
from typing import Literal

from .neighborhoods import Move, Operator, apply_move, moves, swap_delta, two_opt_delta
from .tsp import MOVE_TOL, Instance, Matrix, Tour, distance_matrix, tour_length

STEEPEST = "Steepest HC"
FIRST = "First-choice HC"
RESTART = "Random-restart HC"
ANNEALING = "Simulated Annealing"
ALGORITHMS = (STEEPEST, FIRST, RESTART, ANNEALING)
BUDGET = "Evaluation budget reached"
LOCAL = "Local minimum"
NO_NEIGHBORS = "No distinct neighbors"
TraceMode = Literal["Off", "Sampled", "Detailed"]


@dataclass(frozen=True, slots=True)
class Settings:
    operator: Operator = "2-opt"
    budget: int = 800
    seed: int = 11
    restarts: int = 3
    restart_variant: str = STEEPEST
    temperature: float = 25.0
    cooling: float = 0.985
    minimum_temperature: float = 0.05

    def __post_init__(self) -> None:
        if self.operator not in ("Swap", "2-opt") or not 0 <= self.budget <= 1_000_000:
            raise ValueError("Choose a supported neighborhood and a budget from 0 to 1,000,000.")
        if not 0 <= self.restarts <= 20 or self.restart_variant not in (STEEPEST, FIRST):
            raise ValueError("Choose a hill-climbing variant and 0–20 additional restarts.")
        if not (
            isfinite(self.temperature)
            and 0 < self.minimum_temperature <= self.temperature
            and 0 < self.cooling < 1
        ):
            raise ValueError("Use positive temperatures with Tmin ≤ T0 and 0 < α < 1.")


@dataclass(frozen=True, slots=True)
class Frame:
    algorithm: str
    evaluation: int
    iteration: int
    current: Tour
    current_distance: float
    best: Tour
    best_distance: float
    event: str
    reason: str
    move: Move | None = None
    delta: float | None = None
    temperature: float | None = None
    probability: float | None = None
    draw: float | None = None
    restart: int | None = None
    before: Tour | None = None


@dataclass(frozen=True, slots=True)
class RestartRun:
    index: int
    seed: int | None
    first_evaluation: int
    evaluations: int
    accepted: int
    starting_distance: float
    final_distance: float
    reason: str


@dataclass(frozen=True, slots=True)
class Result:
    algorithm: str
    initial: Tour
    starting_distance: float
    tour: Tour
    distance: float
    final_current: Tour
    final_current_distance: float
    runtime_ms: float
    evaluations: int
    accepted: int
    accepted_worse: int | None
    rejected: int | None
    termination: str
    frames: tuple[Frame, ...]
    stride: int | None
    restarts: tuple[RestartRun, ...]
    best_run: int | None


def move_tolerance(distance: float) -> float:
    return max(MOVE_TOL, 8 * ulp(distance))


class SearchState:
    """Private mutable state owned by one execution."""

    def __init__(
        self, algorithm: str, matrix: Matrix, depot: int, start: Tour, settings: Settings, trace: TraceMode
    ) -> None:
        self.algorithm = algorithm
        self.matrix = matrix
        self.depot = depot
        self.settings = settings
        self.rng = Random(settings.seed)
        self.moves = moves(len(start), settings.operator)
        self.evaluate = two_opt_delta if settings.operator == "2-opt" else swap_delta
        self.start = self.current = self.best = start
        self.starting_distance = self.distance = self.best_distance = tour_length(matrix, depot, start)
        self.evaluations = self.iteration = self.accepted = self.worse = 0
        self.restart: int | None = None
        self.best_run: int | None = None
        self.restart_runs: list[RestartRun] = []
        self.frames: list[Frame] = []
        self.stride = {
            "Off": 0,
            "Sampled": max(2, ceil(settings.budget / 250)),
            "Detailed": max(1, ceil(settings.budget / 500), 2 if len(start) >= 40 else 1),
        }[trace]

    def sampled(self) -> bool:
        return bool(self.stride and self.evaluations % self.stride == 0)

    def accept(self, move: Move) -> Tour:
        before = self.current
        self.current = apply_move(before, move, self.settings.operator)
        self.distance = tour_length(self.matrix, self.depot, self.current)
        self.accepted += 1
        self.consider_best()
        return before

    def consider_best(self) -> None:
        if self.distance < self.best_distance:
            self.best, self.best_distance = self.current, self.distance
            self.best_run = self.restart

    def record(self, event: str, reason: str, **details) -> None:
        if self.stride:
            self.frames.append(
                Frame(
                    self.algorithm, self.evaluations, self.iteration, self.current, self.distance,
                    self.best, self.best_distance, event, reason, restart=self.restart, **details,
                )
            )


def run_search(
    instance: Instance, start: Tour, algorithm: str, settings: Settings,
    trace: TraceMode = "Off", *, matrix: Matrix | None = None
) -> Result:
    """Search a validated shared start. Traced runs use a separate timing pass."""
    from .hill_climbing import first_choice, random_restart, steepest
    from .simulated_annealing import anneal

    algorithms = {STEEPEST: steepest, FIRST: first_choice, RESTART: random_restart, ANNEALING: anneal}
    if algorithm not in algorithms:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    instance.validate_tour(start)
    if matrix is None:
        matrix = distance_matrix(instance)
    depot = instance.depot
    if depot is None:
        raise ValueError("Search requires a depot.")

    def execute(mode: TraceMode) -> tuple[SearchState, str, float]:
        started = perf_counter()
        state = SearchState(algorithm, matrix, depot, start, settings, mode)
        if algorithm == RESTART:
            state.restart = state.best_run = 0
        starting_temperature = settings.temperature if algorithm == ANNEALING else None
        state.record("Start", "Search began from the shared initial tour.", temperature=starting_temperature)
        reason = algorithms[algorithm](state)
        state.record("Stop", reason + ". The best recorded tour is returned.")
        return state, reason, (perf_counter() - started) * 1000

    state, reason, runtime = execute("Off")
    if trace != "Off":
        traced, traced_reason, _ = execute(trace)
        if (state.best, state.current, state.evaluations, state.accepted, state.worse, reason) != (
            traced.best, traced.current, traced.evaluations, traced.accepted, traced.worse, traced_reason
        ):
            raise RuntimeError("Trace and timing passes produced different results.")
        state = traced
    return Result(
        algorithm, start, state.starting_distance, state.best, state.best_distance, state.current,
        state.distance, runtime, state.evaluations, state.accepted,
        state.worse if algorithm == ANNEALING else None,
        state.evaluations - state.accepted if algorithm == ANNEALING else None,
        reason, tuple(state.frames), state.stride or None, tuple(state.restart_runs), state.best_run,
    )
