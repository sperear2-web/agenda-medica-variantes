"""Configuración del proyecto Agenda Médica.

Toda configuración sensible se lee de variables de entorno (o de un archivo .env
local que NO se versiona). La variante del producto se elige con APP_VARIANT.
"""

from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env()
if (BASE_DIR / ".env").exists():
    environ.Env.read_env(BASE_DIR / ".env")

# --- Seguridad (solo desde el entorno) ------------------------------------
SECRET_KEY = env("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

# --- Variabilidad ---------------------------------------------------------
# Una sola base de código; la variante activa se elige en tiempo de despliegue.
APP_VARIANT = env("APP_VARIANT", default="basica")
FEATURES_FILE = BASE_DIR / "config" / "features.json"

# --- Exportación estática (django-distill) ----------------------------------
# STATIC_EXPORT=1 solo se usa al generar la demo estática para GitHub Pages.
# URL_PREFIX publica todas las rutas bajo un subdirectorio, p. ej. "mi-repo/basica".
STATIC_EXPORT = env.bool("STATIC_EXPORT", default=False)
URL_PREFIX = env("URL_PREFIX", default="").strip("/")

# --- Aplicaciones ---------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_distill",
    "core",
    "pacientes",
    "citas",
    "reportes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
if STATIC_EXPORT:
    # Solo durante la exportación: usuario demo de solo lectura (ver core/middleware.py).
    MIDDLEWARE.append("core.middleware.DemoEstaticaMiddleware")

ROOT_URLCONF = "agenda.urls"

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
                "core.context_processors.variante",
            ],
        },
    },
]

WSGI_APPLICATION = "agenda.wsgi.application"

# --- Base de datos: SQLite (sin servicios externos) ------------------------
DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-ec"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True

STATIC_URL = f"/{URL_PREFIX}/static/" if URL_PREFIX else "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "core:inicio"
LOGOUT_REDIRECT_URL = "login"
