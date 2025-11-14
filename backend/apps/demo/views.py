"""
Demo views for testing the API without MongoDB
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

@api_view(['GET'])
@permission_classes([AllowAny])
def demo_products(request):
    """Demo products endpoint"""
    demo_data = {
        "results": [
            {
                "id": "1",
                "name": "Men Navy Blue Solid Sweatshirt",
                "slug": "men-navy-blue-sweatshirt",
                "price": 25.99,
                "compare_price": 35.99,
                "category_name": "Clothing",
                "brand_name": "United Colors of Benetton",
                "is_featured": True,
                "is_in_stock": True,
                "discount_percentage": 28,
                "primary_image": "/api/placeholder/300/400",
                "short_description": "Navy solid sweatshirt with patchwork, has a round neck, long sleeves, straight hem",
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": "2", 
                "name": "Women Black Leather Jacket",
                "slug": "women-black-leather-jacket",
                "price": 89.99,
                "compare_price": 120.00,
                "category_name": "Clothing",
                "brand_name": "Fashion Brand",
                "is_featured": True,
                "is_in_stock": True,
                "discount_percentage": 25,
                "primary_image": "/api/placeholder/300/400",
                "short_description": "Premium black leather jacket with modern fit",
                "created_at": "2024-01-02T00:00:00Z"
            },
            {
                "id": "3",
                "name": "Classic Denim Jeans",
                "slug": "classic-denim-jeans", 
                "price": 45.99,
                "compare_price": 60.00,
                "category_name": "Clothing",
                "brand_name": "Denim Co",
                "is_featured": False,
                "is_in_stock": True,
                "discount_percentage": 23,
                "primary_image": "/api/placeholder/300/400",
                "short_description": "Classic fit denim jeans in blue wash",
                "created_at": "2024-01-03T00:00:00Z"
            }
        ],
        "count": 3,
        "num_pages": 1,
        "current_page": 1,
        "has_next": False,
        "has_previous": False
    }
    
    return Response(demo_data, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([AllowAny])
def demo_categories(request):
    """Demo categories endpoint"""
    demo_data = [
        {
            "id": "1",
            "name": "Clothing",
            "slug": "clothing",
            "description": "Latest fashion trends and clothing items",
            "is_active": True,
            "sort_order": 1
        },
        {
            "id": "2", 
            "name": "Accessories",
            "slug": "accessories",
            "description": "Complete your look with our accessories",
            "is_active": True,
            "sort_order": 2
        }
    ]
    
    return Response(demo_data, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([AllowAny])
def api_status(request):
    """API status endpoint"""
    return Response({
        "status": "success",
        "message": "E-Commerce API is running successfully!",
        "version": "1.0.0",
        "endpoints": {
            "products": "/api/demo/products/",
            "categories": "/api/demo/categories/",
            "documentation": "/api/docs/"
        }
    }, status=status.HTTP_200_OK)
