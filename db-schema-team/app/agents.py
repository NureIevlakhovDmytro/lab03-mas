"""LLM-агенти команди. Модель передається параметром: у тестах її підміняють."""

from google.adk import Agent
from google.adk.models.base_llm import BaseLlm

from .schemas import DbSchema, IndexReview, NormalizationReview, Verdict

LANGUAGE = (
    "Write all descriptions and comments in Ukrainian; "
    "keep table names, column names and data types in English."
)


def build_agents(model: BaseLlm | str) -> dict[str, Agent]:
    modeler = Agent(
        name="data_modeler",
        model=model,
        description="Designs a relational schema from a domain description.",
        instruction=f"""You are a data modeler in a software team.
Design ONE relational database schema (PostgreSQL) for the domain description.
Domain description: {{request}}
Use 3-10 tables. Every table has a primary key. Every foreign key references
an existing table and an existing column. Model many-to-many relations with a
separate table. Do not propose indexes.
Do not invent facts about the domain; list at most 5 assumptions instead.
Previous draft of the schema (empty on the first draft): {{db_schema?}}
Feedback on the previous draft (empty on the first draft): {{feedback?}}
If there is feedback, fix every point and keep the rest of the draft unchanged.
{LANGUAGE}""",
        output_schema=DbSchema,
        output_key="db_schema",
    )

    normalization = Agent(
        name="normalization_checker",
        model=model,
        description="Checks normal forms of the schema.",
        instruction=f"""You are a database normalization expert. The schema is given as input.
Find the highest normal form (up to 3NF) that all tables satisfy and list at
most 5 violations: table, columns, dependency and how to fix it.
Return an empty list if there are no violations.
Do not rewrite the schema and do not propose indexes.
{LANGUAGE}""",
        output_schema=NormalizationReview,
        output_key="norm_review",
    )

    index_advisor = Agent(
        name="index_advisor",
        model=model,
        description="Proposes indexes for the schema.",
        instruction=f"""You are a database performance engineer. The schema is given as input.
Propose 2-8 indexes for foreign keys, frequent searches and unique business
rules, each with a reason. Use only existing tables and columns.
Do not propose indexes that repeat a primary key. Do not change the tables.
{LANGUAGE}""",
        output_schema=IndexReview,
        output_key="index_review",
    )

    reviewer = Agent(
        name="db_reviewer",
        model=model,
        description="Accepts the schema or sends it back with comments.",
        instruction=f"""You are the lead database architect. Decide whether the schema is ready.
Domain description: {{request}}
Schema: {{db_schema}}
Normalization review: {{norm_review}}
Index review: {{index_review}}
Return APPROVE only if the normal form is 3NF and every entity, attribute and
rule from the domain description can be stored in the schema. Otherwise return
REVISE with at most 5 specific comments for the data modeler.
Indexes are added separately, do not ask the data modeler for them.
{LANGUAGE}""",
        output_schema=Verdict,
        output_key="verdict",
    )

    return {
        "modeler": modeler,
        "normalization": normalization,
        "index_advisor": index_advisor,
        "reviewer": reviewer,
    }
