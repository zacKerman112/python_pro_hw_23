from django.apps import AppConfig


class CookiesessionTaskConfig(AppConfig):
    name = 'cookiesession_task'

    def ready(self) -> None:
        import cookiesession_task.signals