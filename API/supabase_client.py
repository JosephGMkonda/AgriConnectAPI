"""Lazy Supabase storage client.

Creating the client at module import time crashes the whole Django app when
SUPABASE_URL / SUPABASE_SERVICE_KEY are not configured (e.g. a fresh Railway
deployment). Creating it only when a file is actually uploaded keeps the API
startable and gives a clear error instead.
"""

from django.conf import settings

_client = None


def get_supabase():
    global _client
    if _client is None:
        url = getattr(settings, 'SUPABASE_URL', None)
        key = (
            getattr(settings, 'SUPABASE_SERVICE_KEY', None)
            or getattr(settings, 'SUPABASE_ANON_KEY', None)
        )
        if not url or not key:
            raise RuntimeError(
                'Supabase storage is not configured. Set SUPABASE_URL and '
                'SUPABASE_SERVICE_KEY in the environment (Railway variables).'
            )
        from supabase import create_client
        _client = create_client(url, key)
    return _client
