import pytest
from people import AnketaError, Person, Student, Teacher
from registry import parse_line

phone = "79211112233"
data = ("Орлов Максим Львович", "orlov@mail.ru", phone)


@pytest.mark.parametrize("raw", [
    "  ОРЛОВ   МАКСИМ ", "орлов максим", "ОрЛоВ мАкСиМ", "Орлов\tМаксим"
])
def test_fio(raw):
    assert Person.fix_fio(raw) == "Орлов Максим"


def test_single_word():
    with pytest.raises(AnketaError):
        Person.fix_fio("Орлов")


@pytest.mark.parametrize("raw", ["Orlov@MAIL.ru", " ORLOV@mail.RU "])
def test_email(raw):
    assert Person.fix_email(raw) == "orlov@mail.ru"


@pytest.mark.parametrize("raw", [
    "a.b.ru", "@post.ru", "a@@post.ru", "a@post", "a@.ru", "a@post."
])
def test_bad_email(raw):
    with pytest.raises(AnketaError):
        Person.fix_email(raw)


@pytest.mark.parametrize("raw", [
    "79211112233", "89211112233", "+7 (921) 111-22-33", "8 921 111 22 33"
])
def test_phone(raw):
    assert Person.fix_phone(raw) == phone


@pytest.mark.parametrize("raw", ["", "123", "69211112233", "712345678900"])
def test_bad_phone(raw):
    with pytest.raises(AnketaError):
        Person.fix_phone(raw)


def test_mask():
    assert Person(*data).masked_phone() == "+7 (921) ***-**-33"


def test_initials():
    assert Person(*data).short_fio() == "Орлов М. Л."


def test_roles():
    assert Student(*data, "09с41").role() == "студент"
    assert Teacher(*data, "И9").role() == "преподаватель"


def test_no_group():
    with pytest.raises(AnketaError):
        Student(*data, "  ")


def test_student_line():
    p = parse_line("s;орлов максим;M@a.ru;89211112233;09С41")
    assert isinstance(p, Student)
    assert (p.fio, p.group) == ("Орлов Максим", "09с41")


def test_teacher_line():
    p = parse_line("t;левина вера;V@a.ru;89211112233;И9")
    assert isinstance(p, Teacher)
    assert (p.email, p.department) == ("v@a.ru", "И9")


@pytest.mark.parametrize("line", [
    "x;Орлов Максим;a@b.ru;79211112233;09с41", "s;Орлов Максим", ""
])
def test_bad_line(line):
    with pytest.raises(AnketaError):
        parse_line(line)


def test_hyphen():
    name = Person.fix_fio("петров-водкин кузьма")
    assert name == "Петров-Водкин Кузьма"


def test_space():
    with pytest.raises(AnketaError):
        Person.fix_email("iv anov@mail.ru")
