import dj_database_url
from firebase_admin import credentials
from datetime import timedelta
from pathlib import Path
import os
from celery.schedules import crontab
from environ import Env

env = Env()
env.read_env()

ENVIRONMENT = os.getenv("ENVIRONMENT", default="production")

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv("SECRET_KEY")

ENCRYPT_KEY = os.getenv("ENCRYPT_KEY")
ENCRYPT = os.getenv("ENCRYPT")

USE_L10N = True

# SECURITY WARNING: don't run with debug turned on in production!
if ENVIRONMENT == "development" :
    DEBUG = True
else:
    DEBUG = False

ALLOWED_HOSTS = [
    'localhost', '127.0.0.1',
    '.ngrok-free.app',
    'resq-zqbn.onrender.com',
    'resq-celery.onrender.com',
    'resqserver.up.railway.app']

CSRF_TRUSTED_ORIGINS = [
    'https://resq-celery.onrender.com',
    'https://resq-zqbn.onrender.com',
    'https://resqserver.up.railway.app']



# Application definition

INSTALLED_APPS = [
    'daphne',
    'channels',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'oauth2_provider',
    'social_django',
    'rest_framework_social_oauth2',
    'django_celery_beat',
    'authenticate',
    'profiles',
    'resq_maps',
    'resq_aware',
    'resq_alerts',
    
    
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    
]



ROOT_URLCONF = 'ResQ.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ResQ.wsgi.application'
ASGI_APPLICATION = 'ResQ.asgi.application'

# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

if ENVIRONMENT == 'production':
    DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv("POSTGRESQL_ADDON_DB"),  
        'USER': os.getenv("POSTGRESQL_ADDON_USER"),  
        'PASSWORD': os.getenv("POSTGRESQL_ADDON_PASSWORD"),  
        'HOST': os.getenv("POSTGRESQL_ADDON_HOST"),  
        'PORT': os.getenv("POSTGRESQL_ADDON_PORT"), 
        'POOL_OPTIONS': {  
                'POOL_SIZE': 3,      
                'MAX_OVERFLOW': 2,   
                'RECYCLE': 3600,     
                'TIMEOUT': 30,       
            },
            'DISABLE_SERVER_SIDE_CURSORS': True, 
            'OPTIONS': {
                'sslmode': 'require', 
            },
    }
}
    
if ENVIRONMENT == "production":
    MONGO_URI = os.getenv('MONGO_URL')
else:
    MONGO_URI ="mongodb://localhost:27017/"

# SETUP CHANNELS HOST

if ENVIRONMENT == "production":
    REDIS_URL= os.getenv('REDIS_URL')
else:
    REDIS_URL = 'redis://localhost:6379/0'
            

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
             "hosts":[REDIS_URL]
        },
    },
}


# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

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


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = "authenticate.User"

REST_FRAMEWORK = {

    'DEFAULT_AUTHENTICATION_CLASSES': (
        'authenticate.last_seen.LastSeenJWTAuthentication',
        # 'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework_social_oauth2.authentication.SocialAuthentication',
    ),
}



REST_USE_JWT = True

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':timedelta(days=15),
    'REFRESH_TOKEN_LIFETIME':timedelta(days=30),
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',), 
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',), 
}

EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND")
EMAIL_HOST = os.environ.get("EMAIL_HOST")  
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL")



MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME")

GRAPH_HOPPER_API_KEY = os.environ.get("GRAPH_HOPPER_API_KEY")
IMGBB_API_KEY =os.environ.get("IMGBB_API_KEY")

DEFAULT_PROFILE_PHOTO_URL = os.environ.get("DEFAULT_PROFILE_PHOTO_URL")

CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = CELERY_BROKER_URL
 
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'





STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')  
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),  
]
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')  
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),  
]


STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'



CRED = credentials.Certificate({
    "type": "service_account",
    "project_id":  os.environ.get("FIREBASE_PROJECT_ID"),
    "private_key_id":  os.environ.get("FIREBASE_PRIVATE_KEY_ID"),
    "private_key": os.environ.get("FIREBASE_PRIVATE_KEY").replace("\\n", "\n"),  
    "client_email":  os.environ.get("FIREBASE_CLIENT_EMAIL"),
    "client_id":  os.environ.get("FIREBASE_CLIENT_ID"),
    "auth_uri":  os.environ.get("FIREBASE_AUTH_URI"),
    "token_uri": os.environ.get("FIREBASE_TOKEN_URI"),
    "auth_provider_x509_cert_url": os.getenv("FIREBASE_AUTH_PROVIDER_X509_CERT_URL"),
    "client_x509_cert_url":  os.environ.get("FIREBASE_CLIENT_X509_CERT_URL"),
})


CELERY_BEAT_SCHEDULE = {
    'example-task': {
        'task': 'resq_alerts.tasks.usgs_alert.usgs_alerts',
        'schedule': 60.0,  # Runs Every 5 mins
    },
}


## ALL AUTH

SITE_ID = 1
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'APP': {
            'client_id': os.getenv("CLIENT_ID"),
            'secret': os.getenv("CLIENT_SECERT")
        },
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {
            "access_type": "online",
        },
    }
}
AUTHENTICATION_BACKENDS = (
    'social_core.backends.google.GoogleOAuth2',
    'django.contrib.auth.backends.ModelBackend',
)
SOCIAL_AUTH_GOOGLE_OAUTH2_SCOPE = ['email']
SOCIAL_AUTH_GOOGLE_OAUTH2_EXTRA_DATA = ['first_name', 'last_name']


LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
