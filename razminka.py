import sys
from client import _request, ServerNedostupen

step = sys.argv[1] if len(sys.argv) > 1 else "all"

try:
    if step in ("1", "all"):
        r = _request("/")
        print("Код:", r.status_code)
        print("Тип text:", type(r.text))
        print("Тип json():", type(r.json()))
        print("Сервис:", r.json()["service"])

    if step in ("2", "all"):
        forms = _request("/anketi").json()
        print("Анкет:", len(forms))
        print("Первая:", forms[0]["fio"])

    if step in ("3", "all"):
        r = _request("/anketi/99")
        print("Код:", r.status_code, "r.ok:", r.ok)
        print(r.json()["oshibka"])

    if step in ("4", "all"):
        r = _request("/anketi", params={"tip": "t"})
        print(r.url)
        for p in r.json():
            print(p["fio"], p["kafedra"])

    if step in ("5", "all"):
        for mail in ("ivanov@mail.ru", "kuznetsov.mail.ru"):
            r = _request("/proverka", "POST", json={"mail": mail})
            print(mail, r.status_code, r.json()["prinyato"])
except ServerNedostupen as error:
    print("Сервер недоступен:", error)
except (ValueError, KeyError, TypeError, IndexError):
    print("Неверный формат ответа сервера.")
