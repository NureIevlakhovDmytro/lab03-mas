"""Тести оркестрації графа на підмінній моделі."""

import asyncio

from app.agent import build_workflow
from app.nodes import MAX_DRAFTS
from run_cli import run_once
from tests.fixtures import APPROVE, BAD_FK, GOOD, INDEX, NORM, REQUEST, REVISE
from tests.scripted import ScriptedLlm


def run(modeler: list, reviewer: list, request: str = REQUEST):
    """Запускає граф зі сценарієм відповідей для data_modeler і db_reviewer."""
    script = {
        "data modeler in a software team": modeler,
        "normalization expert": [NORM],
        "performance engineer": [INDEX],
        "lead database architect": reviewer,
    }
    model = ScriptedLlm(model="scripted", script=script)
    return asyncio.run(run_once(build_workflow(model), request)), model


def test_approved_on_first_round():
    result, model = run([GOOD], [APPROVE])
    state = result["state"]
    assert state["stop_reason"] == "approved" and state["drafts"] == 1
    assert "## Індекси" in state["report"]
    assert len(model.calls) == 4
    assert result["llm_calls"] == {
        "data_modeler": 1,
        "normalization_checker": 1,
        "index_advisor": 1,
        "db_reviewer": 1,
    }


def test_revise_loop_then_approve():
    result, model = run([GOOD], [REVISE, APPROVE])
    assert result["state"]["drafts"] == 2
    assert result["state"]["stop_reason"] == "approved"
    assert model.calls.count("data modeler in a software team") == 2
    # на другій чернетці агент бачить зауваження рецензента
    second = [i for i in model.instructions if "data modeler in a" in i][1]
    assert "додай дату повернення книги" in second


def test_loop_is_bounded():
    result, model = run([GOOD], [REVISE])
    assert result["state"]["stop_reason"] == "max_drafts"
    assert result["state"]["drafts"] == MAX_DRAFTS
    assert model.calls.count("lead database architect") == MAX_DRAFTS
    assert "Невиконані зауваження" in result["state"]["report"]


def test_bad_keys_go_back_without_reviewers():
    result, model = run([BAD_FK, GOOD], [APPROVE])
    assert model.calls[:2] == ["data modeler in a software team"] * 2
    assert len(model.calls) == 5
    assert result["state"]["stop_reason"] == "approved"


def test_bad_keys_on_last_draft_are_reported():
    result, _ = run([BAD_FK], [APPROVE])
    assert result["state"]["drafts"] == MAX_DRAFTS
    assert "відсутню таблицю books" in result["state"]["report"]


def test_short_request_is_rejected_without_llm():
    result, model = run([GOOD], [APPROVE], request="бібліотека")
    assert model.calls == []
    assert "Запит відхилено" in result["trace"][-1]["text"]
