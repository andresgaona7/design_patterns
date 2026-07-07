class Authenticator:
    def token_for(self, user: str) -> str:
        return f"token:{user}"

class Permissions:
    def allowed(self, token: str, action: str) -> bool:
        return token.startswith("token:") and action == "read"

class Audit:
    def record(self, action: str) -> str:
        return f"audit:{action}"

class AccessFacade:
    def __init__(self) -> None:
        self.auth = Authenticator()
        self.permissions = Permissions()
        self.audit = Audit()

    def can_read(self, user: str) -> str:
        token = self.auth.token_for(user)
        return self.audit.record("read") if self.permissions.allowed(token, "read") else "denied"

def run_example() -> str:
    return AccessFacade().can_read("ada")
