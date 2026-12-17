"""Контракти даних між агентами: кожен агент повертає JSON за схемою."""

from typing import Literal

from pydantic import BaseModel, Field


class Column(BaseModel):
    name: str = Field(description="Column name in snake_case")
    type: str = Field(description="PostgreSQL data type, e.g. integer, varchar(100)")
    nullable: bool = Field(description="True if the column may be NULL")


class ForeignKey(BaseModel):
    column: str = Field(description="Column of this table")
    ref_table: str = Field(description="Referenced table, must exist in the schema")
    ref_column: str = Field(description="Referenced column, must exist in ref_table")


class Table(BaseModel):
    name: str = Field(description="Table name in snake_case")
    columns: list[Column] = Field(description="All columns, including key columns")
    primary_key: list[str] = Field(
        description="Names of the primary key columns of this table"
    )
    foreign_keys: list[ForeignKey] = Field(
        description="Foreign keys of this table, empty list if there are none"
    )


class DbSchema(BaseModel):
    title: str = Field(description="Short title of the database")
    tables: list[Table] = Field(description="Tables of the database")
    assumptions: list[str] = Field(description="Assumptions and open questions")


class NormalizationReview(BaseModel):
    normal_form: Literal["below 1NF", "1NF", "2NF", "3NF"] = Field(
        description="Highest normal form that ALL tables satisfy"
    )
    issues: list[str] = Field(
        description="Violations: table, columns, dependency and how to fix it"
    )


class Index(BaseModel):
    table: str = Field(description="Existing table name")
    columns: list[str] = Field(description="Existing columns in index order")
    unique: bool = Field(description="True for a UNIQUE index")
    reason: str = Field(description="Query or rule that needs this index")


class IndexReview(BaseModel):
    indexes: list[Index] = Field(description="Recommended indexes")


class Verdict(BaseModel):
    decision: Literal["APPROVE", "REVISE"]
    comments: list[str] = Field(
        description="Specific changes the data modeler must make"
    )
