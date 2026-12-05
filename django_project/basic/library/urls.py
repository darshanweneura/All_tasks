from django.urls import path
from . import views


urlpatterns = [
    path('home/', views.home),
    path('book/', views.book),
    path("", views.home, name="library_home"),
    path("hello/", views.hello),
    path("book id/<int:book_id>/<str:book_author>", views.book_details)
]