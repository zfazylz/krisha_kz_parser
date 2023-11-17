from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class UsersConfig(AppConfig):
    name = "krisha_kz_parser.users"
    verbose_name = _("Users")

    def ready(self):
        try:
            import krisha_kz_parser.users.signals  # noqa: F401
        except ImportError:
            pass
