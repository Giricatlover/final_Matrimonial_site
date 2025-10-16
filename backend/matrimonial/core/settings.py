from pathlib import Path
import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-secret")
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    # --- Django core ---
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",             # ✅ Required by allauth

    # --- REST & Auth ---
    "rest_framework",
    "rest_framework.authtoken",         # ✅ Needed by dj-rest-auth
    "django_filters",
    "corsheaders",
    "channels",

    # --- Allauth (Social login core) ---
    "allauth",                          # ✅ Core allauth
    "allauth.account",                  # ✅ Account management (EmailAddress model lives here)
    "allauth.socialaccount",            # ✅ Social login base
    "allauth.socialaccount.providers.google",  # ✅ Google provider

    # --- dj-rest-auth (API wrappers for login/register/social) ---
    "dj_rest_auth",
    "dj_rest_auth.registration",

    # --- Your apps ---
    "apps.accounts",
    "apps.profiles",
    "apps.interactions",
    "apps.chat",
    "apps.payments",
    "apps.adminpanel",

    # --- Developer tools ---
    "django_extensions",
]

SITE_ID = 1



ASGI_APPLICATION = "core.asgi.application"

CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}

MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware","allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "core.urls"
TEMPLATES = [{
    "BACKEND":"django.template.backends.django.DjangoTemplates",
    "DIRS":[BASE_DIR / "templates"],
    "APP_DIRS":True,"OPTIONS":{"context_processors":[
        "django.template.context_processors.debug",
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]}},
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL  = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework_simplejwt.authentication.JWTAuthentication",
                                       "rest_framework.authentication.SessionAuthentication",),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",)
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,

    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "VERIFYING_KEY": None,
    "AUDIENCE": None,
    "ISSUER": None,

    # 👇 tell JWT to use user_id instead of id
    "USER_ID_FIELD": "user_id",        
    "USER_ID_CLAIM": "user_id",        

    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "AUTH_TOKEN_CLASSES": ("rest_framework_simplejwt.tokens.AccessToken",),
    "TOKEN_TYPE_CLAIM": "token_type",
}

CORS_ALLOW_ALL_ORIGINS = True
CSRF_TRUSTED_ORIGINS = ["http://127.0.0.1:5500"]

RAZORPAY_KEY_ID = "rzp_test_xxxxxxxx"
RAZORPAY_KEY_SECRET = "xxxxxxxxxxxxxxxx"

AUTH_USER_MODEL = "accounts.User"

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {"access_type": "online"},
    }
}

# =====================================================================
# DJANGO-ALLAUTH & DJ-REST-AUTH CONFIGURATION (Email-based User Model)
# =====================================================================

# ✅ Tell Allauth your custom user model uses email only
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = "email"

# ✅ Optional: disables double password fields in registration
ACCOUNT_SIGNUP_PASSWORD_ENTER_TWICE = False

# ✅ Optional: skip verification emails (for now)
ACCOUNT_EMAIL_VERIFICATION = "none"

# ✅ Keeps users logged in
ACCOUNT_SESSION_REMEMBER = True

# ✅ Make sure Django knows which user model to use
AUTH_USER_MODEL = "accounts.User"
