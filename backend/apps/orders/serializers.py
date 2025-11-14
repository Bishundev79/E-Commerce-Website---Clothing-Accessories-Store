"""
Order serializers using Django REST Framework
"""
from rest_framework import serializers
from mongoengine import Document
from .models import Order, OrderItem, Address, Review, Coupon, Wishlist
from apps.products.models import Product
from apps.authentication.models import User


class AddressSerializer(serializers.Serializer):
    """Address serializer"""
    type = serializers.CharField(default='shipping')
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    company = serializers.CharField(max_length=100, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=255)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100, default='United States')
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    email = serializers.EmailField(max_length=255, required=False, allow_blank=True)


class OrderItemSerializer(serializers.Serializer):
    """Order item serializer"""
    product = serializers.CharField()
    product_name = serializers.CharField(max_length=255)
    product_sku = serializers.CharField(max_length=100)
    quantity = serializers.IntegerField(min_value=1)
    unit_price = serializers.FloatField(min_value=0)
    total_price = serializers.FloatField(min_value=0)
    selected_variant = serializers.CharField(required=False, allow_blank=True)


class OrderSerializer(serializers.Serializer):
    """Order serializer"""
    id = serializers.CharField(read_only=True)
    order_number = serializers.CharField(read_only=True)
    user = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    payment_status = serializers.CharField(read_only=True)
    payment_method = serializers.CharField()
    items = OrderItemSerializer(many=True)
    subtotal = serializers.FloatField(min_value=0)
    tax_amount = serializers.FloatField(default=0, min_value=0)
    shipping_amount = serializers.FloatField(default=0, min_value=0)
    discount_amount = serializers.FloatField(default=0, min_value=0)
    total_amount = serializers.FloatField(min_value=0)
    shipping_address = AddressSerializer()
    billing_address = AddressSerializer(required=False)
    shipping_method = serializers.CharField(required=False, allow_blank=True)
    tracking_number = serializers.CharField(read_only=True)
    carrier = serializers.CharField(read_only=True)
    estimated_delivery = serializers.DateTimeField(read_only=True)
    customer_notes = serializers.CharField(required=False, allow_blank=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class CreateOrderSerializer(serializers.Serializer):
    """Create order serializer"""
    payment_method = serializers.ChoiceField(choices=['stripe', 'paypal', 'cash_on_delivery', 'bank_transfer'])
    shipping_address = AddressSerializer()
    billing_address = AddressSerializer(required=False)
    items = serializers.ListField(
        child=serializers.DictField(),
        min_length=1
    )
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    customer_notes = serializers.CharField(required=False, allow_blank=True)


class ReviewSerializer(serializers.Serializer):
    """Review serializer"""
    id = serializers.CharField(read_only=True)
    product = serializers.CharField()
    user = serializers.CharField(read_only=True)
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title = serializers.CharField(max_length=200, required=False, allow_blank=True)
    content = serializers.CharField(max_length=2000)
    is_verified_purchase = serializers.BooleanField(read_only=True)
    helpful_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    
    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value


class CreateReviewSerializer(serializers.Serializer):
    """Create review serializer"""
    product = serializers.CharField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title = serializers.CharField(max_length=200, required=False, allow_blank=True)
    content = serializers.CharField(max_length=2000)
    order = serializers.CharField(required=False, allow_blank=True)


class CouponSerializer(serializers.Serializer):
    """Coupon serializer"""
    id = serializers.CharField(read_only=True)
    code = serializers.CharField()
    name = serializers.CharField()
    description = serializers.CharField(required=False, allow_blank=True)
    discount_type = serializers.CharField(read_only=True)
    discount_value = serializers.FloatField(read_only=True)
    minimum_amount = serializers.FloatField(read_only=True)
    maximum_discount = serializers.FloatField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    starts_at = serializers.DateTimeField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True)
    
    def validate_code(self, value):
        """Validate coupon code"""
        try:
            coupon = Coupon.objects.get(code=value.upper(), is_active=True)
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code")
        
        # Check if coupon is expired
        if coupon.expires_at and coupon.expires_at < datetime.utcnow():
            raise serializers.ValidationError("Coupon has expired")
        
        return value


class WishlistSerializer(serializers.Serializer):
    """Wishlist serializer"""
    id = serializers.CharField(read_only=True)
    user = serializers.CharField(read_only=True)
    items = serializers.ListField(child=serializers.CharField(), read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class AddToWishlistSerializer(serializers.Serializer):
    """Add to wishlist serializer"""
    product = serializers.CharField()
