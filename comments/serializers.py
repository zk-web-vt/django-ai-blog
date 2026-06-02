from rest_framework import serializers
from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'name', 'email', 'url', 'text', 'created_time', 'post']

    def create(self, validated_data):
        # 创建评论时不需 post 由前端传
        return Comment.objects.create(**validated_data)