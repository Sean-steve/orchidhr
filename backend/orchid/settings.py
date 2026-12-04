import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
BASE_DIR=Path(__file__).resolve().parents[1]
ROOT=BASE_DIR.parent
SECRET_KEY=os.environ.get("DJANGO_SECRET_KEY","")
if len(SECRET_KEY)<32: raise ImproperlyConfigured("DJANGO_SECRET_KEY must contain at least 32 characters")
DEBUG=False
TESTING=os.environ.get("APP_ENV")=="test"
ALLOWED_HOSTS=[x.strip() for x in os.environ.get("ALLOWED_HOSTS","localhost,127.0.0.1").split(",") if x.strip()]
CSRF_TRUSTED_ORIGINS=[x.strip() for x in os.environ.get("CSRF_TRUSTED_ORIGINS","").split(",") if x.strip()]
INSTALLED_APPS=["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","portal"]
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","whitenoise.middleware.WhiteNoiseMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF="orchid.urls"
WSGI_APPLICATION="orchid.wsgi.application"
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
DATABASES={"default":{"ENGINE":"django.db.backends.postgresql","NAME":os.environ.get("POSTGRES_DB","orchidhr"),"USER":os.environ.get("POSTGRES_USER","orchidhr"),"PASSWORD":os.environ.get("POSTGRES_PASSWORD",""),"HOST":os.environ.get("POSTGRES_HOST","127.0.0.1"),"PORT":os.environ.get("POSTGRES_PORT","5432"),"CONN_MAX_AGE":60}}
AUTH_PASSWORD_VALIDATORS=[{"NAME":"django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},{"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator","OPTIONS":{"min_length":12}},{"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"},{"NAME":"django.contrib.auth.password_validation.NumericPasswordValidator"}]
LANGUAGE_CODE="en-ke"
TIME_ZONE="Africa/Nairobi"
USE_I18N=True
USE_TZ=True
STATIC_URL="/static/"
STATIC_ROOT=BASE_DIR/"staticfiles"
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO","https")
SECURE_SSL_REDIRECT=not TESTING and os.environ.get("FORCE_HTTPS","1")=="1"
SESSION_COOKIE_SECURE=not TESTING and os.environ.get("FORCE_HTTPS","1")=="1"
CSRF_COOKIE_SECURE=SESSION_COOKIE_SECURE
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE="Lax"
CSRF_COOKIE_SAMESITE="Lax"
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_REFERRER_POLICY="same-origin"
X_FRAME_OPTIONS="DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE=6*1024*1024
FILE_UPLOAD_MAX_MEMORY_SIZE=512*1024
SITE_DIST=ROOT/"dist"
# Explicit activation gates: approved notice, scan service, HTTPS, operational signoff.
SUBMISSIONS_ENABLED=os.environ.get("SUBMISSIONS_ENABLED","0")=="1"
PRIVACY_NOTICE_URL=os.environ.get("PRIVACY_NOTICE_URL","")
PRIVACY_NOTICE_VERSION=os.environ.get("PRIVACY_NOTICE_VERSION","")
CV_SCAN_COMMAND=os.environ.get("CV_SCAN_COMMAND","clamscan")
SITE_INDEXABLE=False
EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST=os.environ.get("SMTP_HOST","localhost")
EMAIL_PORT=int(os.environ.get("SMTP_PORT","587"))
EMAIL_HOST_USER=os.environ.get("SMTP_USER","")
EMAIL_HOST_PASSWORD=os.environ.get("SMTP_PASSWORD","")
EMAIL_USE_TLS=True
EMAIL_TIMEOUT=10
DEFAULT_FROM_EMAIL=os.environ.get("FROM_EMAIL","")
NOTIFY_EMAIL=os.environ.get("NOTIFY_EMAIL","")
