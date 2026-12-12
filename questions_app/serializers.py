from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Question, QuestionAnswer

User = get_user_model()


class QuestionAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class QuestionAnswerSerializer(serializers.ModelSerializer):
    author = QuestionAuthorSerializer(read_only=True)

    class Meta:
        model = QuestionAnswer
        fields = ['id', 'question', 'author', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']


class QuestionSerializer(serializers.ModelSerializer):
    author = QuestionAuthorSerializer(read_only=True)
    answers_count = serializers.SerializerMethodField()
    is_answered = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = [
            'id', 'author', 'title', 'description', 'category',
            'views_count', 'answers_count', 'is_answered',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'views_count', 'created_at', 'updated_at']

    def get_answers_count(self, obj):
        return obj.answers.count()

    def get_is_answered(self, obj):
        return obj.answers.exists()
