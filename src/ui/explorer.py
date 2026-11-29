"""Saved-trace playback with Streamlit's timed fragments."""

from time import monotonic

import pandas as pd
import streamlit as st

from ..search import ANNEALING, Result
from ..visualization import CHART_CONFIG, COLORS, MAP_CONFIG, progress_figure, route_figure
from .lab import get_specification
from .state import Batch, matching_batch


def _seek(index: int) -> None:
    st.session_state.frame_index = index
    st.session_state.playing = False


def _seek_from_slider() -> None:
    _seek(st.session_state.frame_slider)


def _pause() -> None:
    st.session_state.playing = False


def explorer() -> None:
    spec, _ = get_specification()
    batch = matching_batch(spec) if spec else None
    if not batch:
        st.info("Run the current configuration in Route Playground or Compare Algorithms to record a trace.")
        return
    available = tuple(r.algorithm for r in batch.results if r.frames)
    if not available:
        st.info("Set Trace detail to Sampled or Detailed in Run settings and run the search again.")
        return
    header = st.columns([1.2, 1.5, 1], vertical_alignment="bottom")
    method = header[0].selectbox("Algorithm", available, key="play_method", on_change=_seek, args=(0,))
    view = header[1].selectbox("Route shown", ("Current", "Best-so-far", "Initial", "Returned"), key="route_view")
    rate = header[2].select_slider("Playback speed", options=(1, 2, 4), value=2,
                                  format_func=lambda speed: f"{speed} {'frame' if speed == 1 else 'frames'}/s",
                                  key="playback_speed")
    result = next(r for r in batch.results if r.algorithm == method)
    state = st.session_state
    if state.frame_index >= len(result.frames):
        _seek(0)
    interval = 1 / rate
    if state.playing and state.get("playback_interval") != interval:
        state.playback_due = monotonic() + interval
    state.playback_interval = interval
    if result.stride > 1:
        st.caption(f"Regular snapshots every {result.stride:,} evaluations, plus key search boundaries.")
    else:
        st.caption("Detailed trace. The current tour changes only when a move is accepted or a search restarts.")
    _playback(batch, result, view, interval)
    with st.expander("Step log"):
        st.dataframe(pd.DataFrame([
            {"Frame": idx + 1, "Evaluation": item.evaluation, "Iteration": item.iteration,
             "Event": item.event, "Decision": item.reason}
            for idx, item in enumerate(result.frames)
        ]), hide_index=True, use_container_width=True, height=245)
    with st.expander("Whole-run charts"):
        for measure in ("current_distance", "best_distance", "temperature"):
            if measure == "temperature" and result.algorithm != ANNEALING:
                continue
            st.plotly_chart(progress_figure((result,), measure), config=CHART_CONFIG, theme=None,
                            use_container_width=True, key=f"explorer_{measure}")


def _playback(batch: Batch, result: Result, view: str, interval: float) -> None:
    state = st.session_state
    scheduled = state.get("playing", False)
    last = len(result.frames) - 1

    @st.fragment(run_every=interval if scheduled else None)
    def controls_and_frame() -> None:
        if scheduled and not state.playing:
            st.rerun()
        now = monotonic()
        if state.playing and now >= state.playback_due:
            state.frame_index = min(last, state.frame_index + 1)
            state.playback_due = now + interval
            if state.frame_index == last:
                state.playing = False
                st.rerun()
        index = state.frame_index
        a, b, c, d, e = st.columns([1, 1, 1.3, 1.3, 1.3])
        if a.button("Play", disabled=state.playing, use_container_width=True):
            if index == last:
                state.frame_index = 0
            state.playing = True
            state.playback_due = monotonic() + interval
            st.rerun()
        if b.button("Pause", disabled=not state.playing, on_click=_pause, use_container_width=True):
            st.rerun()
        if c.button("Step backward", disabled=index == 0, on_click=_seek, args=(max(0, index - 1),),
                    use_container_width=True):
            st.rerun()
        if d.button("Step forward", disabled=index == last, on_click=_seek, args=(min(last, index + 1),),
                    use_container_width=True):
            st.rerun()
        if e.button("Restart playback", on_click=_seek, args=(0,), use_container_width=True):
            st.rerun()
        # Publish the playback position as the widget default for this frame.
        # Only a user seek writes widget state, while the clock advances the session cursor.
        st.slider("Playback position", 0, last, value=index, key="frame_slider", on_change=_seek_from_slider)
        _display_frame(batch, result, view, index)

    controls_and_frame()


def _display_frame(batch: Batch, result: Result, view: str, index: int) -> None:
    instance, frame = batch.specification.instance, result.frames[index]
    tour = {"Current": frame.current, "Best-so-far": frame.best, "Initial": result.initial, "Returned": result.tour}[view]
    with st.container(border=True):
        plot, stats = st.columns([1.85, 1], gap="large")
        with plot:
            st.plotly_chart(
                route_figure(instance, tour, name=f"{view} route", color=COLORS[result.algorithm],
                             labels=len(instance.points) <= 30,
                             before=frame.before if view == "Current" else None,
                             worse=frame.event == "Accepted longer", height=390),
                config=MAP_CONFIG, theme=None, key="explorer_map", use_container_width=True,
            )
        with stats:
            st.caption(
                f"Frame {index + 1:,} of {len(result.frames):,} · Evaluation {frame.evaluation:,} of {result.evaluations:,}"
                + (f" · Search {frame.restart + 1}" if frame.restart is not None else "")
            )
            st.markdown(f"**{frame.event}**")
            if frame.event == "Accepted longer":
                st.warning(frame.reason)
            else:
                st.write(frame.reason)
            st.write(f"Current **{frame.current_distance:,.3f}** units · Best **{frame.best_distance:,.3f}** units")
            if frame.move is not None:
                i, j = frame.move
                st.write(f"{batch.specification.settings.operator} · tour positions {i + 1} and {j + 1} "
                         f"· distance change **{frame.delta:+.3f}**")
            if frame.temperature is not None:
                st.write(f"Temperature **{frame.temperature:,.4f}**")
            if frame.probability is not None:
                st.write(f"Acceptance probability **{frame.probability:.3f}**"
                         + (f" · Random draw **{frame.draw:.3f}**" if frame.draw is not None else ""))
            if frame.event == "Local minimum":
                st.caption("A different route can be shorter even when every permitted one-move neighbor has equal or higher cost.")
