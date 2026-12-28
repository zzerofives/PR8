import os
import requests

BASE = "http://127.0.0.1:" + os.getenv("VIS_PORT", "5000")


class ServerNedostupen(Exception):
    pass


def _request(path, method="GET", **options):
    try:
        r = requests.request(method, BASE + path, timeout=3, **options)
    except requests.Timeout as exc:
        raise ServerNedostupen("истекло время ожидания") from exc
    except requests.ConnectionError as exc:
        raise ServerNedostupen("нет соединения с " + BASE) from exc
    except requests.RequestException as exc:
        raise ServerNedostupen(str(exc)) from exc
    if r.status_code >= 500:
        raise ServerNedostupen(f"HTTP {r.status_code} на {path}")
    return r


def _data(r, expected):
    if not r.ok:
        raise ServerNedostupen(f"HTTP {r.status_code}")
    try:
        result = r.json()
    except ValueError as exc:
        raise ServerNedostupen("ответ не в формате JSON") from exc
    if not isinstance(result, expected):
        raise ServerNedostupen("неверный формат данных")
    return result


def all_forms():
    return _data(_request("/anketi"), list)


def one_form(number):
    r = _request(f"/anketi/{number}")
    if r.status_code == 404:
        return None
    return _data(r, dict)


def check_mail(mail):
    r = _request("/proverka", "POST", json={"mail": mail})
    if r.status_code in (400, 422):
        return False
    return _data(r, dict).get("prinyato") is True


def stats():
    return _data(_request("/statistika"), dict)


def check_error():
    _request("/slomannyy")
