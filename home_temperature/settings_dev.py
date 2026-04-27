from home_temperature.settings import *  # noqa: F403

# Override some settings for local development (mocks + SQLite).

USE_MOCK = True
GPIO_HEATER_ACTIVATION_PIN = 88

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": str(BASE_DIR / "home_temperature.sqlite3"),
    },
}
