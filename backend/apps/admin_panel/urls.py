"""
Admin app URL configuration
"""
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.dashboard_stats, name='admin_dashboard'),
    path('analytics/', views.analytics_overview, name='admin_analytics'),
    
    # Product management
    path('products/', views.product_management, name='admin_products'),
    path('products/create/', views.create_product, name='admin_create_product'),
    path('products/<str:product_id>/update/', views.update_product, name='admin_update_product'),
    path('products/<str:product_id>/delete/', views.delete_product, name='admin_delete_product'),
    
    # Order management
    path('orders/', views.order_management, name='admin_orders'),
    
    # Customer management
    path('customers/', views.customer_management, name='admin_customers'),
]
