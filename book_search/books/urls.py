from django.urls import path, include
from books import views
from rest_framework.routers import DefaultRouter
from .views import BookViewSet, RecommendationViewSet

urlpatterns = [
    path('search/', views.search_books, name='search_books')
]

#url for 2nd task 
from .views import BookViewSet, RecommendationViewSet, LikeViewSet, CommentViewSet

router = DefaultRouter()
router.register(r'books', BookViewSet)
router.register(r'recommendations', RecommendationViewSet)
router.register(r'likes', LikeViewSet)
router.register(r'comments', CommentViewSet)

urlpatterns += [
    path('', include(router.urls)),
]

