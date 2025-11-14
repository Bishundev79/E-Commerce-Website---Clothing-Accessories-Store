"""
Cart views
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Cart, Wishlist
from .serializers import (
    CartSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer,
    WishlistSerializer,
    WishlistItemSerializer
)
from apps.products.models import Product
from apps.authentication.models import User


def get_or_create_cart(user=None, session_id=None):
    """Get or create cart for user or session"""
    if user:
        cart = Cart.objects(user=user, is_active=True).first()
        if not cart:
            cart = Cart(user=user)
            cart.save()
    else:
        cart = Cart.objects(session_id=session_id, is_active=True).first()
        if not cart:
            cart = Cart(session_id=session_id)
            cart.save()
    
    return cart


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def cart_detail(request):
    """Get cart details"""
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            request.session.create()
            session_id = request.session.session_key
        cart = get_or_create_cart(session_id=session_id)
    
    serializer = CartSerializer(cart)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def add_to_cart(request):
    """Add item to cart"""
    serializer = AddToCartSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    product_id = serializer.validated_data['product_id']
    quantity = serializer.validated_data['quantity']
    selected_variant = serializer.validated_data.get('selected_variant', '')
    
    # Get product
    product = Product.objects(id=product_id).first()
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get or create cart
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            request.session.create()
            session_id = request.session.session_key
        cart = get_or_create_cart(session_id=session_id)
    
    # Add item to cart
    cart.add_item(product, quantity, selected_variant)
    
    # Return updated cart
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PUT'])
@permission_classes([permissions.AllowAny])
def update_cart_item(request, product_id):
    """Update cart item quantity"""
    serializer = UpdateCartItemSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    quantity = serializer.validated_data['quantity']
    selected_variant = request.data.get('selected_variant', '')
    
    # Get cart
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            return Response(
                {'error': 'No cart found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        cart = get_or_create_cart(session_id=session_id)
    
    # Update item quantity
    success = cart.update_item_quantity(product_id, quantity, selected_variant)
    
    if not success:
        return Response(
            {'error': 'Item not found in cart.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Return updated cart
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data)


@api_view(['DELETE'])
@permission_classes([permissions.AllowAny])
def remove_from_cart(request, product_id):
    """Remove item from cart"""
    selected_variant = request.query_params.get('selected_variant', '')
    
    # Get cart
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            return Response(
                {'error': 'No cart found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        cart = get_or_create_cart(session_id=session_id)
    
    # Remove item from cart
    success = cart.remove_item(product_id, selected_variant)
    
    if not success:
        return Response(
            {'error': 'Item not found in cart.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Return updated cart
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data)


@api_view(['DELETE'])
@permission_classes([permissions.AllowAny])
def clear_cart(request):
    """Clear all items from cart"""
    # Get cart
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            return Response(
                {'error': 'No cart found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        cart = get_or_create_cart(session_id=session_id)
    
    # Clear cart
    cart.clear_cart()
    
    # Return empty cart
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def apply_coupon(request):
    """Apply coupon to cart"""
    coupon_code = request.data.get('coupon_code')
    
    if not coupon_code:
        return Response(
            {'error': 'Coupon code is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get cart
    if request.user.is_authenticated:
        user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
        user = User.objects(email=user_email).first()
        cart = get_or_create_cart(user=user)
    else:
        session_id = request.session.session_key
        if not session_id:
            return Response(
                {'error': 'No cart found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        cart = get_or_create_cart(session_id=session_id)
    
    # Simple coupon validation (in real app, you'd have a Coupon model)
    valid_coupons = ['SAVE10', 'WELCOME20', 'FIRST15']
    
    if coupon_code not in valid_coupons:
        return Response(
            {'error': 'Invalid coupon code.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Apply coupon
    cart.applied_coupon = coupon_code
    cart.save()
    
    # Return updated cart
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data)


# Wishlist views
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_detail(request):
    """Get user's wishlist"""
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    if not user:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    wishlist = Wishlist.objects(user=user).first()
    if not wishlist:
        wishlist = Wishlist(user=user)
        wishlist.save()
    
    serializer = WishlistSerializer(wishlist)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_to_wishlist(request):
    """Add product to wishlist"""
    serializer = WishlistItemSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    product_id = serializer.validated_data['product_id']
    
    # Get product
    product = Product.objects(id=product_id).first()
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get user
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    # Get or create wishlist
    wishlist = Wishlist.objects(user=user).first()
    if not wishlist:
        wishlist = Wishlist(user=user)
        wishlist.save()
    
    # Add product to wishlist
    success = wishlist.add_product(product)
    
    if not success:
        return Response(
            {'message': 'Product is already in wishlist.'},
            status=status.HTTP_200_OK
        )
    
    # Return updated wishlist
    wishlist_serializer = WishlistSerializer(wishlist)
    return Response(wishlist_serializer.data, status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_from_wishlist(request, product_id):
    """Remove product from wishlist"""
    # Get product
    product = Product.objects(id=product_id).first()
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get user
    user_email = request.user.get('email') if hasattr(request.user, 'get') else request.user
    user = User.objects(email=user_email).first()
    
    # Get wishlist
    wishlist = Wishlist.objects(user=user).first()
    if not wishlist:
        return Response(
            {'error': 'Wishlist not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Remove product from wishlist
    success = wishlist.remove_product(product)
    
    if not success:
        return Response(
            {'error': 'Product not found in wishlist.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Return updated wishlist
    wishlist_serializer = WishlistSerializer(wishlist)
    return Response(wishlist_serializer.data)
