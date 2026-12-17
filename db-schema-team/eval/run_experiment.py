"""Експеримент: команда агентів проти одного агента на тих самих запитах.

uv run python -m eval.run_experiment -> eval/results.csv, eval/outputs/*.json
"""

import asyncio
import csv
import json
from pathlib import Path

from dotenv import load_dotenv

from app.nodes import schema_issues
from run_cli import run_once

HERE = Path(__file__).parent


def index_issues(schema: dict, indexes: list[dict]) -> int:
    """Кількість індексів на таблиці або поля, яких немає у схемі."""
    columns = {t["name"]: {c["name"] for c in t["columns"]} for t in schema["tables"]}
    return sum(not set(i["columns"]) <= columns.get(i["table"], set()) for i in indexes)


def metrics(state: dict, result: dict) -> dict:
    """Детерміновані ознаки якості результату і вартість."""
    schema = state["db_schema"]
    tables = schema["tables"]
    norm = state["norm_review"]
    indexes = state["index_review"]["indexes"]
    return {
        "tables": len(tables),
        "columns": sum(len(t["columns"]) for t in tables),
        "foreign_keys": sum(len(t["foreign_keys"]) for t in tables),
        "schema_issues": len(schema_issues(schema)),
        "normal_form": norm["normal_form"],
        "norm_issues": len(norm["issues"]),
        "indexes": len(indexes),
        "index_issues": index_issues(schema, indexes),
        "drafts": state.get("drafts", 1),
        "stop_reason": state.get("stop_reason", "single call"),
        "llm_calls": sum(result["llm_calls"].values()),
        "tokens": sum(result["tokens"].values()),
        "seconds": result["seconds"],
    }


async def experiment(team, solo, requests: list[dict], pause: float = 2.0) -> list:
    rows = []
    for item in requests:
        for system, agent in (("team", team), ("solo", solo)):
            result = await run_once(agent, item["request"])
            state = result["state"]
            if system == "solo":
                state = state["solo"]
            rows.append({"id": item["id"], "system": system, **metrics(state, result)})
            save_output(f"{item['id']}_{system}", result)
            print(rows[-1])
            await asyncio.sleep(pause)  # пауза між запусками: ліміти API
    return rows


def save_output(name: str, result: dict) -> None:
    """Повний результат запуску потрібен для сліпої оцінки."""
    out = HERE / "outputs"
    out.mkdir(exist_ok=True)
    text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    (out / f"{name}.json").write_text(text, encoding="utf-8")


def main() -> None:
    load_dotenv()
    from google.adk.models import Gemini
    from google.genai import types

    from app.agent import MODEL, build_workflow
    from app.baseline import build_solo_agent

    model = Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=3))
    requests = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))
    rows = asyncio.run(
        experiment(build_workflow(model), build_solo_agent(model), requests)
    )
    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
