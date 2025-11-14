"""
Admin views using Django REST Framework
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework import status
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg
from datetime import datetime, timedelta

from apps.orders.models import Order, Review, Coupon
from apps.products.models import Product, Category
from apps.authentication.models import User


@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_stats(request):
    """Get dashboard statistics"""
    try:
        # Time periods
        today = datetime.utcnow()
        last_30_days = today - timedelta(days=30)
        last_7_days = today - timedelta(days=7)
        
        # Order stats
        total_orders = Order.objects.count()
        orders_last_30_days = Order.objects(created_at__gte=last_30_days).count()
        orders_last_7_days = Order.objects(created_at__gte=last_7_days).count()
        
        # Revenue stats
        total_revenue = Order.objects.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        revenue_last_30_days = Order.objects(
            created_at__gte=last_30_days
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        revenue_last_7_days = Order.objects(
            created_at__gte=last_7_days
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # Customer stats
        total_customers = User.objects.count()
        customers_last_30_days = User.objects(
            date_joined__gte=last_30_days
        ).count()
        
        # Product stats
        total_products = Product.objects.count()
        active_products = Product.objects(is_active=True).count()
        low_stock_products = Product.objects.filter(
            track_inventory=True,
            stock_quantity__lte=10
        ).count()
        
        # Recent orders
        recent_orders = Order.objects.order_by('-created_at')[:10]
        
        # Top products
        top_products = Order.objects.aggregate(
            # This would need aggregation framework for MongoDB
        )
        
        # Order status breakdown
        order_status_counts = {}
        for status_choice in Order.ORDER_STATUS_CHOICES:
            status_key = status_choice[0]
            count = Order.objects(status=status_key).count()
            order_status_counts[status_key] = count
        
        return Response({
            'orders': {
                'total': total_orders,
                'last_30_days': orders_last_30_days,
                'last_7_days': orders_last_7_days,
            },
            'revenue': {
                'total': float(total_revenue),
                'last_30_days': float(revenue_last_30_days),
                'last_7_days': float(revenue_last_7_days),
            },
            'customers': {
                'total': total_customers,
                'last_30_days': customers_last_30_days,
            },
            'products': {
                'total': total_products,
                'active': active_products,
                'low_stock': low_stock_products,
            },
            'order_status_counts': order_status_counts,
            'recent_orders': [
                {
                    'id': str(order.id),
                    'order_number': order.order_number,
                    'customer': order.user.get_full_name() or order.user.email,
                    'total': float(order.total_amount),
                    'status': order.status,
                    'created_at': order.created_at,
                }
                for order in recent_orders
            ],
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def product_management(request):
    """Get products for admin management"""
    try:
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 20))
        search = request.GET.get('search', '')
        category = request.GET.get('category', '')
        status = request.GET.get('status', '')
        
        # Build query
        query = Product.objects()
        
        if search:
            query = query.filter(name__icontains=search)
        
        if category:
            query = query.filter(category=category)
        
        if status:
            query = query.filter(status=status)
        
        # Pagination
        skip = (page - 1) * limit
        products = query.skip(skip).limit(limit)
        total = query.count()
        
        return Response({
            'products': [
                {
                    'id': str(product.id),
                    'name': product.name,
                    'sku': product.sku,
                    'price': float(product.price),
                    'stock_quantity': product.stock_quantity,
                    'status': product.status,
                    'is_active': product.is_active,
                    'category': product.category.name if product.category else None,
                    'created_at': product.created_at,
                }
                for product in products
            ],
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit,
            }
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAdminUser])
def create_product(request):
    """Create a new product"""
    try:
        data = request.data
        
        # Create product
        product = Product(
            name=data['name'],
            slug=data['slug'],
            description=data['description'],
            short_description=data.get('short_description', ''),
            price=float(data['price']),
            compare_price=float(data.get('compare_price', 0)),
            sku=data['sku'],
            stock_quantity=int(data.get('stock_quantity', 0)),
            category=Category.objects.get(id=data['category']),
            track_inventory=data.get('track_inventory', True),
            is_active=data.get('is_active', True),
            status=data.get('status', 'draft'),
        )
        
        if data.get('brand'):
            product.brand = data['brand']
        
        if data.get('tags'):
            product.tags = data['tags']
        
        product.save()
        
        return Response({
            'message': 'Product created successfully',
            'product': {
                'id': str(product.id),
                'name': product.name,
                'sku': product.sku,
                'status': product.status,
            }
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def update_product(request, product_id):
    """Update a product"""
    try:
        product = Product.objects.get(id=product_id)
        data = request.data
        
        # Update fields
        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'price' in data:
            product.price = float(data['price'])
        if 'compare_price' in data:
            product.compare_price = float(data['compare_price'])
        if 'stock_quantity' in data:
            product.stock_quantity = int(data['stock_quantity'])
        if 'status' in data:
            product.status = data['status']
        if 'is_active' in data:
            product.is_active = data['is_active']
        
        product.save()
        
        return Response({
            'message': 'Product updated successfully',
            'product': {
                'id': str(product.id),
                'name': product.name,
                'sku': product.sku,
                'status': product.status,
            }
        })
        
    except Product.DoesNotExist:
        return Response(
            {'error': 'Product not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def delete_product(request, product_id):
    """Delete a product"""
    try:
        product = Product.objects.get(id=product_id)
        product.delete()
        
        return Response({
            'message': 'Product deleted successfully'
        })
        
    except Product.DoesNotExist:
        return Response(
            {'error': 'Product not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def order_management(request):
    """Get orders for admin management"""
    try:
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 20))
        status = request.GET.get('status', '')
        search = request.GET.get('search', '')
        
        # Build query
        query = Order.objects()
        
        if status:
            query = query.filter(status=status)
        
        if search:
            query = query.filter(
                order_number__icontains=search
            )
        
        # Pagination
        skip = (page - 1) * limit
        orders = query.skip(skip).limit(limit)
        total = query.count()
        
        return Response({
            'orders': [
                {
                    'id': str(order.id),
                    'order_number': order.order_number,
                    'customer': order.user.get_full_name() or order.user.email,
                    'email': order.user.email,
                    'total': float(order.total_amount),
                    'status': order.status,
                    'payment_status': order.payment_status,
                    'created_at': order.created_at,
                    'items_count': len(order.items),
                }
                for order in orders
            ],
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit,
            }
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def customer_management(request):
    """Get customers for admin management"""
    try:
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 20))
        search = request.GET.get('search', '')
        
        # Build query
        query = User.objects()
        
        if search:
            query = query.filter(
                __raw__={
                    '$or': [
                        {'first_name': {'$regex': search, '$options': 'i'}},
                        {'last_name': {'$regex': search, '$options': 'i'}},
                        {'email': {'$regex': search, '$options': 'i'}}
                    ]
                }
            )
        
        # Pagination
        skip = (page - 1) * limit
        users = query.skip(skip).limit(limit)
        total = query.count()
        
        return Response({
            'customers': [
                {
                    'id': str(user.id),
                    'name': user.get_full_name() or 'N/A',
                    'email': user.email,
                    'user_type': user.user_type,
                    'is_verified': user.is_verified,
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                }
                for user in users
            ],
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit,
            }
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def analytics_overview(request):
    """Get analytics overview"""
    try:
        # Get date range from query params
        days = int(request.GET.get('days', 30))
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Sales data
        sales_data = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            date_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
            date_end = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            daily_sales = Order.objects(
                created_at__gte=date_start,
                created_at__lte=date_end
            ).aggregate(
                total=Sum('total_amount'),
                count=Count('id')
            )
            
            sales_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'revenue': float(daily_sales['total'] or 0),
                'orders': daily_sales['count'] or 0,
            })
        
        # Top products
        top_products = Product.objects.order_by('-purchase_count')[:10]
        
        # Category performance
        category_performance = []
        for category in Category.objects():
            product_count = Product.objects(category=category).count()
            category_performance.append({
                'category': category.name,
                'product_count': product_count,
            })
        
        return Response({
            'sales_data': sales_data,
            'top_products': [
                {
                    'name': product.name,
                    'purchase_count': product.purchase_count,
                    'revenue': float(product.price * product.purchase_count),
                }
                for product in top_products
            ],
            'category_performance': category_performance,
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
