from dataclasses import dataclass

@dataclass(frozen=True)
class User:
    id: int
    name: str

class UserRepository:
    def __init__(self) -> None:
        self._users: dict[int, User] = {}

    def add(self, user: User) -> None:
        self._users[user.id] = user

    def get(self, user_id: int) -> User:
        return self._users[user_id]

def run_example() -> str:
    repo = UserRepository()
    repo.add(User(1, "Ada"))
    return repo.get(1).name
