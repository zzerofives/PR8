class AnketaError(Exception):
    pass


class Person:
    def __init__(self, fio, email, phone):
        self.fio = self.fix_fio(fio)
        self.email = self.fix_email(email)
        self.phone = self.fix_phone(phone)

    @staticmethod
    def fix_fio(raw):
        pieces = raw.split()
        if len(pieces) < 2:
            raise AnketaError("В ФИО меньше двух слов")
        return " ".join("-".join(p.capitalize() for p in word.split("-"))
                        for word in pieces)

    @staticmethod
    def fix_email(raw):
        value = raw.strip().lower()
        if value.count("@") != 1 or any(ch.isspace() for ch in value):
            raise AnketaError("Ошибка в записи почты")
        login, host = value.split("@")
        if not login or not host or "." not in host:
            raise AnketaError("Адрес почты неполный")
        if not all(host.split(".")):
            raise AnketaError("Домен почты неверный")
        return value

    @staticmethod
    def fix_phone(raw):
        numbers = "".join(ch for ch in raw if ch.isdigit())
        if len(numbers) != 11:
            raise AnketaError(f"В телефоне {len(numbers)} цифр вместо 11")
        if numbers[0] not in ("7", "8"):
            raise AnketaError("Телефон начинается не с 7 и не с 8")
        return "7" + numbers[1:]

    def masked_phone(self):
        return f"+7 ({self.phone[1:4]}) ***-**-{self.phone[-2:]}"

    def short_fio(self):
        first, *rest = self.fio.split()
        return first + " " + " ".join(word[0] + "." for word in rest)

    def role(self):
        return "участник"

    def extra(self):
        return "-"

    def group_key(self):
        return None

    def __str__(self):
        return f"{self.fio} | {self.role()} | {self.extra()}"

    def __lt__(self, other):
        return (self.fio.lower().replace("ё", "е") <
                other.fio.lower().replace("ё", "е"))


class Student(Person):
    def __init__(self, fio, email, phone, group):
        super().__init__(fio, email, phone)
        self.group = "".join(group.split()).lower()
        if not self.group:
            raise AnketaError("Пустая группа")

    def role(self):
        return "студент"

    def extra(self):
        return self.group

    def group_key(self):
        return self.group


class Teacher(Person):
    def __init__(self, fio, email, phone, department):
        super().__init__(fio, email, phone)
        self.department = " ".join(department.split())
        if not self.department:
            raise AnketaError("Кафедра не указана")

    def role(self):
        return "преподаватель"

    def extra(self):
        return self.department
