from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from .models import Question, QuestionAnswer
from .serializers import QuestionSerializer, QuestionAnswerSerializer


class QuestionViewSet(viewsets.ModelViewSet):
    serializer_class = QuestionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = Question.objects.select_related('author').annotate(
            answers_total=Count('answers')
        ).order_by('-created_at')

        category = self.request.query_params.get('category')
        if category and category != 'All':
            qs = qs.filter(category=category)

        answered = self.request.query_params.get('answered')
        if answered == 'true':
            qs = qs.filter(answers_total__gt=0)
        elif answered == 'false':
            qs = qs.filter(answers_total=0)

        search = self.request.query_params.get('search')
        if search:
            from django.db.models import Q
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search) | Q(category__icontains=search))

        author = self.request.query_params.get('author')
        if author:
            qs = qs.filter(author_id=author)

        return qs

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        Question.objects.filter(pk=obj.pk).update(views_count=obj.views_count + 1)
        obj.refresh_from_db(fields=['views_count'])
        serializer = self.get_serializer(obj)
        return Response(serializer.data)

    @action(detail=True, methods=['get', 'post'], url_path='answers')
    def answers(self, request, pk=None):
        question = self.get_object()
        if request.method == 'GET':
            qs = question.answers.select_related('author').all()
            return Response(QuestionAnswerSerializer(qs, many=True).data)

        serializer = QuestionAnswerSerializer(data={**request.data, 'question': question.id})
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)
        return Response(serializer.data, status=201)
