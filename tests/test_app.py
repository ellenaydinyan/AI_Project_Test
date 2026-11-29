"""Integration tests for Streamlit page entries and session interactions."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.demo_scenarios import LOCAL_START, SCENARIOS
from src.search import ANNEALING, RESTART
from src.tsp import Instance
from src.ui import explorer as explorer_module

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app():
    return clean(AppTest.from_file(str(ROOT / "app.py"), default_timeout=25).run())


def clean(app):
    assert not app.exception, [exception.message for exception in app.exception]
    return app


def button(app, label):
    return next(widget for widget in app.button if widget.label == label)


def page(app, label):
    return clean(app.radio(key="navigation").set_value(label).run())


def test_all_pages_open_and_full_benchmark_loads(app):
    assert button(app, "Run optimization").disabled is False
    for label in app.radio(key="navigation").options[1:]:
        page(app, label)
        if label == "Experiments and Insights":
            assert any(metric.label == "Recorded algorithm runs" and metric.value == "1200" for metric in app.metric)
    assert any("December 5, 2026" in item.value for item in app.markdown)


def test_comparison_and_playback_reuse_results(app):
    clean(button(app, "Run optimization").click().run())
    batch = app.session_state.batch
    assert len(batch.results) == 2
    page(app, "Compare Algorithms")
    assert len(app.dataframe[0].value) == 2
    assert len(app.get("plotly_chart")) >= 8
    page(app, "Algorithm Explorer")
    clean(button(app, "Step forward").click().run())
    assert app.slider(key="frame_slider").value == 1
    clean(button(app, "Step backward").click().run())
    assert app.slider(key="frame_slider").value == 0
    clean(app.slider(key="frame_slider").set_value(4).run())
    assert app.slider(key="frame_slider").value == 4
    clean(button(app, "Restart playback").click().run())
    assert app.slider(key="frame_slider").value == 0
    assert app.session_state.batch is batch
    page(app, "Compare Algorithms")
    clean(app.selectbox(key="operator").set_value("Swap").run())
    assert not app.dataframe
    assert any("settings or shared start changed" in info.value for info in app.info)
    clean(button(app, "Run comparison").click().run())
    assert app.session_state.batch.specification.settings.operator == "Swap"


def test_map_builder_changes_map_explicitly_and_survives_navigation(app):
    original = app.session_state.instance
    original_seed = app.session_state.initial_seed
    clean(button(app, "New random starting route").click().run())
    assert app.session_state.initial_seed == original_seed + 1 and app.session_state.instance == original
    clean(button(app, "Generate map").click().run())
    generated = app.session_state.instance
    assert len(generated.points) == 25
    page(app, "Learn and About")
    page(app, "Route Playground")
    assert app.session_state.instance == generated
    revision = app.session_state.revision
    clean(app.selectbox(key=f"location_{revision}").set_value(1).run())
    clean(app.number_input(key=f"move_{revision}_1_x").set_value(42.5).run())
    clean(button(app, "Save coordinates").click().run())
    assert app.session_state.instance.points[1][0] == 42.5
    revision = app.session_state.revision
    clean(app.selectbox(key=f"location_{revision}").set_value(1).run())
    clean(button(app, "Set as depot").click().run())
    assert app.session_state.instance.depot == 1
    clean(button(app, "Remove point").click().run())
    assert len(app.session_state.instance.points) == 24 and app.session_state.instance.depot == 0
    clean(button(app, "Clear map").click().run())
    assert app.session_state.instance == Instance(())
    clean(button(app, "Add point").click().run())
    assert app.session_state.instance == Instance(((50, 50),))
    clean(button(app, "Reset to example").click().run())
    assert app.session_state.instance == original


def test_demo_restores_fixed_start_and_navigation_preserves_state(app):
    scenario = next(name for name in SCENARIOS if name.startswith("C"))
    app.selectbox(key="scenario_picker").set_value(scenario)
    clean(button(app, "Load Demo Scenario").click().run())
    clean(button(app, "Run optimization").click().run())
    batch = app.session_state.batch
    assert batch.specification.start == LOCAL_START
    assert batch.specification.settings == SCENARIOS[scenario].settings
    page(app, "Algorithm Explorer")
    clean(app.selectbox(key="play_method").set_value(ANNEALING).run())
    clean(app.slider(key="frame_slider").set_value(2).run())
    assert any("Accepted longer" in item.value for item in app.markdown)
    page(app, "Experiments and Insights")
    page(app, "Route Playground")
    assert app.session_state.batch is batch
    assert app.selectbox(key="scenario_picker").value == scenario


def test_small_experiment_runs_only_on_request(app):
    page(app, "Experiments and Insights")
    clean(app.radio(key="experiment_source").set_value("Repeat a small experiment").run())
    assert "quick_results" not in app.session_state
    clean(button(app, "Run small experiment").click().run())
    results = app.session_state.quick_results
    assert len(results) == 12
    assert results.groupby("trial").starting_tour.nunique().eq(1).all()


def test_single_method_without_trace_can_view_returned_map_and_restart_stats(app):
    clean(app.multiselect(key="methods").set_value([RESTART]).run())
    clean(app.selectbox(key="trace").set_value("Off").run())
    clean(button(app, "Run optimization").click().run())
    assert len(app.get("plotly_chart")) == 2
    assert len(app.dataframe) == 2
    assert not app.session_state.batch.results[0].frames


def test_playback_cursor_and_slider_agree_after_clock_tick_and_pause(app, monkeypatch):
    clock = 10.0
    monkeypatch.setattr(explorer_module, "monotonic", lambda: clock)
    clean(button(app, "Run optimization").click().run())
    page(app, "Algorithm Explorer")
    clean(button(app, "Play").click().run())
    assert app.session_state.playing
    clock += 1
    clean(app.run())
    assert app.slider(key="frame_slider").value == app.session_state.frame_index == 1
    clean(button(app, "Pause").click().run())
    clock += 1
    clean(app.run())
    assert not app.session_state.playing
    assert app.slider(key="frame_slider").value == app.session_state.frame_index == 1
