import hashlib

from django.core.cache import cache

MAX_ATTEMPTS = 5       # wrong passwords allowed
LOCK_SECONDS = 600     # 10 minutes


def _cache_key(request):
    email = request.POST.get("username", "").strip().lower()
    ip = request.META.get("REMOTE_ADDR", "")
    # hash it so odd characters in the email can't break the cache key
    return "login_fail_" + hashlib.sha256(f"{email}|{ip}".encode()).hexdigest()


def is_locked(request):
    return cache.get(_cache_key(request), 0) >= MAX_ATTEMPTS


def record_failure(request):
    key = _cache_key(request)
    cache.add(key, 0, LOCK_SECONDS)    # starts the 10 minute timer on the first failure
    cache.incr(key)


def clear_failures(request):
    cache.delete(_cache_key(request))
