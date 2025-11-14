"""
Cart models using MongoEngine
"""
from mongoengine import Document, StringField, IntField, FloatField, BooleanField, DateTimeField, ReferenceField, EmbeddedDocument, EmbeddedDocumentField, ListField
from datetime import datetime
import uuid
from apps.authentication.models import User
from apps.products.models import Product


class CartItem(EmbeddedDocument):
    """Cart item embedded document"""
    
    product = ReferenceField(Product, required=True)
    quantity = IntField(required=True, min_value=1)
    selected_variant = StringField()  # JSON string for selected variants
    unit_price = FloatField(required=True, min_value=0)
    total_price = FloatField(required=True, min_value=0)
    added_at = DateTimeField(default=datetime.utcnow)
    
    def calculate_total(self):
        """Calculate total price for this item"""
        self.total_price = self.unit_price * self.quantity
        return self.total_price


class Cart(Document):
    """Shopping cart model"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User)  # Optional for guest carts
    session_id = StringField()  # For guest users
    items = ListField(EmbeddedDocumentField(CartItem))
    
    # Totals
    subtotal = FloatField(default=0.0)
    tax_amount = FloatField(default=0.0)
    shipping_amount = FloatField(default=0.0)
    discount_amount = FloatField(default=0.0)
    total_amount = FloatField(default=0.0)
    
    # Applied discounts/coupons
    applied_coupon = StringField()
    
    # Status
    is_active = BooleanField(default=True)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'carts',
        'indexes': ['user', 'session_id', 'is_active', 'updated_at']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp and calculate totals"""
        self.updated_at = datetime.utcnow()
        self.calculate_totals()
        super().save(*args, **kwargs)
    
    def calculate_totals(self):
        """Calculate cart totals"""
        self.subtotal = sum(item.total_price for item in self.items)
        
        # Calculate tax (assuming 10% tax rate)
        tax_rate = 0.10
        self.tax_amount = self.subtotal * tax_rate
        
        # Calculate shipping (free shipping over $100)
        if self.subtotal >= 100:
            self.shipping_amount = 0.0
        else:
            self.shipping_amount = 10.0
        
        # Apply discount
        # This would be more complex in real implementation
        if self.applied_coupon:
            self.discount_amount = self.subtotal * 0.1  # 10% discount
        else:
            self.discount_amount = 0.0
        
        # Calculate total
        self.total_amount = (
            self.subtotal + 
            self.tax_amount + 
            self.shipping_amount - 
            self.discount_amount
        )
    
    def add_item(self, product, quantity, selected_variant=None):
        """Add item to cart"""
        # Check if item already exists
        for item in self.items:
            if (item.product.id == product.id and 
                item.selected_variant == selected_variant):
                item.quantity += quantity
                item.calculate_total()
                self.save()
                return item
        
        # Create new item
        new_item = CartItem(
            product=product,
            quantity=quantity,
            selected_variant=selected_variant or '',
            unit_price=product.price
        )
        new_item.calculate_total()
        self.items.append(new_item)
        self.save()
        return new_item
    
    def update_item_quantity(self, product_id, quantity, selected_variant=None):
        """Update item quantity"""
        for item in self.items:
            if (item.product.id == product_id and 
                item.selected_variant == (selected_variant or '')):
                if quantity <= 0:
                    self.items.remove(item)
                else:
                    item.quantity = quantity
                    item.calculate_total()
                self.save()
                return True
        return False
    
    def remove_item(self, product_id, selected_variant=None):
        """Remove item from cart"""
        for item in self.items:
            if (item.product.id == product_id and 
                item.selected_variant == (selected_variant or '')):
                self.items.remove(item)
                self.save()
                return True
        return False
    
    def clear_cart(self):
        """Clear all items from cart"""
        self.items = []
        self.applied_coupon = None
        self.save()
    
    def get_item_count(self):
        """Get total number of items in cart"""
        return sum(item.quantity for item in self.items)
    
    def is_empty(self):
        """Check if cart is empty"""
        return len(self.items) == 0
    
    def __str__(self):
        user_info = self.user.email if self.user else f"Guest ({self.session_id})"
        return f"Cart for {user_info} - {self.get_item_count()} items"


class Wishlist(Document):
    """User wishlist model"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User, required=True)
    products = ListField(ReferenceField(Product))
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'wishlists',
        'indexes': ['user']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def add_product(self, product):
        """Add product to wishlist"""
        if product not in self.products:
            self.products.append(product)
            self.save()
            return True
        return False
    
    def remove_product(self, product):
        """Remove product from wishlist"""
        if product in self.products:
            self.products.remove(product)
            self.save()
            return True
        return False
    
    def is_product_in_wishlist(self, product):
        """Check if product is in wishlist"""
        return product in self.products
    
    def get_product_count(self):
        """Get number of products in wishlist"""
        return len(self.products)
    
    def __str__(self):
        return f"Wishlist for {self.user.email} - {self.get_product_count()} items"
