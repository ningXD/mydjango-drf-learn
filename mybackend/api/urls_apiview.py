from django.urls import path
from .views import AuthorDetailView, BookListView
from .views import AuthorListView
from .views import BookDetailFirstView
from .views import BookCreateView
from .views import AuthorCreateView
from .views import BookDetailView

urlpatterns = [
    path('books/', BookListView.as_view(), name='book-list'),
    path('authors/', AuthorListView.as_view(), name='author-list'),
    path('books/first/', BookDetailFirstView.as_view(), name='book-detail-first'),
    path('books/create/', BookCreateView.as_view(), name='book-create'),
    path('authors/create/', AuthorCreateView.as_view(), name='author-create'),
    path('books/<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('authors/<int:pk>/', AuthorDetailView.as_view(), name='author-detail'),
]