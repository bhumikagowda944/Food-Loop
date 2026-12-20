from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import LoginView

from accounts.forms.login import LoginForm
from accounts.security import get_safe_redirect, set_session_expiry   # Varshini
from accounts.throttle import clear_failures, is_locked, record_failure  # Varshini


class CustomLoginView(LoginView):
    template_name = "accounts/login.html"          # Bhumika
    authentication_form = LoginForm
    redirect_authenticated_user = True             # already logged in -> skip the login page

    def post(self, request, *args, **kwargs):
        # too many wrong attempts: don't even check the password
        if is_locked(request):
            messages.error(request, "Too many failed attempts. Try again after 10 minutes.")
            form = LoginForm(request)
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        record_failure(self.request)
        return super().form_invalid(form)

    def form_valid(self, form):
        response = super().form_valid(form)        # this logs the user in
        clear_failures(self.request)
        set_session_expiry(self.request, form.cleaned_data.get("remember_me"))
        return response

    def get_success_url(self):
        # go to ?next= if it is safe, otherwise to the dashboard page
        return get_safe_redirect(self.request, settings.LOGIN_REDIRECT_URL)
