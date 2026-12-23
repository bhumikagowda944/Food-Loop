"""core: views. Shared helpers every squad uses: units (FL-030), distance (FL-031)."""

from django.db import connection
from django.http import HttpResponse


def home(request):
    """A plain page that proves the setup: Django runs and talks to PostgreSQL.
    FL-019 (Hemanth) replaces it with the real home page on base.html."""
    with connection.cursor() as cursor:
        cursor.execute("SHOW server_version")
        version = cursor.fetchone()[0].split()[0]
    return HttpResponse(f"Food Loop is running.\nDatabase: PostgreSQL {version}\n",
                        content_type="text/plain; charset=utf-8")
