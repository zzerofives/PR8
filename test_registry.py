import pytest
from registry import Registry


@pytest.fixture
def journal(tmp_path):
    path = tmp_path / "six.txt"
    rows = [
        "s;Яковлев Антон;a@b.ru;89211112233;09с41",
        "t;Орлова Анна;ann.mail.ru;89211112233;И9",
        "t;Ёлкин Степан;b@b.ru;79211112244;И9",
        "x;Белова Анна;d@b.ru;79211112255;09с42",
        "s;Абрамов Павел;c@b.ru;89211112266;09с41",
        "s;Орлов Максим;m@b.ru;123;09с43"
    ]
    path.write_text("\n".join(rows), encoding="utf-8")
    book = Registry()
    assert book.load(path)
    return book


def test_empty():
    assert len(Registry()) == 0


def test_accepted(journal):
    assert len(journal) == 3


def test_rejected(journal):
    assert len(journal.errors) == 3


def test_numbers(journal):
    assert [row[0] for row in journal.errors] == [2, 4, 6]


def test_missing(tmp_path):
    assert Registry().load(tmp_path / "no.txt") is False


def test_roles(journal):
    assert journal.role_stats() == {"студент": 2, "преподаватель": 1}


def test_groups(journal):
    assert journal.group_stats() == {"09с41": 2}


def test_loop(journal):
    mails = []
    for person in journal:
        mails.append(person.email)
    assert mails == ["a@b.ru", "b@b.ru", "c@b.ru"]


def test_order(journal):
    names = [p.fio.split()[0] for p in sorted(journal)]
    assert names == ["Абрамов", "Ёлкин", "Яковлев"]


def test_save_ok(journal, tmp_path):
    path = tmp_path / "ok.txt"
    journal.save_ok(path)
    rows = path.read_text(encoding="utf-8").splitlines()
    assert len(rows) == 3
    assert {row.split(";")[1] for row in rows} == {
        "a@b.ru", "b@b.ru", "c@b.ru"
    }


def test_save_errors(journal, tmp_path):
    path = tmp_path / "errors.txt"
    journal.save_errors(path)
    text = path.read_text(encoding="utf-8")
    for number, reason, raw in journal.errors:
        assert reason and f"Строка {number}: {reason}" in text
        assert raw in text
