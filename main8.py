import json
import sys
from pathlib import Path
import client
from people import Student, Teacher, AnketaError
from registry import Registry

ROOT = Path(__file__).resolve().parent


def make_person(row):
    if not isinstance(row, dict):
        raise AnketaError("Ожидался словарь")
    fields = ("fio", "mail", "phone")
    args = [str(row.get(k) or "") for k in fields]
    if row.get("tip") == "s":
        return Student(*args, str(row.get("gruppa") or ""))
    if row.get("tip") == "t":
        return Teacher(*args, str(row.get("kafedra") or ""))
    raise AnketaError("Неизвестный тип анкеты")


def from_server(rows):
    book = Registry()
    book.total = len(rows)
    for n, row in enumerate(rows, 1):
        try:
            book.add(make_person(row))
        except AnketaError as exc:
            num = row.get("nomer", n) if isinstance(row, dict) else n
            book.errors.append((num, str(exc), row))
    return book


def report(book, source, stats, checks):
    print("Источник:", source)
    print(f"{'ФИО':24} {'Роль':14} {'Гр./каф.':9} Телефон")
    accepted = []
    for p in sorted(book):
        print(f"{p.fio:24} {p.role():14} {p.extra():9} "
              f"{p.masked_phone()}")
        accepted.append(dict(fio=p.fio, mail=p.email, role=p.role(),
                             phone=p.phone, extra=p.extra()))
    print(f"Принято: {len(book)} | Отклонено: {len(book.errors)}")
    errors = []
    for num, reason, raw in book.errors:
        print(f"№ {num}: {reason}")
        errors.append(dict(nomer=num, reason=reason))
    roles = dict(book.role_stats())
    print("Клиент:", len(book), roles)
    if stats is not None:
        print("Сервер:", stats)
        for mail, answer in checks.items():
            print(mail, answer)
    else:
        print("Проверка почты и статистика сервера недоступны.")
    return dict(source=source, accepted=accepted, rejected=errors,
                roles=roles, server=stats, checks=checks)


def main(filename=ROOT / "anketa.txt"):
    try:
        book = from_server(client.all_forms())
        stats = client.stats()
        checks = {p.email: client.check_mail(p.email) for p in book}
        source = "сервер"
    except client.ServerNedostupen as error:
        print("Сервер недоступен:", error)
        book = Registry()
        try:
            if not book.load(filename):
                print("Файл", filename.name, "не найден. Нет данных.")
                return
        except (OSError, UnicodeError) as problem:
            print("Ошибка чтения файла:", problem)
            return
        source, stats, checks = filename.name, None, {}
    data = report(book, source, stats, checks)
    try:
        text = json.dumps(data, ensure_ascii=False, indent=2)
        (ROOT / "otchet.json").write_text(text, encoding="utf-8")
        print("Сохранён otchet.json")
    except OSError as error:
        print("Ошибка записи:", error)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
    else:
        main()
