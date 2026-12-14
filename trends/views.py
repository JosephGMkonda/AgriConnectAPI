from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from users.authentication import SupabaseJWTAuthentication

from .models import Trend
from .serializers import TrendSerializer


class TrendViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Trend.objects.all()
    serializer_class = TrendSerializer
    authentication_classes = [SupabaseJWTAuthentication]
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Trend.objects.filter(is_active=True)
        search = (self.request.query_params.get('search') or '').strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(meta__icontains=search)
            )
        return queryset
