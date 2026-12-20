from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.generic import RedirectView, TemplateView

from accounts.models import User
from accounts.permissions import RoleRequiredMixin

# which dashboard each role should land on
DASHBOARD_FOR_ROLE = {
    "DONOR": "dashboards:donor",
    "NGO": "dashboards:ngo",
    "COLLECTOR": "dashboards:collector",
    "ADMIN": "dashboards:admin",
}


class HomeView(LoginRequiredMixin, RedirectView):
    """Login sends everyone here, then we forward them by role."""

    def get_redirect_url(self, *args, **kwargs):
        return reverse(DASHBOARD_FOR_ROLE[self.request.user.role])


# never_cache = browser will not show this page again with the Back button after logout
@method_decorator(never_cache, name="dispatch")
class BaseDashboard(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/dashboard.html"
    title = ""
    text = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        context["text"] = self.text
        return context


class DonorDashboard(BaseDashboard):
    allowed_roles = ("DONOR",)
    title = "Donor Dashboard"
    text = "Post your surplus food and check pickup status here."


class NGODashboard(BaseDashboard):
    allowed_roles = ("NGO",)
    title = "NGO Dashboard"
    text = "Find food donations near you and claim them."


class CollectorDashboard(BaseDashboard):
    allowed_roles = ("COLLECTOR",)
    title = "Collector Dashboard"
    text = "See pickups and coordinate collection from donors."


class AdminDashboard(BaseDashboard):
    allowed_roles = ("ADMIN",)
    title = "Admin Dashboard"
    text = "Check users and verify NGOs and collectors."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rows = User.objects.values("role").annotate(total=Count("id"))
        context["counts"] = {row["role"]: row["total"] for row in rows}
        context["pending"] = User.objects.filter(is_verified=False, role__in=["NGO", "COLLECTOR"])
        return context
