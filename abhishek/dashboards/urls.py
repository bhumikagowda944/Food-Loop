from django.urls import path

from . import views

app_name = "dashboards"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("donor/", views.DonorDashboard.as_view(), name="donor"),
    path("ngo/", views.NGODashboard.as_view(), name="ngo"),
    path("collector/", views.CollectorDashboard.as_view(), name="collector"),
    path("admin/", views.AdminDashboard.as_view(), name="admin"),
]
