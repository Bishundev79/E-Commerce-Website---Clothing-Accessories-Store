"""
Demo URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.demo_products, name='demo-products'),
    path('categories/', views.demo_categories, name='demo-categories'),
    path('status/', views.api_status, name='api-status'),
]
