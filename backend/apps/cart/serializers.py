"""
Cart serializers
"""
from rest_framework import serializers
from .models import Cart, CartItem, Wishlist
from apps.products.models import Product
from apps.products.serializers import ProductListSerializer


class CartItemSerializer(serializers.Serializer):
    """Cart item serializer"""
    
    product_id = serializers.CharField(write_only=True)
    product = ProductListSerializer(read_only=True)
    quantity = serializers.IntegerField(min_value=1)
    selected_variant = serializers.CharField(required=False, allow_blank=True)
    unit_price = serializers.FloatField(read_only=True)
    total_price = serializers.FloatField(read_only=True)
    added_at = serializers.DateTimeField(read_only=True)
    
    def validate_product_id(self, value):
        """Validate product exists and is available"""
        product = Product.objects(id=value, is_active=True, status='active').first()
        if not product:
            raise serializers.ValidationError("Product not found or not available.")
        return value


class CartSerializer(serializers.Serializer):
    """Cart serializer"""
    
    id = serializers.CharField(read_only=True)
    items = CartItemSerializer(many=True, read_only=True)
    subtotal = serializers.FloatField(read_only=True)
    tax_amount = serializers.FloatField(read_only=True)
    shipping_amount = serializers.FloatField(read_only=True)
    discount_amount = serializers.FloatField(read_only=True)
    total_amount = serializers.FloatField(read_only=True)
    applied_coupon = serializers.CharField(read_only=True)
    item_count = serializers.SerializerMethodField()
    is_empty = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def get_item_count(self, obj):
        """Get total item count"""
        return obj.get_item_count()
    
    def get_is_empty(self, obj):
        """Check if cart is empty"""
        return obj.is_empty()


class AddToCartSerializer(serializers.Serializer):
    """Add to cart serializer"""
    
    product_id = serializers.CharField()
    quantity = serializers.IntegerField(min_value=1, default=1)
    selected_variant = serializers.CharField(required=False, allow_blank=True)
    
    def validate_product_id(self, value):
        """Validate product exists and is available"""
        product = Product.objects(id=value, is_active=True, status='active').first()
        if not product:
            raise serializers.ValidationError("Product not found or not available.")
        
        # Check stock availability
        if product.track_inventory and not product.allow_backorders:
            if product.stock_quantity <= 0:
                raise serializers.ValidationError("Product is out of stock.")
        
        return value
    
    def validate(self, attrs):
        """Validate quantity against stock"""
        product_id = attrs.get('product_id')
        quantity = attrs.get('quantity')
        
        if product_id and quantity:
            product = Product.objects(id=product_id).first()
            if product and product.track_inventory and not product.allow_backorders:
                if quantity > product.stock_quantity:
                    raise serializers.ValidationError(
                        f"Only {product.stock_quantity} items available in stock."
                    )
        
        return attrs


class UpdateCartItemSerializer(serializers.Serializer):
    """Update cart item serializer"""
    
    quantity = serializers.IntegerField(min_value=0)
    
    def validate_quantity(self, value):
        """Validate quantity"""
        if value < 0:
            raise serializers.ValidationError("Quantity cannot be negative.")
        return value


class WishlistSerializer(serializers.Serializer):
    """Wishlist serializer"""
    
    id = serializers.CharField(read_only=True)
    products = ProductListSerializer(many=True, read_only=True)
    product_count = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def get_product_count(self, obj):
        """Get product count"""
        return obj.get_product_count()


class WishlistItemSerializer(serializers.Serializer):
    """Wishlist item serializer"""
    
    product_id = serializers.CharField()
    
    def validate_product_id(self, value):
        """Validate product exists"""
        product = Product.objects(id=value, is_active=True).first()
        if not product:
            raise serializers.ValidationError("Product not found.")
        return value
