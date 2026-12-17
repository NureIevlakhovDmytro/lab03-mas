"""Тест метрик експерименту на підмінній моделі."""

import asyncio

import eval.run_experiment as exp
from app.agent import build_workflow
from app.baseline import build_solo_agent
from tests.fixtures import APPROVE, GOOD, INDEX, NORM, REQUEST
from tests.scripted import ScriptedLlm


def test_experiment_compares_both_systems(monkeypatch):
    monkeypatch.setattr(exp, "save_output", lambda name, result: None)
    solo = {"db_schema": GOOD, "norm_review": NORM, "index_review": INDEX}
    script = {
        "whole database team": [solo],
        "data modeler in a software team": [GOOD],
        "normalization expert": [NORM],
        "performance engineer": [INDEX],
        "lead database architect": [APPROVE],
    }
    model = ScriptedLlm(model="scripted", script=script)
    rows = asyncio.run(
        exp.experiment(
            build_workflow(model),
            build_solo_agent(model),
            [{"id": "T", "request": REQUEST}],
            pause=0,
        )
    )
    assert [(r["system"], r["llm_calls"]) for r in rows] == [("team", 4), ("solo", 1)]
    assert rows[0]["tables"] == rows[1]["tables"] == 3
    assert rows[0]["schema_issues"] == 0 and rows[0]["index_issues"] == 0


def test_index_on_missing_column_is_counted():
    bad = [{"table": "loans", "columns": ["isbn"]}, {"table": "x", "columns": ["id"]}]
    assert exp.index_issues(GOOD, bad) == 2
