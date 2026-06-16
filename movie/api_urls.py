from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .import views
from .import ai_views

router=DefaultRouter()
router.register(r'movies',views.MovieViewSet)

urlpatterns=[
             path('',include(router.urls)),
             path('predict/', ai_views.PredictCategoryAPIView.as_view(), name='predict-category'),
]