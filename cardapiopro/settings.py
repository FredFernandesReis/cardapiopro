
"""
Configurações do CardápioPro - SaaS de Cardápio Online
"""
import os
import base64
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from cryptography.hazmat.primitives import serialization

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get('DEBUG', 'True').strip().lower() in {'true', '1', 'yes'}

SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('Defina SECRET_KEY no ambiente de produção.')
    SECRET_KEY = 'django-insecure-local-development-only'
elif not DEBUG and len(SECRET_KEY) < 50:
    raise ImproperlyConfigured('SECRET_KEY deve ter ao menos 50 caracteres em produção.')

hosts_env = os.environ.get('ALLOWED_HOSTS')
if not DEBUG and not hosts_env:
    raise ImproperlyConfigured('Defina ALLOWED_HOSTS no ambiente de produção.')

ALLOWED_HOSTS = [
    host.strip()
    for host in (
        hosts_env
        or 'localhost,127.0.0.1,.ngrok-free.app,.ngrok.io,.ngrok.app'
    ).split(',')
    if host.strip()
]
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured('ALLOWED_HOSTS deve conter ao menos um host.')

CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()
]

# ngrok envia HTTPS mas o Django recebe HTTP localmente
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True

# Cookies funcionam corretamente via ngrok em desenvolvimento
if DEBUG:
    CSRF_COOKIE_SECURE = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SAMESITE = 'Lax'
else:
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = os.environ.get(
        'SECURE_SSL_REDIRECT', 'True'
    ).strip().lower() in {'true', '1', 'yes'}
    SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '0'))

SITE_URL = os.environ.get('SITE_URL', 'http://localhost:8000')


# ==========================================================
# CONFIGURAÇÃO DAS NOTIFICAÇÕES PUSH (VAPID)
# ==========================================================

VAPID_PUBLIC_KEY = (
    'BLZ7hPsYGPcQKhEWsEAtrg5cQhuYDHypkAIcFF566CLF24eHdaEjOoErN_Xq-z-sp2iBwShOHILcDEJNS8BJOEo'
)

# Busca a chave privada no ambiente ou no arquivo local.
_chave_privada_original = os.environ.get('VAPID_PRIVATE_KEY')

if not _chave_privada_original:
    arquivo_vapid = BASE_DIR / '.vapid_private.pem'

    if arquivo_vapid.exists():
        _chave_privada_original = arquivo_vapid.read_text(encoding='utf-8')

if not _chave_privada_original:
    VAPID_PRIVATE_KEY = None

elif '-----BEGIN' in _chave_privada_original:
    # Converte a chave PEM para Base64 URL-safe,
    # formato aceito pelo pywebpush.
    _chave_objeto = serialization.load_pem_private_key(
        _chave_privada_original.encode('utf-8'),
        password=None,
    )

    _chave_der = _chave_objeto.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    VAPID_PRIVATE_KEY = base64.urlsafe_b64encode(
        _chave_der
    ).decode('ascii').rstrip('=')

else:
    VAPID_PRIVATE_KEY = _chave_privada_original

VAPID_CLAIMS = {
    'sub': 'mailto:suporte@cardapiopro.online'
}


# ==========================================================
# APLICATIVOS
# ==========================================================

INSTALLED_APPS = [
    'daphne',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'channels',
    'core',
    'lojas',
    'cardapio',
    'pedidos',
    'clientes',
    'notificacoes',
]


# ==========================================================
# MIDDLEWARE
# ==========================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'core.middleware.NgrokCsrfMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'cardapiopro.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.loja_context',
                'notificacoes.context_processors.vapid_public_key',
            ],
        },
    },
]


WSGI_APPLICATION = 'cardapiopro.wsgi.application'
ASGI_APPLICATION = 'cardapiopro.asgi.application'


# ==========================================================
# BANCO DE DADOS
# ==========================================================

if os.environ.get('DATABASE_URL'):
    DATABASES = {
        'default': dj_database_url.config(
            default=os.environ.get('DATABASE_URL'),
            conn_max_age=600,
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# ==========================================================
# CHANNELS - REDIS EM PRODUÇÃO / IN-MEMORY EM DESENVOLVIMENTO
# ==========================================================

if os.environ.get('REDIS_URL'):
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [os.environ.get('REDIS_URL')],
            },
        },
    }
else:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels.layers.InMemoryChannelLayer',
        },
    }


# ==========================================================
# SENHAS
# ==========================================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ==========================================================
# IDIOMA E HORÁRIO
# ==========================================================

LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True


# ==========================================================
# ARQUIVOS ESTÁTICOS
# ==========================================================

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

if not DEBUG:
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'


# ==========================================================
# MÍDIA
# ==========================================================

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ==========================================================
# LOGIN
# ==========================================================

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'


# ==========================================================
# UPLOAD DE IMAGENS
# ==========================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880


# ==========================================================
# WHATSAPP API
# ==========================================================

WHATSAPP_API_URL = os.environ.get('WHATSAPP_API_URL', '')
WHATSAPP_API_TOKEN = os.environ.get('WHATSAPP_API_TOKEN', '')
WHATSAPP_INSTANCE = os.environ.get('WHATSAPP_INSTANCE', '')
