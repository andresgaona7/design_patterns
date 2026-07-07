class Notification:
    def send(self, message: str) -> str:
        raise NotImplementedError

class EmailNotification(Notification):
    def send(self, message: str) -> str:
        return f"email:{message}"

class SmsNotification(Notification):
    def send(self, message: str) -> str:
        return f"sms:{message}"

class NotificationCreator:
    def create(self) -> Notification:
        raise NotImplementedError

    def notify(self, message: str) -> str:
        return self.create().send(message)

class EmailCreator(NotificationCreator):
    def create(self) -> Notification:
        return EmailNotification()

class SmsCreator(NotificationCreator):
    def create(self) -> Notification:
        return SmsNotification()

def run_example() -> list[str]:
    return [EmailCreator().notify("build complete"), SmsCreator().notify("build complete")]
