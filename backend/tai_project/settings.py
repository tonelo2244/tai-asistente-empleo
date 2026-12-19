"""
Django settings for tai_project project.

Generado originalmente por 'django-admin startproject' con Django 6.0.6.
Modificado para poder desplegarse en producción manteniendo el mismo
comportamiento en desarrollo local (ver los bloques "producción" de abajo).
"""

import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Carga automática de variables de entorno desde backend/.env (si existe).
# En producción no habrá archivo .env: las variables las define el propio
# contenedor Docker (docker-compose.yml), y load_dotenv() simplemente no
# encuentra el archivo y no hace nada, sin fallar.
load_dotenv(BASE_DIR / '.env')


# ---------------------------------------------------------------------------
# Modo DEBUG
# ---------------------------------------------------------------------------
# Por defecto True (el comportamiento de siempre en tu Mac). En producción
# el contenedor define DJANGO_DEBUG=False explícitamente.
#
# os.environ.get() siempre devuelve texto, nunca un booleano real, así que
# comparamos ese texto contra la cadena "True" en vez de usarlo tal cual.
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'


# ---------------------------------------------------------------------------
# Clave secreta
# ---------------------------------------------------------------------------
# Django la usa para firmar sesiones, tokens de verificación y cookies. En
# desarrollo, si no existe DJANGO_SECRET_KEY en el .env, usamos una clave de
# repuesto para que el proyecto siga arrancando sin configuración extra.
#
# En producción (DEBUG=False) esa clave de repuesto desaparece: si falta la
# variable de entorno, el proyecto debe fallar al arrancar en vez de hacerlo
# de forma insegura sin que nadie se entere.
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = 'django-insecure-x7ptaw7yior7b1btl5gfk$1&doivjf9t4n*04m9)kaav%8sf18'
    else:
        raise ImproperlyConfigured(
            'DJANGO_SECRET_KEY no está definida. En producción (DEBUG=False) '
            'es obligatoria: defínela en las variables de entorno del servidor.'
        )


# ---------------------------------------------------------------------------
# Hosts permitidos
# ---------------------------------------------------------------------------
# Con DEBUG=True, Django ignora ALLOWED_HOSTS, así que en tu Mac esta lista
# vacía no da ningún problema. En producción se rellena desde el .env del
# servidor, por ejemplo: DJANGO_ALLOWED_HOSTS=tai.antoniogonzalez.dev
_allowed_hosts_env = os.environ.get('DJANGO_ALLOWED_HOSTS', '')
ALLOWED_HOSTS = [h.strip() for h in _allowed_hosts_env.split(',') if h.strip()]


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    'usuarios',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',

    # WhiteNoise sirve los archivos estáticos (CSS/JS del admin) directamente
    # desde Gunicorn, sin necesitar un servidor web aparte para ello. Tiene
    # que ir justo después de SecurityMiddleware: es el orden que exige su
    # propia documentación.
    'whitenoise.middleware.WhiteNoiseMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'tai_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'tai_project.wsgi.application'


# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------
# Si existe la variable DATABASE_URL (la define docker-compose en el
# servidor) usamos PostgreSQL. Si no existe —como en tu Mac ahora mismo—
# seguimos usando SQLite exactamente igual que hasta hoy.
#
# dj_database_url.parse() convierte una URL de conexión tipo:
#   postgres://usuario:contraseña@host:5432/nombre_bd
# en el diccionario que Django espera en DATABASES['default']. No hace falta
# tocar ni un modelo: Django abstrae el motor de base de datos.
_database_url = os.environ.get('DATABASE_URL')

if _database_url:
    DATABASES = {
        'default': dj_database_url.parse(_database_url, conn_max_age=600)
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'es-es'

TIME_ZONE = 'Europe/Madrid'

USE_I18N = True

USE_TZ = True


# ---------------------------------------------------------------------------
# Archivos estáticos
# ---------------------------------------------------------------------------
STATIC_URL = 'static/'

# Carpeta donde "collectstatic" reúne todos los archivos estáticos (admin,
# DRF) para que Gunicorn + WhiteNoise los sirvan en producción. En tu Mac no
# se usa: runserver sirve los estáticos directamente sin este paso.
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Almacenamiento con compresión y con hash en el nombre de archivo, para que
# el navegador pueda cachear los estáticos sin riesgo de servir una versión
# antigua después de actualizar la aplicación.
# Al definir STORAGES, Django deja de usar sus valores por defecto para TODO
# el almacenamiento de archivos, no solo para los estaticos. Por eso hay que
# declarar tambien 'default': es el almacenamiento que usa tu FileField de
# los CV (ruta_cv en models.py). Sin esta clave, cualquier subida de CV
# fallaria con "Could not find config for 'default' in settings.STORAGES".
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
# En producción, frontend y backend se sirven bajo el mismo dominio a través
# de Caddy (tudominio.dev/ y tudominio.dev/api/), así que para el navegador
# son el mismo origen y no hace falta CORS en absoluto.
#
# En desarrollo, en cambio, el frontend corre en localhost:5173 (Vite) y el
# backend en localhost:8000 (Django): son orígenes distintos, así que
# mantenemos CORS abierto solo mientras DEBUG=True.
CORS_ALLOW_ALL_ORIGINS = DEBUG


# ---------------------------------------------------------------------------
# Seguridad en producción (detrás de Caddy)
# ---------------------------------------------------------------------------
# Caddy habla HTTPS con el navegador del usuario, pero reenvía la petición a
# Django por HTTP normal dentro de la red interna de Docker. Django necesita
# saber que, aunque reciba HTTP, la conexión original era HTTPS; para eso lee
# la cabecera X-Forwarded-Proto que añade Caddy a cada petición.
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    # Dominios desde los que se aceptan peticiones con cookies de sesión (las
    # usa el admin de Django). Mismos hosts de ALLOWED_HOSTS, pero con el
    # esquema https:// delante, que es el formato que exige esta variable.
    CSRF_TRUSTED_ORIGINS = [f'https://{host}' for host in ALLOWED_HOSTS]


REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
}
