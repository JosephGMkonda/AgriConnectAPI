from django.http import JsonResponse


def health(request):
    """Lightweight endpoint for uptime/keep-alive pingers. No DB or auth needed."""
    return JsonResponse({"status": "ok"})
