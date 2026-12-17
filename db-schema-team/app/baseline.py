"""Базова лінія: один агент виконує роботу всієї команди за один виклик."""

from google.adk import Agent
from google.adk.models.base_llm import BaseLlm
from pydantic import BaseModel

from .agents import LANGUAGE
from .schemas import DbSchema, IndexReview, NormalizationReview


class SoloResult(BaseModel):
    db_schema: DbSchema
    norm_review: NormalizationReview
    index_review: IndexReview


def build_solo_agent(model: BaseLlm | str) -> Agent:
    return Agent(
        name="solo",
        model=model,
        instruction=f"""You are a whole database team in one person. For the domain description:
1) design ONE relational database schema (PostgreSQL) with 3-10 tables; every
   table has a primary key, every foreign key references an existing table and
   column; many-to-many relations use a separate table; do not invent facts
   about the domain, list at most 5 assumptions instead;
2) as a normalization expert find the highest normal form (up to 3NF) that all
   tables satisfy and list at most 5 violations, or an empty list;
3) as a performance engineer propose 2-8 indexes with reasons, only for existing
   tables and columns, without repeating primary keys.
{LANGUAGE}""",
        output_schema=SoloResult,
        output_key="solo",
    )
