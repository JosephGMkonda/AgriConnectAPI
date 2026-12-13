from rest_framework import serializers
from users.serializers import AuthorProfileSerializer
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.username', read_only=True)
    sender_avatar = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'sender_name', 'sender_avatar',
            'body', 'created_at', 'read_at', 'is_mine',
        ]
        read_only_fields = [
            'id', 'conversation', 'sender', 'sender_name', 'sender_avatar',
            'created_at', 'read_at', 'is_mine',
        ]

    def get_sender_avatar(self, obj):
        try:
            return obj.sender.userprofile.avatar_url
        except Exception:
            return None

    def get_is_mine(self, obj):
        request = self.context.get('request')
        return bool(request and request.user and obj.sender_id == request.user.id)


class ConversationSerializer(serializers.ModelSerializer):
    other_user = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id', 'other_user', 'last_message', 'unread_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = fields

    def get_other_user(self, obj):
        request = self.context.get('request')
        other = obj.other_user(request.user)
        return AuthorProfileSerializer(other).data

    def get_last_message(self, obj):
        last = obj.messages.order_by('-created_at').first()
        if not last:
            return None
        return MessageSerializer(last, context=self.context).data

    def get_unread_count(self, obj):
        request = self.context.get('request')
        return obj.messages.filter(read_at__isnull=True).exclude(sender=request.user).count()
