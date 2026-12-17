"""Готові відповіді агентів для тестів."""

REQUEST = "Бібліотека видає книги читачам, для кожної видачі зберігається дата."


def column(name: str, type_: str = "integer") -> dict:
    return {"name": name, "type": type_, "nullable": False}


BOOKS = {
    "name": "books",
    "columns": [column("id"), column("title", "varchar(200)")],
    "primary_key": ["id"],
    "foreign_keys": [],
}
READERS = {
    "name": "readers",
    "columns": [column("id"), column("full_name", "varchar(100)")],
    "primary_key": ["id"],
    "foreign_keys": [],
}
LOANS = {
    "name": "loans",
    "columns": [
        column("id"),
        column("book_id"),
        column("reader_id"),
        column("loan_date", "date"),
    ],
    "primary_key": ["id"],
    "foreign_keys": [
        {"column": "book_id", "ref_table": "books", "ref_column": "id"},
        {"column": "reader_id", "ref_table": "readers", "ref_column": "id"},
    ],
}
GOOD = {
    "title": "Бібліотека",
    "tables": [BOOKS, READERS, LOANS],
    "assumptions": ["Одна видача стосується однієї книги."],
}
# Немає таблиці books, на яку посилається loans
BAD_FK = {**GOOD, "tables": [READERS, LOANS, {**READERS, "name": "authors"}]}
NORM = {"normal_form": "3NF", "issues": []}
INDEX = {
    "indexes": [
        {
            "table": "loans",
            "columns": ["reader_id"],
            "unique": False,
            "reason": "пошук видач читача",
        }
    ]
}
APPROVE = {"decision": "APPROVE", "comments": []}
REVISE = {"decision": "REVISE", "comments": ["додай дату повернення книги"]}
