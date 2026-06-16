from rest_framework import viewsets
from .models import Movie
from .serializers import MovieSerializer
from django.shortcuts import render

class MovieViewSet(viewsets.ModelViewSet):
        queryset=Movie.objects.all()
        serializer_class=MovieSerializer

def movie_list_page(request):
        return render(request,'movie_list.html')

