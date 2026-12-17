"""Мультиагентна система «Схема реляційної БД» на графі ADK 2.x."""

import os

from google.adk import Workflow
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import JoinNode
from google.genai import types

from .agents import build_agents
from .nodes import gate, intake, publish, reject, schema_check

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def build_workflow(model: BaseLlm | str) -> Workflow:
    a = build_agents(model)
    reviews = JoinNode(name="reviews")  # чекає на обидві паралельні гілки
    return Workflow(
        name="db_schema_team",
        max_concurrency=2,  # паралельних гілок дві, більше одночасних викликів не треба
        edges=[
            ("START", intake),
            (intake, {"ok": a["modeler"], "reject": reject}),
            (a["modeler"], schema_check),
            (
                schema_check,
                {"ok": (a["normalization"], a["index_advisor"]), "fix": a["modeler"]},
            ),
            (a["normalization"], reviews),
            (a["index_advisor"], reviews),
            (reviews, a["reviewer"], gate),
            (gate, {"revise": a["modeler"], "publish": publish}),
        ],
    )


root_agent = build_workflow(
    Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=3))
)

app = App(root_agent=root_agent, name="app")
