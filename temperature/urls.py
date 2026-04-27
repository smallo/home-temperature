from django.urls import include, path
from rest_framework.routers import DefaultRouter

from temperature import views, views_api

router = DefaultRouter()
router.register(r"temperatures", views_api.TemperatureViewSet, basename="temperatures")
router.register(r"temperaturehourlys", views_api.TemperatureHourlyViewSet, basename="temperaturehourlys")
router.register(r"temperaturedailys", views_api.TemperatureDailyViewSet, basename="temperaturedailys")
router.register(r"temperaturemonthlys", views_api.TemperatureMonthlyViewSet, basename="temperaturemonthlys")
router.register(r"configurations", views_api.ConfigurationViewSet, basename="configurations")

urlpatterns = [
    path("", views.index, name="index"),
    path("api/", include(router.urls)),
]
