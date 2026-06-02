from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, ai_views

router = DefaultRouter()
router.register(r'posts', views.PostViewSet)
router.register(r'categories', views.CategoryViewSet)
router.register(r'tags', views.TagViewSet)

urlpatterns = [
    path('recognize/', ai_views.recognize_image, name='recognize'),
    path('', include(router.urls)),
    path('create-post/', ai_views.create_post_with_tags, name='create-post'),
]