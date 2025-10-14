from django.urls import path, include
from configapp.views import *
from rest_framework.routers import DefaultRouter, Route

router = DefaultRouter()
router.register(r'languages', LanguageViewSet, basename='language')
router.register(r'universities', UniversityInfoViewSet, basename='universityinfo')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'subcategories', SubCategoryViewSet, basename='subcategory')
router.register(r'videos', VideoViewSet, basename='video')
router.register(r'contents', ContentViewSet, basename='content')
router.register(r'content-texts', ContentTextViewSet, basename='contenttext')
router.register(r'content-files', ContentFileViewSet, basename='contentfile')
router.register(r'content-images', ContentImageViewSet, basename='contentimage')
urlpatterns = [
    path('', include(router.urls)),
    path("pages/", PageModelsAPIView.as_view(), name="pages-root"),
    path("pages/<str:lang_code>/", PageDetailAPIView.as_view(), name="pages-by-lang"),
    path("pages/<str:lang_code>/<path:path>/", PageDetailAPIView.as_view(), name="page-detail"),
    path('videos/', ContentVideoAPIView.as_view(), name='video-list'),
    path('videos/<int:pk>/', ContentVideoDetailAPIView.as_view(), name='video-detail'),
    path('videos/<int:pk>/stream/', ContentVideoStreamAPIView.as_view(), name='video-stream'),
    # path('university/', UniversityInfoAPIView.as_view()),
    # path('university/<int:pk>/', UniversityInfoDetailAPIView.as_view()),
    # path('categories/', CategoryAPIView.as_view()),
    # path('categories/<int:pk>/', CategoryDetailAPIView.as_view()),
    # path('subcategories/', SubCategoryAPIView.as_view()),
    # path('subcategories/<int:pk>/', SubCategoryDetailAPIView.as_view()),
    # path('videos/', VideoAPIView.as_view(), name='video-list'),
    # path('videos/<int:pk>/', VideoDetailAPIView.as_view(), name='video-detail'),
    # path('content-videos/', ContentVideoAPIView.as_view(), name='content-video-list'),
    # path('content-videos/<int:pk>/', ContentVideoDetailAPIView.as_view(), name='content-video-detail'),

]
