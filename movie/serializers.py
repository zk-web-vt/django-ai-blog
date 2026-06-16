from rest_framework import serializers
from .models import Movie

class MovieSerializer(serializers.ModelSerializer):
       class Meta:
              model=Movie
              fields=['id','title','director','year','category','score','introduction']

class IntroductionRecognitionSerializer(serializers.Serializer):
              introduction=serializers.CharField(help_text='请输入剧情简介，AI 帮你判断电影类型')



