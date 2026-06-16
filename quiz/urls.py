from django.urls import path
from . import views
from . import ai_views

urlpatterns=[
    path('',views.quiz_list_page,name='quiz_list'),
    path('recognize/', ai_views.RecognizeImageAPIView.as_view(), name='recognize'),
]