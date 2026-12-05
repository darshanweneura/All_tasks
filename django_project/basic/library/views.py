from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.

def book(request):
    return HttpResponse("book pages")

def home(request):
    return HttpResponse("Hello world")

def hello(request):
    return render(request, "index.html")

def book_details(request, book_id, book_author):
    return HttpResponse(
        f"Book id is: {book_id}\n"
        f"Book author name: {book_author}"
        )