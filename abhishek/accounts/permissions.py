from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class RoleRequiredMixin(LoginRequiredMixin):
    """Use on any view that only some roles may open.

    class MyView(RoleRequiredMixin, TemplateView):
        allowed_roles = ("DONOR",)

    Not logged in -> login page. Logged in with the wrong role -> 403 page.
    """
    allowed_roles = ()

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role not in self.allowed_roles:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)
