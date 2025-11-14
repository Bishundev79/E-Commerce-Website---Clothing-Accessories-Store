"""
Orders app URL configuration
"""
from django.urls import path
from . import views

urlpatterns = [
    # Order management
    path('history/', views.order_history, name='order_history'),
    path('<str:order_id>/', views.order_detail, name='order_detail'),
    path('create/', views.create_order, name='create_order'),
    path('<str:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    path('<str:order_id>/track/', views.track_order, name='track_order'),
    
    # Reviews
    path('reviews/product/<str:product_id>/', views.product_reviews, name='product_reviews'),
    path('reviews/create/', views.create_review, name='create_review'),
    
    # Coupons
    path('coupons/validate/', views.validate_coupon, name='validate_coupon'),
    
    # Wishlist
    path('wishlist/', views.get_wishlist, name='get_wishlist'),
    path('wishlist/add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<str:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    
    # Admin endpoints
    path('admin/all/', views.admin_orders, name='admin_orders'),
    path('admin/<str:order_id>/status/', views.admin_update_order_status, name='admin_update_order_status'),
]
