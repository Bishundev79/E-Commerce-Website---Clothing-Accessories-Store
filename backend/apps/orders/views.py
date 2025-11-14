"""
Order views using Django REST Framework
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework import status
from rest_framework.response import Response
from django.utils import timezone
from datetime import datetime, timedelta
import uuid

from .models import Order, OrderItem, Address, Review, Coupon, Wishlist, OrderTracking
from .serializers import (
    OrderSerializer, CreateOrderSerializer, ReviewSerializer, 
    CreateReviewSerializer, CouponSerializer, WishlistSerializer,
    AddToWishlistSerializer
)
from apps.products.models import Product
from apps.authentication.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_history(request):
    """Get user's order history"""
    try:
        orders = Order.objects(user=request.user.id).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_detail(request, order_id):
    """Get order details"""
    try:
        order = Order.objects.get(id=order_id, user=request.user.id)
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    except Order.DoesNotExist:
        return Response(
            {'error': 'Order not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    """Create a new order"""
    try:
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        # Create order items
        order_items = []
        subtotal = 0
        
        for item_data in data['items']:
            try:
                product = Product.objects.get(id=item_data['product_id'])
                
                # Check inventory
                if product.track_inventory and product.stock_quantity < item_data['quantity']:
                    return Response(
                        {'error': f'Insufficient stock for {product.name}'}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Create order item
                order_item = OrderItem(
                    product=product,
                    product_name=product.name,
                    product_sku=product.sku,
                    quantity=item_data['quantity'],
                    unit_price=product.price,
                    selected_variant=item_data.get('selected_variant', '')
                )
                order_item.calculate_total()
                order_items.append(order_item)
                subtotal += order_item.total_price
                
                # Update inventory
                if product.track_inventory:
                    product.stock_quantity -= item_data['quantity']
                    product.save()
                    
            except Product.DoesNotExist:
                return Response(
                    {'error': f"Product {item_data['product_id']} not found"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Calculate totals
        tax_amount = subtotal * 0.08  # 8% tax
        shipping_amount = 0 if subtotal > 100 else 10  # Free shipping over $100
        
        # Apply coupon if provided
        discount_amount = 0
        if data.get('coupon_code'):
            try:
                coupon = Coupon.objects.get(code=data['coupon_code'].upper(), is_active=True)
                is_valid, message = coupon.is_valid(request.user, subtotal)
                if is_valid:
                    discount_amount = coupon.calculate_discount(subtotal)
                else:
                    return Response(
                        {'error': message}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except Coupon.DoesNotExist:
                return Response(
                    {'error': 'Invalid coupon code'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        total_amount = subtotal + tax_amount + shipping_amount - discount_amount
        
        # Create shipping address
        shipping_address_data = data['shipping_address']
        shipping_address = Address(**shipping_address_data)
        
        # Create billing address (use shipping if not provided)
        billing_address = None
        if data.get('billing_address'):
            billing_address = Address(**data['billing_address'])
        
        # Create order
        order = Order(
            user=request.user,
            items=order_items,
            subtotal=subtotal,
            tax_amount=tax_amount,
            shipping_amount=shipping_amount,
            discount_amount=discount_amount,
            total_amount=total_amount,
            shipping_address=shipping_address,
            billing_address=billing_address,
            payment_method=data['payment_method'],
            customer_notes=data.get('customer_notes', ''),
            status='pending'
        )
        order.save()
        
        # Create order tracking
        tracking = OrderTracking(order=order)
        tracking.add_tracking_event('pending', request.user, 'Order created')
        
        # Update coupon usage
        if discount_amount > 0:
            coupon.used_count += 1
            coupon.save()
        
        return Response(
            OrderSerializer(order).data, 
            status=status.HTTP_201_CREATED
        )
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_order(request, order_id):
    """Cancel an order"""
    try:
        order = Order.objects.get(id=order_id, user=request.user.id)
        
        if not order.can_be_cancelled():
            return Response(
                {'error': 'Order cannot be cancelled'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Restore inventory
        for item in order.items:
            if item.product.track_inventory:
                item.product.stock_quantity += item.quantity
                item.product.save()
        
        # Update order status
        order.status = 'cancelled'
        order.save()
        
        # Add tracking event
        tracking = OrderTracking.objects.get(order=order)
        tracking.add_tracking_event('cancelled', request.user, 'Order cancelled by customer')
        
        return Response(
            {'message': 'Order cancelled successfully'}, 
            status=status.HTTP_200_OK
        )
        
    except Order.DoesNotExist:
        return Response(
            {'error': 'Order not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def track_order(request, order_id):
    """Track order status"""
    try:
        order = Order.objects.get(id=order_id, user=request.user.id)
        tracking = OrderTracking.objects.get(order=order)
        
        return Response({
            'order_number': order.order_number,
            'status': order.status,
            'tracking_number': order.tracking_number,
            'carrier': order.carrier,
            'estimated_delivery': order.estimated_delivery,
            'tracking_events': [
                {
                    'status': event.status,
                    'changed_at': event.changed_at,
                    'notes': event.notes
                }
                for event in tracking.tracking_events
            ]
        })
        
    except (Order.DoesNotExist, OrderTracking.DoesNotExist):
        return Response(
            {'error': 'Order not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


# Reviews
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def product_reviews(request, product_id):
    """Get reviews for a product"""
    try:
        reviews = Review.objects(
            product=product_id, 
            is_approved=True
        ).order_by('-created_at')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request):
    """Create a product review"""
    try:
        serializer = CreateReviewSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        # Check if user has purchased the product
        has_purchased = False
        order = None
        if data.get('order'):
            try:
                order = Order.objects.get(id=data['order'], user=request.user)
                has_purchased = any(
                    item.product.id == data['product'] 
                    for item in order.items
                )
            except Order.DoesNotExist:
                pass
        
        # Create review
        review = Review(
            product=Product.objects.get(id=data['product']),
            user=request.user,
            order=order,
            rating=data['rating'],
            title=data.get('title', ''),
            content=data['content'],
            is_verified_purchase=has_purchased
        )
        review.save()
        
        # Update product rating (you'd need to implement this)
        # product.update_rating()
        
        return Response(
            ReviewSerializer(review).data, 
            status=status.HTTP_201_CREATED
        )
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Coupons
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_coupon(request):
    """Validate a coupon code"""
    try:
        code = request.data.get('code', '').upper()
        cart_total = request.data.get('cart_total', 0)
        
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
        except Coupon.DoesNotExist:
            return Response(
                {'error': 'Invalid coupon code'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        is_valid, message = coupon.is_valid(request.user, cart_total)
        
        if is_valid:
            discount_amount = coupon.calculate_discount(cart_total)
            return Response({
                'valid': True,
                'coupon': CouponSerializer(coupon).data,
                'discount_amount': discount_amount,
                'message': 'Coupon applied successfully'
            })
        else:
            return Response({
                'valid': False,
                'error': message
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Wishlist
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_wishlist(request):
    """Get user's wishlist"""
    try:
        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user,
            defaults={'items': []}
        )
        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_wishlist(request):
    """Add product to wishlist"""
    try:
        serializer = AddToWishlistSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        product_id = serializer.validated_data['product']
        
        # Check if product exists
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get or create wishlist
        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user,
            defaults={'items': []}
        )
        
        # Add product if not already in wishlist
        if product not in wishlist.items:
            wishlist.items.append(product)
            wishlist.save()
            return Response({'message': 'Added to wishlist'})
        else:
            return Response(
                {'error': 'Product already in wishlist'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_from_wishlist(request, product_id):
    """Remove product from wishlist"""
    try:
        wishlist = Wishlist.objects.get(user=request.user)
        
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        if product in wishlist.items:
            wishlist.items.remove(product)
            wishlist.save()
            return Response({'message': 'Removed from wishlist'})
        else:
            return Response(
                {'error': 'Product not in wishlist'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Wishlist.DoesNotExist:
        return Response(
            {'error': 'Wishlist not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Admin endpoints
@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_orders(request):
    """Get all orders (admin)"""
    try:
        status_filter = request.GET.get('status')
        orders = Order.objects.all()
        
        if status_filter:
            orders = orders.filter(status=status_filter)
        
        orders = orders.order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def admin_update_order_status(request, order_id):
    """Update order status (admin)"""
    try:
        order = Order.objects.get(id=order_id)
        new_status = request.data.get('status')
        notes = request.data.get('notes', '')
        
        if new_status not in dict(Order.ORDER_STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_status = order.status
        order.status = new_status
        order.save()
        
        # Add tracking event
        tracking = OrderTracking.objects.get(order=order)
        tracking.add_tracking_event(new_status, request.user, notes)
        
        return Response({
            'message': f'Order status updated from {old_status} to {new_status}',
            'order': OrderSerializer(order).data
        })
        
    except Order.DoesNotExist:
        return Response(
            {'error': 'Order not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
