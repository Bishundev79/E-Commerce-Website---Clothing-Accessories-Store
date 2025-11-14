"""
Product URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Categories
    path('categories/', views.categories, name='categories'),
    path('categories/<str:category_id>/', views.category_detail, name='category_detail'),
    
    # Brands
    path('brands/', views.brands, name='brands'),
    path('brands/<str:brand_id>/', views.brand_detail, name='brand_detail'),
    
    # Products
    path('', views.products, name='products'),
    path('<str:product_id>/', views.product_detail, name='product_detail'),
    path('slug/<str:slug>/', views.product_by_slug, name='product_by_slug'),
    path('featured/', views.featured_products, name='featured_products'),
    path('<str:product_id>/related/', views.related_products, name='related_products'),
    
    # Search
    path('search/', views.search_products, name='search_products'),
    
    # Attributes
    path('attributes/', views.product_attributes, name='product_attributes'),
]
