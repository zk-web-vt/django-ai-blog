from rest_framework import viewsets
from .models import Book
from .serializers import BookSerializer
from django.shortcuts import render

class BookViewSet(viewsets.ModelViewSet):
        queryset=Book.objects.all()
        serializer_class=BookSerializer

def book_list_page(request):
     return render(request,'books.html')