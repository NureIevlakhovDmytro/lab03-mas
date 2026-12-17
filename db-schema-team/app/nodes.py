"""Детерміновані вузли графа: перевірки і маршрутизація без LLM."""

from google.adk import Context, Event

MAX_DRAFTS = 3  # скільки всього чернеток схеми може зробити data_modeler
MIN_REQUEST_CHARS = 30
MAX_REQUEST_CHARS = 2000


def as_text(node_input) -> str:
    """Перше повідомлення графа надходить як types.Content, а не рядок."""
    if hasattr(node_input, "parts"):
        return "".join(p.text or "" for p in node_input.parts or [])
    return str(node_input or "")


def intake(ctx: Context, node_input) -> Event:
    """Перевіряє запит користувача і готує стан."""
    text = as_text(node_input).strip()
    ctx.state["drafts"] = 0
    ctx.state["feedback"] = ""
    ctx.state["format_issues"] = []
    if len(text) < MIN_REQUEST_CHARS:
        return Event(
            route="reject",
            output="Опишіть предметну область щонайменше одним реченням.",
        )
    if len(text) > MAX_REQUEST_CHARS:
        return Event(
            route="reject",
            output=f"Запит довший за {MAX_REQUEST_CHARS} символів; скоротіть його.",
        )
    ctx.state["request"] = text
    return Event(route="ok", output=text)


def key_issues(schema: dict) -> list[str]:
    """Перевірка варіанта 5: первинні ключі є, зовнішні посилаються на наявне."""
    issues = []
    tables = schema.get("tables") or []
    columns = {t["name"]: {c["name"] for c in t["columns"]} for t in tables}
    for table in tables:
        name = table["name"]
        if not table["primary_key"]:
            issues.append(f"Таблиця {name} не має первинного ключа.")
        for column in table["primary_key"]:
            if column not in columns[name]:
                issues.append(f"Ключове поле {name}.{column} не описане в таблиці.")
        for fk in table["foreign_keys"]:
            if fk["column"] not in columns[name]:
                issues.append(f"Поле зовнішнього ключа {name}.{fk['column']} не існує.")
            if fk["ref_table"] not in columns:
                issues.append(
                    f"{name}.{fk['column']} посилається на відсутню таблицю {fk['ref_table']}."
                )
            elif fk["ref_column"] not in columns[fk["ref_table"]]:
                issues.append(
                    f"{name}.{fk['column']} посилається на відсутнє поле "
                    f"{fk['ref_table']}.{fk['ref_column']}."
                )
    return issues


def schema_issues(schema: dict) -> list[str]:
    """Формальні вимоги до схеми, які перевіряє код, а не модель."""
    issues = []
    tables = schema.get("tables") or []
    if not 3 <= len(tables) <= 10:
        issues.append(f"Потрібно 3-10 таблиць, отримано {len(tables)}.")
    names = [t["name"] for t in tables]
    for name in sorted({n for n in names if names.count(n) > 1}):
        issues.append(f"Таблиця {name} описана кілька разів.")
    return issues + key_issues(schema)


def schema_check(ctx: Context, node_input) -> Event:
    """Перевірка після data_modeler: невалідну схему повертаємо без рецензентів."""
    ctx.state["drafts"] = ctx.state.get("drafts", 0) + 1
    issues = schema_issues(node_input or {})
    if issues and ctx.state["drafts"] < MAX_DRAFTS:
        ctx.state["feedback"] = "Виправ схему: " + " ".join(issues)
        return Event(route="fix", output=issues)
    ctx.state["format_issues"] = issues  # на останній спробі лише фіксуємо
    return Event(route="ok", output=node_input)


def gate(ctx: Context, node_input) -> Event:
    """Рішення рецензента і ліміт ітерацій визначають, куди йти далі."""
    verdict = node_input or {}
    if verdict.get("decision") == "APPROVE":
        ctx.state["stop_reason"] = "approved"
        return Event(route="publish", output=verdict)
    if ctx.state.get("drafts", 0) >= MAX_DRAFTS:
        ctx.state["stop_reason"] = "max_drafts"
        return Event(route="publish", output=verdict)
    ctx.state["feedback"] = "; ".join(verdict.get("comments", []))
    return Event(route="revise", output=verdict)


def render_table(table: dict) -> list[str]:
    """Одна таблиця схеми у Markdown."""
    refs = {
        fk["column"]: f"FK {fk['ref_table']}.{fk['ref_column']}"
        for fk in table["foreign_keys"]
    }
    lines = [
        f"### {table['name']}",
        "",
        "| Поле | Тип | NULL | Ключ |",
        "| --- | --- | --- | --- |",
    ]
    for column in table["columns"]:
        keys = ["PK"] if column["name"] in table["primary_key"] else []
        if column["name"] in refs:
            keys.append(refs[column["name"]])
        null = "так" if column["nullable"] else "ні"
        lines.append(
            f"| {column['name']} | {column['type']} | {null} | {', '.join(keys)} |"
        )
    return [*lines, ""]


def render_report(state: dict) -> str:
    """Збирає підсумковий Markdown зі стану сесії."""
    schema = state.get("db_schema") or {}
    norm = state.get("norm_review") or {}
    index = state.get("index_review") or {}
    verdict = state.get("verdict") or {}
    lines = [f"# {schema.get('title', 'Схема БД')}", "", "## Таблиці", ""]
    for table in schema.get("tables", []):
        lines += render_table(table)
    lines += ["## Індекси", ""]
    for i in index.get("indexes", []):
        unique = "UNIQUE " if i["unique"] else ""
        lines.append(
            f"- {unique}{i['table']} ({', '.join(i['columns'])}): {i['reason']}"
        )
    lines += ["", f"## Нормалізація: {norm.get('normal_form', '?')}", ""]
    lines += [f"- {issue}" for issue in norm.get("issues", [])] or ["Зауважень немає."]
    lines += ["", "## Припущення", ""]
    lines += [f"- {a}" for a in schema.get("assumptions", [])]
    lines += [
        "",
        "## Рішення",
        "",
        f"{verdict.get('decision', '?')}, чернеток: {state.get('drafts', 0)}, "
        f"причина зупинки: {state.get('stop_reason', '?')}.",
    ]
    if verdict.get("decision") != "APPROVE" and verdict.get("comments"):
        lines += ["", "Невиконані зауваження:", ""]
        lines += [f"- {c}" for c in verdict["comments"]]
    if state.get("format_issues"):
        lines += ["", "Порушення формату:", ""]
        lines += [f"- {i}" for i in state["format_issues"]]
    return "\n".join(lines)


def publish(ctx: Context, node_input) -> Event:
    """Формує звіт зі стану сесії."""
    report = render_report(ctx.state.to_dict())
    ctx.state["report"] = report
    return Event(message=report, output=report)


def reject(ctx: Context, node_input) -> Event:
    """Повідомляє, чому запит не прийнято."""
    return Event(message=f"Запит відхилено: {node_input}", output=None)
