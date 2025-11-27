from django.shortcuts import render
from django.http import JsonResponse
import requests
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.conf import settings
from django_filters.rest_framework import DjangoFilterBackend
from .models import Book, Recommendation, Like, Comment
from .serializers import BookSerializer, RecommendationSerializer, LikeSerializer, CommentSerializer
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import IsAuthenticated
import logging


API_KEY = 'AIzaSyAnGyz-enEPj4ZNkvXHOmk6xSyfK2cl5oA'

def search_books(request):
    print('test')
    query = request.GET.get('q', '')
    author = request.GET.get('author', '')
    category = request.GET.get('category', '')
    search_query = f"{query}:inauthor:{author}+subject:{category}"
    url = f'https://www.googleapis.com/books/v1/volumes?q={search_query}&key={API_KEY}'

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        books = data.get('items', [])

        results = []
        for book in books:
            info = book.get('volumeInfo', {})
            results.append({
                'title': info.get('title', 'No title available'),
                'authors': info.get('authors', []),
                'description': info.get('description', 'No description available'),
                'cover_image': info.get('imageLinks', {}).get('thumbnail', 'No cover image available'),
                'ratings': info.get('averageRating', 'No rating available')
            })
        return JsonResponse(results, safe=False)   
    except requests.exceptions.RequestException as e:
        return JsonResponse({'error': str(e)}, status=500)


# ViewSets
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['genre', 'average_rating', 'publication_date']

    def create(self, request, *args, **kwargs):
        # Create or retrieve the book entry
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book, created = Book.objects.get_or_create(**serializer.validated_data)

        # Create a new recommendation
        # recommendation = Recommendation.objects.create(user=request.user, book=book)

        recommendation = Recommendation.objects.create(user=None, book=book)
        headers = self.get_success_headers(serializer.data)
        serializer = self.get_serializer(book)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

#logger = logging.getLogger(__name__)

class RecommendationViewSet(viewsets.ModelViewSet):
    queryset = Recommendation.objects.all()
    serializer_class = RecommendationSerializer
    permission_classes = [AllowAny]  # Allow any access

    def create(self, request, *args, **kwargs):
        #logger.info(f"Request user: {request.user}")

        book_data = request.data.get('book')
        if not book_data or not book_data.get('google_books_id'):
            return Response({"error": "Book data with 'google_books_id' is required"}, status=status.HTTP_400_BAD_REQUEST)

        book, created = Book.objects.get_or_create({
     
                'title': book_data['title'],
                'author': book_data['author'],
                'description': book_data.get('description', ''),
                'cover_image': book_data.get('cover_image', ''),
                'average_rating': book_data.get('average_rating', None),
                'publication_date': book_data.get('publication_date', None),
            }
        )

        user = request.user if not isinstance(request.user, AnonymousUser) else None
        logger.info(f"Processed user: {user}")

        if user is None:
            return Response({"error": "User must be authenticated to create a recommendation"}, status=status.HTTP_401_UNAUTHORIZED)

        recommendation = Recommendation.objects.create(user=user, book=book)
        serializer = self.get_serializer(recommendation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
class LikeViewSet(viewsets.ModelViewSet):
    queryset = Like.objects.all()
    serializer_class = LikeSerializer
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def create(self, request, *args, **kwargs):
        user = request.user
        if user.is_anonymous:
            return Response({"error": "User must be authenticated to like a recommendation"}, status=status.HTTP_401_UNAUTHORIZED)
        
        recommendation_id = request.data.get('recommendation')
        if not recommendation_id:
            return Response({"error": "Recommendation ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            recommendation = Recommendation.objects.get(id=recommendation_id)
        except Recommendation.DoesNotExist:
            return Response({"error": "Recommendation not found"}, status=status.HTTP_404_NOT_FOUND)

        # Check if the user has already liked this recommendation
        if Like.objects.filter(user=user, recommendation=recommendation).exists():
            return Response({"error": "You have already liked this recommendation"}, status=status.HTTP_400_BAD_REQUEST)

        # Create the Like instance
        like = Like.objects.create(user=user, recommendation=recommendation)
        serializer = self.get_serializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        user = request.user
        if user.is_anonymous:
            return Response({"error": "User must be authenticated to unlike a recommendation"}, status=status.HTTP_401_UNAUTHORIZED)
        
        like_id = kwargs.get('pk')
        if not like_id:
            return Response({"error": "Like ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            like = Like.objects.get(id=like_id, user=user)
        except Like.DoesNotExist:
            return Response({"error": "Like not found or not owned by the user"}, status=status.HTTP_404_NOT_FOUND)

        like.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [AllowAny]  # Ensure users are authenticated

    def create(self, request, *args, **kwargs):
        user = request.user
        recommendation_id = request.data.get('recommendation')
        text = request.data.get('text')

        if not recommendation_id:
            return Response({"error": "Recommendation ID is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        if not text:
            return Response({"error": "Comment text is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            recommendation = Recommendation.objects.get(id=recommendation_id)
        except Recommendation.DoesNotExist:
            return Response({"error": "Recommendation not found"}, status=status.HTTP_404_NOT_FOUND)

        # Create the Comment instance
        comment = Comment.objects.create(user=user, recommendation=recommendation, text=text)
        serializer = self.get_serializer(comment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        user = request.user
        comment_id = kwargs.get('pk')

        if not comment_id:
            return Response({"error": "Comment ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            comment = Comment.objects.get(id=comment_id, user=user)
        except Comment.DoesNotExist:
            return Response({"error": "Comment not found or not owned by the user"}, status=status.HTTP_404_NOT_FOUND)

        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



