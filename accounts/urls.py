from django.urls import path

from .views import dashboard
from .views.login import (
    ForgotPasswordView,
    LoginView,
    ResetPasswordCompleteView,
    ResetPasswordConfirmView,
    ResetPasswordDoneView,
    logout_view,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", logout_view, name="logout"),
    path(
        "forgot-password/",
        ForgotPasswordView.as_view(),
        name="password_reset",
    ),
    path(
        "reset/done/",
        ResetPasswordDoneView.as_view(),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        ResetPasswordConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "reset/complete/",
        ResetPasswordCompleteView.as_view(),
        name="password_reset_complete",
    ),
    path(
        "dashboard/food-business/",
        dashboard.food_business_dashboard,
        name="food_business_dashboard",
    ),
    path(
        "dashboard/event-donor/",
        dashboard.event_donor_dashboard,
        name="event_donor_dashboard",
    ),
    path(
        "dashboard/receiver/",
        dashboard.receiver_dashboard,
        name="receiver_dashboard",
    ),
    path(
        "dashboard/volunteer/",
        dashboard.volunteer_dashboard,
        name="volunteer_dashboard",
    ),
    path(
        "dashboard/admin/",
        dashboard.admin_dashboard,
        name="admin_dashboard",
    ),
]
