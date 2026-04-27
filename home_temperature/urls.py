from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "temperature/login/",
        auth_views.LoginView.as_view(template_name="temperature/login.html"),
        name="login",
    ),
    path("temperature/", include(("temperature.urls", "temperature"), namespace="temperature")),
]
