from django.shortcuts import resolve_url
from django.utils.http import url_has_allowed_host_and_scheme

REMEMBER_ME_DAYS = 14


def get_safe_redirect(request, default):
    """Return ?next= only if it points to our own site (stops open redirect attacks)."""
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return next_url
    return resolve_url(default)


def set_session_expiry(request, remember_me):
    if remember_me:
        request.session.set_expiry(60 * 60 * 24 * REMEMBER_ME_DAYS)
    else:
        request.session.set_expiry(0)      # ends when the browser is closed
