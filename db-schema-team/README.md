# db-schema-team

Мультиагентна система «Схема реляційної БД» на Google ADK 2.x. Проєкт створено командою `agents-cli create db-schema-team --prototype --yes`.

| Файл | Призначення |
| --- | --- |
| `app/schemas.py` | Контракти даних між агентами (Pydantic) |
| `app/agents.py` | Чотири LLM-агенти, функція `build_agents(model)` |
| `app/nodes.py` | Детерміновані вузли: intake, schema_check, gate, publish, reject |
| `app/agent.py` | Граф, функція `build_workflow(model)` |
| `app/baseline.py` | Базова лінія: один агент |
| `run_cli.py` | Запуск з термінала |
| `eval/` | Експеримент на 5 запитах |
| `tests/unit/` | Тести без звернень до API |

Тести в `tests/integration/` створено шаблоном Agents CLI, вони потребують ключа і звичайним запуском `uv run pytest` не виконуються.
