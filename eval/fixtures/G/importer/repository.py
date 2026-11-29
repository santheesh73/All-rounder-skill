class DuplicateEmailError(Exception):
    pass


class InMemoryUserRepository:
    def __init__(self):
        self._users = {}

    def add(self, user):
        key = user["email"].lower()
        if key in self._users:
            raise DuplicateEmailError(user["email"])
        self._users[key] = dict(user)

    def all(self):
        return list(self._users.values())
