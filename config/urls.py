"""Food Loop URLs. Each squad adds its app's urls.py here with include()."""

from django.contrib import admin
from django.urls import path

from core.views import home

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
]
