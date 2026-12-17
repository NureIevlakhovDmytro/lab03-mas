"""Модульні тести детермінованих функцій."""

from app.nodes import key_issues, render_report, schema_issues
from tests.fixtures import APPROVE, BAD_FK, BOOKS, GOOD, INDEX, LOANS, NORM, READERS


def test_valid_schema_has_no_issues():
    assert schema_issues(GOOD) == []


def test_table_without_primary_key():
    schema = {"tables": [{**BOOKS, "primary_key": []}, READERS, LOANS]}
    assert key_issues(schema) == ["Таблиця books не має первинного ключа."]


def test_primary_key_column_must_exist():
    schema = {"tables": [{**BOOKS, "primary_key": ["isbn"]}, READERS, LOANS]}
    assert key_issues(schema) == ["Ключове поле books.isbn не описане в таблиці."]


def test_foreign_key_to_missing_table():
    assert key_issues(BAD_FK) == [
        "loans.book_id посилається на відсутню таблицю books."
    ]


def test_foreign_key_columns_must_exist():
    fks = [
        {"column": "book_id", "ref_table": "books", "ref_column": "isbn"},
        {"column": "member_id", "ref_table": "readers", "ref_column": "id"},
    ]
    schema = {"tables": [BOOKS, READERS, {**LOANS, "foreign_keys": fks}]}
    assert key_issues(schema) == [
        "loans.book_id посилається на відсутнє поле books.isbn.",
        "Поле зовнішнього ключа loans.member_id не існує.",
    ]


def test_table_count_and_duplicates():
    issues = schema_issues({"tables": [BOOKS, BOOKS]})
    assert issues == [
        "Потрібно 3-10 таблиць, отримано 2.",
        "Таблиця books описана кілька разів.",
    ]


def test_render_report():
    state = {
        "db_schema": GOOD,
        "norm_review": NORM,
        "index_review": INDEX,
        "verdict": APPROVE,
        "drafts": 1,
        "stop_reason": "approved",
    }
    report = render_report(state)
    assert "| book_id | integer | ні | FK books.id |" in report
    assert "- loans (reader_id): пошук видач читача" in report
    assert "APPROVE, чернеток: 1, причина зупинки: approved." in report
