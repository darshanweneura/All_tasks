from django.db import models

# Create your models here.
def book(models:Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8,decimal_places=2)