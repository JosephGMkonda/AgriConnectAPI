from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import (
    api_view, authentication_classes, permission_classes,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from users.authentication import SupabaseJWTAuthentication
from users.serializers import AuthorProfileSerializer
from Follow.models import Follow

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer

User = get_user_model()


def is_mutual_follow(user_a, user_b):
    """Both accounts must follow each other to be allowed to chat."""
    return (
        Follow.objects.filter(follower=user_a, following=user_b).exists()
        and Follow.objects.filter(follower=user_b, following=user_a).exists()
    )


def get_participant_ids(conversation):
    return {conversation.user1_id, conversation.user2_id}


def error_response(message, code=status.HTTP_400_BAD_REQUEST):
    return Response({'detail': message}, status=code)


@api_view(['GET'])
@authentication_classes([SupabaseJWTAuthentication])
@permission_classes([IsAuthenticated])
def eligible_users(request):
    """User ids the current user can chat with (mutual follows only)."""
    followers = set(
        Follow.objects.filter(following=request.user).values_list('follower_id', flat=True)
    )
    following = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )
    mutual = sorted(followers & following)
    return Response({'user_ids': mutual})


@api_view(['GET'])
@authentication_classes([SupabaseJWTAuthentication])
@permission_classes([IsAuthenticated])
def contacts(request):
    """Full details of users the current user can chat with (mutual follows)."""
    followers = set(
        Follow.objects.filter(following=request.user).values_list('follower_id', flat=True)
    )
    following = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )
    mutual = sorted(followers & following)
    users = User.objects.filter(id__in=mutual)
    return Response(AuthorProfileSerializer(users, many=True).data)


@api_view(['GET', 'POST'])
@authentication_classes([SupabaseJWTAuthentication])
@permission_classes([IsAuthenticated])
def conversations(request):
    user = request.user

    if request.method == 'GET':
        qs = Conversation.objects.filter(
            Q(user1=user) | Q(user2=user)
        ).select_related('user1', 'user2').order_by('-updated_at')
        return Response(ConversationSerializer(qs, many=True, context={'request': request}).data)

    # POST: get or create a conversation with another user
    raw_id = request.data.get('user_id')
    try:
        other_id = int(raw_id)
    except (TypeError, ValueError):
        return error_response('user_id is required and must be a number.')

    if other_id == user.id:
        return error_response('You cannot chat with yourself.')

    try:
        other = User.objects.get(id=other_id)
    except User.DoesNotExist:
        return error_response('User not found.', status.HTTP_404_NOT_FOUND)

    if not is_mutual_follow(user, other):
        return error_response(
            'You can only message users who follow you and whom you follow.',
            status.HTTP_403_FORBIDDEN,
        )

    first, second = (user, other) if user.id < other.id else (other, user)
    conversation, _ = Conversation.objects.get_or_create(user1=first, user2=second)
    return Response(
        ConversationSerializer(conversation, context={'request': request}).data,
        status=status.HTTP_200_OK,
    )


@api_view(['GET', 'POST'])
@authentication_classes([SupabaseJWTAuthentication])
@permission_classes([IsAuthenticated])
def messages(request, conversation_id):
    user = request.user
    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        return error_response('Conversation not found.', status.HTTP_404_NOT_FOUND)

    if user.id not in get_participant_ids(conversation):
        return error_response('You are not part of this conversation.', status.HTTP_403_FORBIDDEN)

    other = conversation.other_user(user)
    if not is_mutual_follow(user, other):
        return error_response(
            'Messaging is only available while you both follow each other.',
            status.HTTP_403_FORBIDDEN,
        )

    if request.method == 'GET':
        # newest 100 messages, then restore chronological order for display
        items = list(
            conversation.messages.select_related('sender')
            .order_by('-created_at')[:100]
        )
        items.reverse()
        return Response(MessageSerializer(items, many=True, context={'request': request}).data)

    body = str(request.data.get('body', '')).strip()
    if not body:
        return error_response('Message cannot be empty.')
    if len(body) > 4000:
        return error_response('Message is too long (max 4000 characters).')

    message = Message.objects.create(
        conversation=conversation,
        sender=user,
        body=body,
    )
    conversation.save(update_fields=['updated_at'])
    return Response(
        MessageSerializer(message, context={'request': request}).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@authentication_classes([SupabaseJWTAuthentication])
@permission_classes([IsAuthenticated])
def mark_read(request, conversation_id):
    user = request.user
    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        return error_response('Conversation not found.', status.HTTP_404_NOT_FOUND)

    if user.id not in get_participant_ids(conversation):
        return error_response('You are not part of this conversation.', status.HTTP_403_FORBIDDEN)

    updated = conversation.messages.filter(
        read_at__isnull=True
    ).exclude(sender=user).update(read_at=timezone.now())
    return Response({'updated': updated})
