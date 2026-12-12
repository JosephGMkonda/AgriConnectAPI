from rest_framework import viewsets,permissions
from .serializer import CommentSerializer
from .models import Comment
from .permissions import IsAuthorOrReadOnly
from notifications.models import Notification
from notifications.utils import push_notification


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.filter(is_active=True).select_related("author","post")
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        queryset = Comment.objects.filter(is_active=True).select_related("author", "post")
        post_id = self.request.query_params.get('post')
        if post_id:
            queryset = queryset.filter(post_id=post_id)
        return queryset

    def perform_create(self, serializer):
        comment = serializer.save(author=self.request.user)
        post = comment.post
        self._refresh_comment_count(post)

        if post.author != self.request.user:
            notification = Notification.objects.create(
                recipient=post.author,
                sender=self.request.user,
                notif_type="comment",
                message=f"{self.request.user.username} commented on your post",
                link=f"/posts/{post.id}",
            )
            try:
                push_notification(notification)
            except Exception:
                # Don't fail comment creation if realtime push is unavailable.
                pass

    def perform_destroy(self, instance):
        post = instance.post
        instance.delete()
        self._refresh_comment_count(post)

    def _refresh_comment_count(self, post):
        if hasattr(post, "update_comment_count"):
            post.update_comment_count()
        else:
            post.comment_count = post.comments.filter(is_active=True).count()
            post.save(update_fields=["comment_count"])


