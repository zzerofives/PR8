import client

try:
    print("Анкета 1:", client.one_form(1)["fio"])
    print("Анкета 99:", client.one_form(99))
    client.check_error()
except client.ServerNedostupen as error:
    print("Сервер недоступен:", error)
