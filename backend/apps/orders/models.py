"""
Order models using MongoEngine
"""
from mongoengine import Document, StringField, FloatField, IntField, BooleanField, DateTimeField, ListField, ReferenceField, EmbeddedDocument, EmbeddedDocumentField, EnumField
from django.db import models
from datetime import datetime
import uuid
from apps.products.models import Product


class Address(EmbeddedDocument):
    """Address embedded document"""
    
    ADDRESS_TYPE_CHOICES = (
        ('billing', 'Billing'),
        ('shipping', 'Shipping'),
    )
    
    type = StringField(choices=ADDRESS_TYPE_CHOICES, default='shipping')
    first_name = StringField(required=True, max_length=100)
    last_name = StringField(required=True, max_length=100)
    company = StringField(max_length=100)
    address_line_1 = StringField(required=True, max_length=255)
    address_line_2 = StringField(max_length=255)
    city = StringField(required=True, max_length=100)
    state = StringField(required=True, max_length=100)
    postal_code = StringField(required=True, max_length=20)
    country = StringField(required=True, max_length=100, default='United States')
    phone = StringField(max_length=20)
    email = StringField(max_length=255)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_full_address(self):
        parts = [self.address_line_1]
        if self.address_line_2:
            parts.append(self.address_line_2)
        parts.append(f"{self.city}, {self.state} {self.postal_code}")
        parts.append(self.country)
        return ", ".join(parts)


class OrderItem(EmbeddedDocument):
    """Order item embedded document"""
    
    product = ReferenceField(Product, required=True)
    product_name = StringField(required=True, max_length=255)  # Denormalized
    product_sku = StringField(required=True, max_length=100)   # Denormalized
    quantity = IntField(required=True, min_value=1)
    unit_price = FloatField(required=True, min_value=0)
    total_price = FloatField(required=True, min_value=0)
    selected_variant = StringField()  # Size, color, etc.
    
    def calculate_total(self):
        """Calculate total price for this item"""
        self.total_price = self.unit_price * self.quantity
        return self.total_price


class Order(Document):
    """Order model"""
    
    ORDER_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    )
    
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('partially_refunded', 'Partially Refunded'),
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
        ('cash_on_delivery', 'Cash on Delivery'),
        ('bank_transfer', 'Bank Transfer'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    order_number = StringField(required=True, unique=True, max_length=50)
    user = ReferenceField('authentication.User', required=True)
    
    # Status
    status = StringField(choices=ORDER_STATUS_CHOICES, default='pending')
    payment_status = StringField(choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = StringField(choices=PAYMENT_METHOD_CHOICES, required=True)
    
    # Order details
    items = ListField(EmbeddedDocumentField(OrderItem))
    subtotal = FloatField(required=True, min_value=0)
    tax_amount = FloatField(default=0, min_value=0)
    shipping_amount = FloatField(default=0, min_value=0)
    discount_amount = FloatField(default=0, min_value=0)
    total_amount = FloatField(required=True, min_value=0)
    
    # Addresses
    shipping_address = EmbeddedDocumentField(Address, required=True)
    billing_address = EmbeddedDocumentField(Address)
    
    # Shipping
    shipping_method = StringField(max_length=100)
    tracking_number = StringField(max_length=100)
    carrier = StringField(max_length=100)
    estimated_delivery = DateTimeField()
    shipped_at = DateTimeField()
    delivered_at = DateTimeField()
    
    # Payment
    payment_intent_id = StringField()  # Stripe payment intent ID
    paid_at = DateTimeField()
    
    # Notes
    customer_notes = StringField(max_length=1000)
    admin_notes = StringField(max_length=1000)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    confirmed_at = DateTimeField()
    cancelled_at = DateTimeField()
    
    meta = {
        'collection': 'orders',
        'indexes': [
            'order_number', 'user', 'status', 'payment_status',
            'created_at', 'tracking_number', 'payment_intent_id'
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp and generate order number"""
        self.updated_at = datetime.utcnow()
        
        if not self.order_number:
            # Generate unique order number
            timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
            random_suffix = str(uuid.uuid4())[:8].upper()
            self.order_number = f"BK{timestamp}{random_suffix}"
        
        # Set billing address to shipping if not provided
        if not self.billing_address:
            self.billing_address = self.shipping_address
        
        # Update status timestamps
        if self.status == 'confirmed' and not self.confirmed_at:
            self.confirmed_at = datetime.utcnow()
        elif self.status == 'shipped' and not self.shipped_at:
            self.shipped_at = datetime.utcnow()
        elif self.status == 'delivered' and not self.delivered_at:
            self.delivered_at = datetime.utcnow()
        elif self.status == 'cancelled' and not self.cancelled_at:
            self.cancelled_at = datetime.utcnow()
        
        super().save(*args, **kwargs)
    
    def calculate_totals(self):
        """Calculate order totals"""
        self.subtotal = sum(item.total_price for item in self.items)
        self.total_amount = self.subtotal + self.tax_amount + self.shipping_amount - self.discount_amount
        return self.total_amount
    
    def can_be_cancelled(self):
        """Check if order can be cancelled"""
        return self.status in ['pending', 'confirmed']
    
    def can_be_refunded(self):
        """Check if order can be refunded"""
        return self.status in ['processing', 'shipped', 'delivered'] and self.payment_status == 'paid'
    
    def get_status_display(self):
        """Get human-readable status"""
        return dict(self.ORDER_STATUS_CHOICES).get(self.status, self.status)
    
    def get_payment_status_display(self):
        """Get human-readable payment status"""
        return dict(self.PAYMENT_STATUS_CHOICES).get(self.payment_status, self.payment_status)
    
    def __str__(self):
        return f"Order #{self.order_number}"


class OrderStatusHistory(EmbeddedDocument):
    """Order status change history"""
    
    status = StringField(required=True)
    changed_by = ReferenceField('authentication.User')
    notes = StringField(max_length=500)
    changed_at = DateTimeField(default=datetime.utcnow)


class OrderTracking(Document):
    """Order tracking information"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    order = ReferenceField(Order, required=True, unique=True)
    tracking_events = ListField(EmbeddedDocumentField(OrderStatusHistory))
    
    meta = {
        'collection': 'order_tracking',
        'indexes': ['order']
    }
    
    def add_tracking_event(self, status, changed_by=None, notes=None):
        """Add a new tracking event"""
        event = OrderStatusHistory(
            status=status,
            changed_by=changed_by,
            notes=notes
        )
        self.tracking_events.append(event)
        self.save()


class Review(Document):
    """Product review model"""
    
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]  # 1-5 stars
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    product = ReferenceField(Product, required=True)
    user = ReferenceField('authentication.User', required=True)
    order = ReferenceField(Order)  # Link to order if it's a verified purchase
    rating = IntField(required=True, min=1, max=5)
    title = StringField(max_length=200)
    content = StringField(required=True, max_length=2000)
    
    # Moderation
    is_approved = BooleanField(default=True)
    is_verified_purchase = BooleanField(default=False)
    helpful_count = IntField(default=0)
    
    # Images
    images = ListField(StringField())  # URLs to review images
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'reviews',
        'indexes': [
            'product', 'user', 'rating', 'is_approved',
            'is_verified_purchase', 'created_at'
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        
        # Check if this is a verified purchase
        if self.order and self.order.user == self.user:
            self.is_verified_purchase = True
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Review by {self.user.get_full_name()} for {self.product.name}"


class Coupon(Document):
    """Coupon/Discount model"""
    
    DISCOUNT_TYPE_CHOICES = (
        ('percentage', 'Percentage'),
        ('fixed_amount', 'Fixed Amount'),
        ('free_shipping', 'Free Shipping'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    code = StringField(required=True, unique=True, max_length=50)
    name = StringField(required=True, max_length=100)
    description = StringField(max_length=500)
    
    # Discount details
    discount_type = StringField(choices=DISCOUNT_TYPE_CHOICES, required=True)
    discount_value = FloatField(required=True, min_value=0)  # Percentage or amount
    
    # Usage limits
    usage_limit = IntField()  # Total usage limit
    usage_limit_per_user = IntField(default=1)  # Per user limit
    used_count = IntField(default=0)
    
    # Conditions
    minimum_amount = FloatField(default=0, min_value=0)
    maximum_discount = FloatField()  # Maximum discount for percentage coupons
    applicable_products = ListField(ReferenceField(Product))
    applicable_categories = ListField(ReferenceField('products.Category'))
    
    # Validity
    is_active = BooleanField(default=True)
    starts_at = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField()
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'coupons',
        'indexes': [
            'code', 'is_active', 'starts_at', 'expires_at'
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def is_valid(self, user=None, cart_total=0):
        """Check if coupon is valid"""
        if not self.is_active:
            return False, "Coupon is not active"
        
        if self.starts_at > datetime.utcnow():
            return False, "Coupon is not yet valid"
        
        if self.expires_at and self.expires_at < datetime.utcnow():
            return False, "Coupon has expired"
        
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit reached"
        
        if cart_total < self.minimum_amount:
            return False, f"Minimum order amount of ${self.minimum_amount} required"
        
        return True, "Coupon is valid"
    
    def calculate_discount(self, cart_total, applicable_items_total=0):
        """Calculate discount amount"""
        if self.discount_type == 'percentage':
            discount = cart_total * (self.discount_value / 100)
            if self.maximum_discount:
                discount = min(discount, self.maximum_discount)
            return round(discount, 2)
        elif self.discount_type == 'fixed_amount':
            return min(self.discount_value, cart_total)  # Don't discount more than total
        elif self.discount_type == 'free_shipping':
            return 0  # Handled separately in shipping calculation
        return 0
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Wishlist(Document):
    """User wishlist model"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField('authentication.User', required=True, unique=True)
    items = ListField(ReferenceField(Product))
    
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
    
    def add_item(self, product):
        """Add product to wishlist"""
        if product not in self.items:
            self.items.append(product)
            self.save()
    
    def remove_item(self, product):
        """Remove product from wishlist"""
        if product in self.items:
            self.items.remove(product)
            self.save()
    
    def has_item(self, product):
        """Check if product is in wishlist"""
        return product in self.items
    
    def __str__(self):
        return f"Wishlist for {self.user.get_full_name()}"
