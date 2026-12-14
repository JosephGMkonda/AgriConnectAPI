from rest_framework import serializers
from .models import Trend


class TrendSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trend
        fields = ['id', 'title', 'meta', 'icon', 'link', 'category', 'created_at']
        read_only_fields = fields
