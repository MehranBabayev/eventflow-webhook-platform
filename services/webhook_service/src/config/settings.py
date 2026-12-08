from pathlib import Path

import environ


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parents[2]

env = environ.Env(
    DEBUG=(bool, False),
)

env.read_env(PROJECT_ROOT / ".env")


# Security

SECRET_KEY = env("WEBHOOK_SECRET_KEY")
DEBUG = env("WEBHOOK_DEBUG")

ALLOWED_HOSTS = env.list(
    "WEBHOOK_ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1"],
)


# Applications

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "rest_framework",

    "apps.webhooks.apps.WebhooksConfig",
    "apps.events.apps.EventsConfig",
    "apps.deliveries.apps.DeliveriesConfig",
]


# Middleware

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("WEBHOOK_DB_NAME"),
        "USER": env("WEBHOOK_DB_USER"),
        "PASSWORD": env("WEBHOOK_DB_PASSWORD"),
        "HOST": env("WEBHOOK_DB_HOST", default="127.0.0.1"),
        "PORT": env("WEBHOOK_DB_PORT", default="5434"),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }
}


# Django REST Framework

REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}


# Internationalization

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"


# Default primary key

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"