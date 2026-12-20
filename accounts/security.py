from django.core.cache import cache

MAX_ATTEMPTS = 5
WINDOW_SECONDS = 10 * 60  # 10 minutes

LOCKOUT_MESSAGE = "Too many failed attempts. Please try again in 10 minutes."


def _key(request, identifier):
    email = (identifier or "").strip().lower()
    ip = request.META.get("REMOTE_ADDR", "unknown")
    return f"login_fail:{email}:{ip}"


def is_throttled(request, identifier):
    return cache.get(_key(request, identifier), 0) >= MAX_ATTEMPTS


def record_failure(request, identifier):
    key = _key(request, identifier)
    # add() only sets the key (and starts the 10-minute window) if it doesn't exist
    if cache.add(key, 1, WINDOW_SECONDS):
        return 1
    try:
        return cache.incr(key)
    except ValueError:  # key expired between add() and incr()
        cache.set(key, 1, WINDOW_SECONDS)
        return 1


def reset_failures(request, identifier):
    cache.delete(_key(request, identifier))