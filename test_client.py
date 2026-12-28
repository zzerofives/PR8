from unittest.mock import Mock, patch
import pytest
import requests
import client
from main8 import from_server


def reply(code, body):
    r = Mock(status_code=code, ok=code < 400)
    r.json.return_value = body
    return patch("requests.request", return_value=r)


def test_all():
    with reply(200, [{"nomer": 1}]) as call:
        assert client.all_forms() == [{"nomer": 1}]
        assert call.call_args.kwargs["timeout"] == 3


def test_one():
    with reply(200, {"nomer": 1}):
        assert client.one_form(1)["nomer"] == 1


def test_missing():
    with reply(404, {}):
        assert client.one_form(99) is None


@pytest.mark.parametrize("code, answer", [(200, True), (400, False)])
def test_mail(code, answer):
    mail = "a@b.ru" if answer else "bad"
    with reply(code, {"prinyato": answer}) as call:
        assert client.check_mail(mail) is answer
        assert call.call_args.kwargs["json"] == {"mail": mail}
        assert call.call_args.args[0] == "POST"


def test_stats():
    with reply(200, {"vsego": 6}):
        assert client.stats()["vsego"] == 6


def test_500():
    with reply(500, {}), pytest.raises(client.ServerNedostupen):
        client.check_error()


@pytest.mark.parametrize("error", [
    requests.Timeout, requests.ConnectionError
])
def test_network(error):
    with patch("requests.request", side_effect=error):
        with pytest.raises(client.ServerNedostupen):
            client.all_forms()


def test_unknown():
    book = from_server([{"nomer": 17, "tip": "x"}])
    assert len(book) == 0
    assert book.errors[0][:2] == (17, "Неизвестный тип анкеты")
