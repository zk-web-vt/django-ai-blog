from rest_framework import serializers
from .models import Question

class QuestionSerializer(serializers.ModelSerializer):
       class Meta:
              model=Question
              fields=['id','title','answer']

class ImageRecognitionSerializer(serializers.Serializer):
    image = serializers.ImageField(help_text='选择一张图片进行识别')
