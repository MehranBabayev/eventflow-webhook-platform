from datetime import timedelta
from pathlib import Path

import environ


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parents[2]

env = environ.Env(
    DEBUG=(bool, False),
)

env.read_env(PROJECT_ROOT / ".env")


# Security

SECRET_KEY = env("IDENTITY_SECRET_KEY")
DEBUG = env("IDENTITY_DEBUG")

ALLOWED_HOSTS = env.list(
    "IDENTITY_ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1"],
)


# Applications

INSTALLED_APPS = [
    # Django apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party apps
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",

    # Local apps
    "apps.users.apps.UsersConfig",
]


AUTH_USER_MODEL = "users.User"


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
        "NAME": env("IDENTITY_DB_NAME"),
        "USER": env("IDENTITY_DB_USER"),
        "PASSWORD": env("IDENTITY_DB_PASSWORD"),
        "HOST": env("IDENTITY_DB_HOST", default="127.0.0.1"),
        "PORT": env("IDENTITY_DB_PORT", default="5433"),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }
}


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# Django REST Framework

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "password_forgot": "5/hour",
        "password_reset": "10/hour",
    },
}


# JWT

IDENTITY_JWT_PRIVATE_KEY_PATH = env(
    "IDENTITY_JWT_PRIVATE_KEY_PATH",
    default="secrets/jwt_private.pem",
)

IDENTITY_JWT_PUBLIC_KEY_PATH = env(
    "IDENTITY_JWT_PUBLIC_KEY_PATH",
    default="secrets/jwt_public.pem",
)

IDENTITY_SERVICE_DIR = BASE_DIR.parent

JWT_PRIVATE_KEY_FILE = (
    IDENTITY_SERVICE_DIR / IDENTITY_JWT_PRIVATE_KEY_PATH
)
JWT_PUBLIC_KEY_FILE = (
    IDENTITY_SERVICE_DIR / IDENTITY_JWT_PUBLIC_KEY_PATH
)

if not JWT_PRIVATE_KEY_FILE.is_file():
    raise RuntimeError(
        f"JWT private key not found: {JWT_PRIVATE_KEY_FILE}"
    )

if not JWT_PUBLIC_KEY_FILE.is_file():
    raise RuntimeError(
        f"JWT public key not found: {JWT_PUBLIC_KEY_FILE}"
    )

JWT_PRIVATE_KEY = JWT_PRIVATE_KEY_FILE.read_text(encoding="utf-8")
JWT_PUBLIC_KEY = JWT_PUBLIC_KEY_FILE.read_text(encoding="utf-8")

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),

    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,

    "ALGORITHM": "RS256",
    "SIGNING_KEY": JWT_PRIVATE_KEY,
    "VERIFYING_KEY": JWT_PUBLIC_KEY,

    "ISSUER": "eventflow-identity",
    "AUDIENCE": "eventflow-webhook",

    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "sub",

    "AUTH_HEADER_TYPES": ("Bearer",),
}


# Password reset

PASSWORD_RESET_TIMEOUT = 3600  # 1 hour


PASSWORD_RESET_URL = env(
    "PASSWORD_RESET_URL",
    default="http://localhost:3000/reset-password",
)


# Email configuration

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL",
    default="noreply@eventflow.local",
)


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