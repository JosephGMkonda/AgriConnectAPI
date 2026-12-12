from rest_framework import viewsets, permissions
from .models import Notification
from .serializers import NotificationSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from users.authentication import SupabaseJWTAuthentication

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    authentication_classes = [SupabaseJWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return self.request.user.notifications.all()

    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        count = self.request.user.notifications.filter(read=False).count()
        return Response({"unread_count": count})

    @action(detail=False, methods=['post'], url_path='mark_all_as_read')
    def mark_all_as_read(self, request):
        updated = self.request.user.notifications.filter(read=False).update(read=True)
        return Response({"status": "marked all as read", "count": updated})

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()
        notification.read = True
        notification.save(update_fields=['read'])
        return Response({"status": "marked as read"})
