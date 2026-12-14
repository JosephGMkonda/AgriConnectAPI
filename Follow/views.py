from rest_framework import viewsets, permissions, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from notifications.models import Notification
from notifications.utils import push_notification
from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from users.authentication import SupabaseJWTAuthentication

from .models import Follow
from .serializers import followSerializer

User = get_user_model()


class FollowViewSet(viewsets.ModelViewSet):
    queryset = Follow.objects.all().select_related("follower", "following")
    serializer_class = followSerializer
    authentication_classes = [SupabaseJWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Follow.objects.filter(follower=self.request.user).select_related("follower", "following")

        following_id = self.request.query_params.get("following")
        if following_id:
            queryset = queryset.filter(following_id=following_id)
        return queryset

    def perform_create(self, serializer):
        follow = serializer.save(follower=self.request.user)
        if follow.following != self.request.user:
            notification = Notification.objects.create(
                recipient=follow.following,
                sender=self.request.user,
                notif_type="follow",
                message=f"{self.request.user.username} started following you!",
            )
            try:
                push_notification(notification)
            except Exception:
                pass


    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.follower != request.user:
            return Response(
                {"detail": "You can not unfollow on behalf of another user"},
                status=status.HTTP_403_FORBIDDEN,
            )
        self.perform_destroy(instance)
        return Response(
            {"detail": "Unfollowed successfully"}, status=status.HTTP_204_NO_CONTENT
        )

    
    @action(detail=False, methods=["get"], url_path="suggested")
    def suggested_users(self, request):
        user = request.user
        following_ids = Follow.objects.filter(follower=user).values_list("following_id", flat=True)
        queryset = (
        User.objects.exclude(id=user.id)
        .exclude(id__in=following_ids)
        .annotate(follower_count=Count("followers"))
        .order_by("-follower_count")[:10] )
        
        data = []
        for u in queryset:
            profile = getattr(u, "userprofile", None)  
            data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "avatar_url": profile.avatar_url if profile else None,
            "follower_count": u.follower_count,
            })

        return Response(data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="all-users")
    def all_users(self, request):
        """Full user directory with follow state, for the Explore 'Show more' screen.

        ?following=true -> only users the current user follows
        ?search=text    -> filter by username or email
        """
        me = request.user
        following = Follow.objects.filter(follower=me)
        following_ids = set(following.values_list("following_id", flat=True))
        follow_ids = {f.following_id: f.id for f in following}
        follower_ids = set(
            Follow.objects.filter(following=me).values_list("follower_id", flat=True)
        )

        queryset = User.objects.exclude(id=me.id).annotate(
            follower_count=Count("followers", distinct=True),
            following_count=Count("following", distinct=True),
        )

        search = (request.query_params.get("search") or "").strip()
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) | Q(email__icontains=search)
            )

        if (request.query_params.get("following") or "").lower() == "true":
            queryset = queryset.filter(id__in=following_ids)

        queryset = queryset.order_by("username")

        data = []
        for u in queryset:
            profile = getattr(u, "userprofile", None)
            data.append({
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "avatar_url": profile.avatar_url if profile else None,
                "bio": profile.bio if profile else None,
                "farmType": profile.farmType if profile else None,
                "follower_count": u.follower_count,
                "following_count": u.following_count,
                "is_following": u.id in following_ids,
                "follow_id": follow_ids.get(u.id),
                "can_message": u.id in follower_ids and u.id in following_ids,
            })

        return Response(data, status=status.HTTP_200_OK)


