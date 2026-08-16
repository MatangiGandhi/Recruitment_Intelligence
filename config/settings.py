import os
from pathlib import Path

from dotenv import load_dotenv


# ============================================================================
# BASE DIRECTORY / ENVIRONMENT
# ============================================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(
        name,
        str(default)
    ).strip().lower() in ("1", "true", "yes", "on")


# ============================================================================
# CORE
# ============================================================================

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-dev-only-key-change-me-in-production-3f8a9c2e1b7d",
)

DEBUG = env_bool("DJANGO_DEBUG", True)

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1"
    ).split(",")
    if h.strip()
]


# ============================================================================
# APPLICATIONS
# ============================================================================

INSTALLED_APPS = [
    # Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",

    # Third-party
    "rest_framework",

    # Local apps
    "apps.accounts",
    "apps.core",
    "apps.candidates",
    "apps.freelancers",
    "apps.clients",
    "apps.jobs",
    "apps.workflow",
    "apps.placements",
    "apps.analytics",
    "apps.agents",
    "apps.integrations",
    "apps.notifications",
    "apps.activitylog",
]


# ============================================================================
# MIDDLEWARE
# ============================================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.CurrentUserMiddleware",
]


# ============================================================================
# URL / APPLICATION CONFIGURATION
# ============================================================================

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "templates"
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.navigation_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# ============================================================================
# DATABASE
# ============================================================================
#
# .env example:
#
# DB_ENGINE=mssql
# DB_NAME=zestech_recruitment
# DB_USER=
# DB_PASSWORD=
# DB_HOST=localhost
# DB_PORT=1433
# DB_TRUSTED_CONNECTION=True
# DB_ODBC_DRIVER=ODBC Driver 18 for SQL Server
#
# ============================================================================

DB_ENGINE = os.environ.get(
    "DB_ENGINE",
    "sqlite"
).strip().lower()

DB_TRUSTED_CONNECTION = env_bool(
    "DB_TRUSTED_CONNECTION",
    False
)


if DB_ENGINE == "mssql":

    DATABASES = {
        "default": {
            "ENGINE": "mssql",
            "NAME": os.environ.get(
                "DB_NAME",
                "zestech_recruitment"
            ),
            "USER": os.environ.get(
                "DB_USER",
                ""
            ),
            "PASSWORD": os.environ.get(
                "DB_PASSWORD",
                ""
            ),
            "HOST": os.environ.get(
                "DB_HOST",
                "localhost"
            ),
            "PORT": os.environ.get(
                "DB_PORT",
                "1433"
            ),
            "OPTIONS": {
                "driver": os.environ.get(
                    "DB_ODBC_DRIVER",
                    "ODBC Driver 18 for SQL Server"
                ),
                "extra_params": "TrustServerCertificate=yes;",
            },
        }
    }

else:

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "database" / "db.sqlite3",
        }
    }


# ============================================================================
# AUTHENTICATION
# ============================================================================

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        )
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
        "OPTIONS": {
            "min_length": 8
        },
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        )
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        )
    },
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:home"
LOGOUT_REDIRECT_URL = "accounts:login"


# ============================================================================
# INTERNATIONALIZATION
# ============================================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = os.environ.get(
    "DJANGO_TIME_ZONE",
    "Asia/Kolkata"
)

USE_I18N = True
USE_TZ = True


# ============================================================================
# STATIC / MEDIA
# ============================================================================

STATIC_URL = "static/"

STATICFILES_DIRS = [
    BASE_DIR / "static"
]

STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"

MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ============================================================================
# EMAIL
# ============================================================================

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend"
)

EMAIL_HOST = os.environ.get(
    "EMAIL_HOST",
    ""
)

EMAIL_PORT = int(
    os.environ.get(
        "EMAIL_PORT",
        "587"
    ) or 587
)

EMAIL_HOST_USER = os.environ.get(
    "EMAIL_HOST_USER",
    ""
)

EMAIL_HOST_PASSWORD = os.environ.get(
    "EMAIL_HOST_PASSWORD",
    ""
)

EMAIL_USE_TLS = env_bool(
    "EMAIL_USE_TLS",
    True
)

DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    "no-reply@zestechinc.local"
)


# ============================================================================
# DJANGO REST FRAMEWORK
# ============================================================================

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}


# ============================================================================
# GOOGLE FORMS / GOOGLE DRIVE INTEGRATION
# ============================================================================

# mock = no real Google Drive API call
# live = use Google Drive API

GOOGLE_INTEGRATION_MODE = os.getenv(
    "GOOGLE_FORMS_INTEGRATION_MODE",
    "mock"
).strip().lower()

GOOGLE_FORM_ID = os.getenv(
    "GOOGLE_FORM_ID",
    ""
).strip()

GOOGLE_DRIVE_FOLDER_ID = os.getenv(
    "GOOGLE_DRIVE_FOLDER_ID",
    ""
).strip()

GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv(
    "GOOGLE_SERVICE_ACCOUNT_FILE",
    ""
).strip()


# ============================================================================
# AI AGENT LAYER
# ============================================================================

AI_AGENT_MODE = os.environ.get(
    "AI_AGENT_MODE",
    "demo"
)

AI_AGENT_AUTO_APPROVE = env_bool(
    "AI_AGENT_AUTO_APPROVE",
    False
)


# ============================================================================
# PROJECT SEED DATA
# ============================================================================

EXCEL_SEED_FILE = (
    BASE_DIR
    / "database"
    / "seed_data"
    / "Website_data.xlsx"
)


# ============================================================================
# SESSION
# ============================================================================

SESSION_COOKIE_AGE = 60 * 60 * 8  # 8 hours