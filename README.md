///                                         Django Book Recommendation System         ///
This Django application allows users to manage book recommendations, likes, and comments. It integrates with the Google Books API to fetch book details.

///                                            Overview                        ///
The application provides endpoints for:
1. Searching for books using Google Books API
2. Managing books, recommendations, likes, and comments

///                                            Requirements             ///
Python 3.x
Django
Django REST framework
django-filter
requests library
Setup

///                                           Install Dependencies       ///

bash

pip install django djangorestframework django-filter requests

///                                        Add Google Books API Key            ///

Ensure you have a Google Books API key. Replace 'AIzaSyAnGyz-enEPj4ZNkvXHOmk6xSyfK2cl5oA' with your API key in the views.py file, or set it in your settings:

after updating models:
1. python manage.py makemigrations
2. python manage.py migrate

Run the Development Server
python manage.py runserver

API Endpoints:
1. Google Books Search
Endpoint: GET /search/

Description: Searches for books using the Google Books API based on query parameters.

Query Parameters:

q: Search query (e.g., keywords)
author: Filter by author
category: Filter by category
Response Example:

[
    {
        "title": "Learn Python the Hard Way",
        "authors": ["Zed A. Shaw"],
        "description": "A book about learning Python programming.",
        "cover_image": "http://example.com/cover.jpg",
        "ratings": "4.5"
    }
]
2. Books ViewSet
Endpoints:

GET /books/
POST /books/
PUT /books/{id}/
DELETE /books/{id}/
Description: Handles CRUD operations for books.

Request Body (POST/PUT):

title: Book title
author: Book author
genre: Book genre
description: Book description
publication_date: Publication date (format: YYYY-MM-DD)
cover_image: Cover image URL (optional)
average_rating: Average rating (optional)
Example Request (POST):

curl --location 'http://localhost:8000/books/' \
--header 'Content-Type: application/json' \
--data '{
    "title": "Test Title",
    "author": "Test Author",
    "genre": "Test Genre",
    "description": "Test Description",
    "publication_date": "2017-08-24",
    "cover_image": "http://example.com/cover.jpg",
    "average_rating": 4.5
}'
3. Recommendations ViewSet
Endpoints:

GET /recommendations/
POST /recommendations/
PUT /recommendations/{id}/
DELETE /recommendations/{id}/
Description: Manages book recommendations. Requires user authentication for creation.

Request Body (POST/PUT):

book: Book data object with google_books_id, title, author, description, cover_image, average_rating, and publication_date.
Example Request (POST):

curl --location 'http://localhost:8000/recommendations/' \
--header 'Content-Type: application/json' \
--data '{
    "book": {
        "google_books_id": "12345",
        "title": "Test Title",
        "author": "Test Author",
        "description": "Test Description",
        "cover_image": "http://example.com/cover.jpg",
        "average_rating": 4.5,
        "publication_date": "2017-08-24"
    }
}'
4. Likes ViewSet
Endpoints:

GET /likes/
POST /likes/
PUT /likes/{id}/
DELETE /likes/{id}/
Description: Manages likes on recommendations.

5. Comments ViewSet
Endpoints:

GET /comments/
POST /comments/
PUT /comments/{id}/
DELETE /comments/{id}/
Description: Manages comments on recommendations.

Models
Book
title: CharField, max length 255
author: CharField, max length 255
genre: CharField, max length 255
description: TextField
publication_date: DateField
cover_image: URLField (optional)
average_rating: FloatField (optional)
Recommendation
user: ForeignKey to User, can be null
book: ForeignKey to Book
created_at: DateTimeField, auto-add current timestamp
Like
user: ForeignKey to User
recommendation: ForeignKey to Recommendation
created_at: DateTimeField, auto-add current timestamp
Comment
user: ForeignKey to User
recommendation: ForeignKey to Recommendation
content: TextField
created_at: DateTimeField, auto-add current timestamp

URL Configuration
urls.py:

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookViewSet, RecommendationViewSet, LikeViewSet, CommentViewSet, GoogleBooksSearchView

router = DefaultRouter()
router.register(r'books', BookViewSet)
router.register(r'recommendations', RecommendationViewSet)
router.register(r'likes', LikeViewSet)
router.register(r'comments', CommentViewSet)

urlpatterns = [
    path('search/', GoogleBooksSearchView.as_view(), name='search_books'),
    path('', include(router.urls)),
]

Development
For development, you may want to use Django's built-in development server:
python manage.py runserver

For testing, use Django's test framework:
python manage.py test
