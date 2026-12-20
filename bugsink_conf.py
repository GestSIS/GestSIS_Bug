# Generated using bugsink-create-conf --template=singleserver
# This is the configuration for the singleserver setup for Bugsink in production.

from bugsink.settings.default import *  # noqa
from bugsink.utils import deduce_allowed_hosts, eat_your_own_dogfood

from pathlib import Path
import environ
import os.path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent
env = environ.Env(GESTSIS_ALARM_DEBUG_MODE=(bool, False))
environ.Env.read_env(os.path.join(BASE_DIR, ".env"))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = env("SECRET_KEY")

# Note: the singleserver production setup uses a reverse proxy (i.e. Nginx) in front of the Django server. This is why
# we trust the X-Forwarded-Proto and X-Real-IP headers. If you do not use a reverse proxy, you should remove these
# settings.
SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)  # Note: slightly redundant, Gunicorn also does this.
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
USE_X_REAL_IP = True
# Alternatively, you can use X-Forwarded-For. (Set the number of proxies in the settings below.)
# USE_X_FORWARDED_FOR = True
# X_FORWARDED_FOR_PROXY_COUNT = 1


# Database configuration: MySQL for main data, SQLite for snappea task queue
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": env("DATABASE_NAME"),
        "USER": env("DATABASE_USER"),
        "PASSWORD": env("DATABASE_PASSWORD"),
        "HOST": env("DATABASE_HOST"),
        "PORT": env("DATABASE_PORT"),
        # Mode strict : une valeur trop longue provoque une erreur au lieu d'être tronquée en silence
        "OPTIONS": {"init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
    },
    "snappea": {
        "ENGINE": "bugsink.timed_sqlite_backend",
        "NAME": "/home/sishs/apps/bugsink.gestsis.ch/snappea.sqlite3",
    },
}

# Set SENTRY_DSN to track any errors in the Bugsink code itself ("eating your own dogfood").
SENTRY_DSN = env("SENTRY_DSN")
eat_your_own_dogfood(SENTRY_DSN)


# The time-zone here is the default for display purposes (when no project/user configuration is used).
# You can change this at any time since datetime information is stored as UTC in the database.
# https://docs.djangoproject.com/en/4.2/ref/settings/#std-setting-TIME_ZONE
TIME_ZONE = "UTC"  # alternatively, e.g. 'Europe/Amsterdam'


# In the singleserver production setup, we use Snappea for background tasks.
SNAPPEA = {
    "TASK_ALWAYS_EAGER": True,
}


# Email settings:
# to configure email, switch the EMAIL_BACKEND to a real backend and set the EMAIL_* settings.
# EMAIL_BACKEND = "bugsink.email_backends.QuietConsoleEmailBackend"
EMAIL_BACKEND = env("EMAIL_BACKEND")
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_PORT = env("EMAIL_PORT")
EMAIL_USE_TLS = env("EMAIL_USE_TLS").lower() in ("true", "1", "yes")
EMAIL_USE_SSL = env("EMAIL_USE_SSL").lower() in ("true", "1", "yes")

SERVER_EMAIL = DEFAULT_FROM_EMAIL = "Bugsink <bugsink@gestsis.ch>"

# constants for "create by" (user/team/project) settings
CB_ANYBODY = "CB_ANYBODY"
CB_MEMBERS = "CB_MEMBERS"
CB_ADMINS = "CB_ADMINS"
CB_NOBODY = "CB_NOBODY"


BUGSINK = {
    # The URL where the Bugsink instance is hosted. This is used in the email notifications and to construct DSNs.
    "BASE_URL": env("BASE_URL"),  # no trailing slash
    # you can customize this as e.g. "My Bugsink" or "Bugsink for My Company"
    "SITE_TITLE": "GestSIS Bugsink",
    # Settings for Users, Teams and Projects
    "SINGLE_USER": False,
    "USER_REGISTRATION": CB_MEMBERS,  # who can register new users. default: members, i.e. any user can invite others
    "USER_REGISTRATION_VERIFY_EMAIL": True,
    "USER_REGISTRATION_VERIFY_EMAIL_EXPIRY": 3 * 24 * 60 * 60,  # 7 days
    # if True, there is only one team, and all projects are in that team
    "SINGLE_TEAM": False,
    "TEAM_CREATION": CB_MEMBERS,  # who can create new teams. default: members, which means "any member of the site"
    # In the singleserver production setup, we do not digest events immediately, but instead offload this to Snappea.
    # This ensures a more response and reliable server when there are peak loads in the events.
    "DIGEST_IMMEDIATELY": True,
    # "MAX_EVENT_SIZE": _MEBIBYTE,
    # "MAX_EVENT_COMPRESSED_SIZE": 200 * _KIBIBYTE,
    # "MAX_ENVELOPE_SIZE": 100 * _MEBIBYTE,
    # "MAX_ENVELOPE_COMPRESSED_SIZE": 20 * _MEBIBYTE,
    "INGEST_STORE_BASE_DIR": "/home/sishs/apps/bugsink.gestsis.ch/ingestion",
    # Optionally, you can set the following to True to further minimize information exposure in the UI. (The default is
    # False, which we've judged to still not expose too much in most cases, but you might have different requirements.)
    "MINIMIZE_INFORMATION_EXPOSURE": False,
    # Événements supprimés après 6 mois par `bugsink-manage vacuum` (cron.sh) : ils peuvent contenir des données
    # personnelles. Les issues restent (compteurs, première apparition), seul le détail des occurrences disparaît.
    "MAX_EVENT_AGE_DAYS": 180,
}

_deduced_allowed_hosts = deduce_allowed_hosts(BUGSINK["BASE_URL"])

# Overridable via .env so extra/alias hosts can be added without a code deploy.
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=_deduced_allowed_hosts)

# Alternatively, you can set the ALLOWED_HOSTS manually:
# ALLOWED_HOSTS = ["bugsink.gestsis.ch"]
