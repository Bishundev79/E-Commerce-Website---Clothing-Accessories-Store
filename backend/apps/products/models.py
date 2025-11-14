"""
Product models using MongoEngine
"""
from mongoengine import Document, StringField, FloatField, IntField, BooleanField, DateTimeField, ListField, ReferenceField, EmbeddedDocument, EmbeddedDocumentField
from datetime import datetime
import uuid


class Category(Document):
    """Product category model"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True, max_length=100, unique=True)
    slug = StringField(required=True, max_length=100, unique=True)
    description = StringField(max_length=500)
    image = StringField()  # URL to category image
    parent_category = ReferenceField('self')  # For subcategories
    is_active = BooleanField(default=True)
    sort_order = IntField(default=0)
    
    # SEO fields
    meta_title = StringField(max_length=60)
    meta_description = StringField(max_length=160)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'categories',
        'indexes': ['slug', 'parent_category', 'is_active', 'sort_order']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Brand(Document):
    """Product brand model"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True, max_length=100, unique=True)
    slug = StringField(required=True, max_length=100, unique=True)
    description = StringField(max_length=500)
    logo = StringField()  # URL to brand logo
    website = StringField()
    is_active = BooleanField(default=True)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'brands',
        'indexes': ['slug', 'is_active']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class ProductImage(EmbeddedDocument):
    """Product image embedded document"""
    
    url = StringField(required=True)
    alt_text = StringField(max_length=255)
    is_primary = BooleanField(default=False)
    sort_order = IntField(default=0)


class ProductVariant(EmbeddedDocument):
    """Product variant embedded document"""
    
    VARIANT_TYPE_CHOICES = (
        ('size', 'Size'),
        ('color', 'Color'),
        ('material', 'Material'),
        ('style', 'Style'),
    )
    
    type = StringField(choices=VARIANT_TYPE_CHOICES, required=True)
    name = StringField(required=True, max_length=50)
    value = StringField(required=True, max_length=100)
    price_adjustment = FloatField(default=0.0)  # Additional price for this variant
    stock_quantity = IntField(default=0)
    sku_suffix = StringField(max_length=20)  # Added to main SKU


class Product(Document):
    """Product model"""
    
    PRODUCT_STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('out_of_stock', 'Out of Stock'),
        ('discontinued', 'Discontinued'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True, max_length=255)
    slug = StringField(required=True, max_length=255, unique=True)
    description = StringField(required=True)
    short_description = StringField(max_length=500)
    
    # Pricing
    price = FloatField(required=True, min_value=0)
    compare_price = FloatField(min_value=0)  # Original price for discounts
    cost_price = FloatField(min_value=0)  # Cost for profit calculations
    
    # Product details
    sku = StringField(required=True, unique=True, max_length=100)
    barcode = StringField(max_length=100)
    weight = FloatField(min_value=0)  # in grams
    dimensions = StringField()  # JSON string for length, width, height
    
    # Inventory
    stock_quantity = IntField(default=0, min_value=0)
    low_stock_threshold = IntField(default=10)
    track_inventory = BooleanField(default=True)
    allow_backorders = BooleanField(default=False)
    
    # Categorization
    category = ReferenceField(Category, required=True)
    brand = ReferenceField(Brand)
    tags = ListField(StringField(max_length=50))
    
    # Product attributes
    is_digital = BooleanField(default=False)
    is_featured = BooleanField(default=False)
    requires_shipping = BooleanField(default=True)
    is_taxable = BooleanField(default=True)
    
    # Status
    status = StringField(choices=PRODUCT_STATUS_CHOICES, default='draft')
    is_active = BooleanField(default=True)
    
    # Media
    images = ListField(EmbeddedDocumentField(ProductImage))
    
    # Variants
    variants = ListField(EmbeddedDocumentField(ProductVariant))
    has_variants = BooleanField(default=False)
    
    # SEO
    meta_title = StringField(max_length=60)
    meta_description = StringField(max_length=160)
    
    # Analytics
    view_count = IntField(default=0)
    purchase_count = IntField(default=0)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    published_at = DateTimeField()
    
    meta = {
        'collection': 'products',
        'indexes': [
            'slug', 'sku', 'category', 'brand', 'status', 'is_active',
            'is_featured', 'price', 'created_at', 'view_count', 'purchase_count'
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp and set published_at"""
        self.updated_at = datetime.utcnow()
        
        if self.status == 'active' and not self.published_at:
            self.published_at = datetime.utcnow()
        
        super().save(*args, **kwargs)
    
    def get_primary_image(self):
        """Get primary product image"""
        for image in self.images:
            if image.is_primary:
                return image
        return self.images[0] if self.images else None
    
    def get_discount_percentage(self):
        """Calculate discount percentage"""
        if self.compare_price and self.compare_price > self.price:
            return round(((self.compare_price - self.price) / self.compare_price) * 100, 2)
        return 0
    
    def is_in_stock(self):
        """Check if product is in stock"""
        if not self.track_inventory:
            return True
        return self.stock_quantity > 0 or self.allow_backorders
    
    def is_low_stock(self):
        """Check if product is low in stock"""
        if not self.track_inventory:
            return False
        return self.stock_quantity <= self.low_stock_threshold
    
    def get_total_stock(self):
        """Get total stock including variants"""
        if self.has_variants and self.variants:
            return sum(variant.stock_quantity for variant in self.variants)
        return self.stock_quantity
    
    def __str__(self):
        return self.name


class ProductAttribute(Document):
    """Product attributes for filtering"""
    
    ATTRIBUTE_TYPE_CHOICES = (
        ('text', 'Text'),
        ('number', 'Number'),
        ('boolean', 'Boolean'),
        ('select', 'Select'),
        ('multiselect', 'Multi Select'),
    )
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True, max_length=100)
    slug = StringField(required=True, max_length=100, unique=True)
    type = StringField(choices=ATTRIBUTE_TYPE_CHOICES, required=True)
    options = ListField(StringField())  # For select/multiselect types
    is_required = BooleanField(default=False)
    is_filterable = BooleanField(default=True)
    sort_order = IntField(default=0)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'product_attributes',
        'indexes': ['slug', 'is_filterable', 'sort_order']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class ProductAttributeValue(Document):
    """Product attribute values"""
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    product = ReferenceField(Product, required=True)
    attribute = ReferenceField(ProductAttribute, required=True)
    value = StringField(required=True)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'product_attribute_values',
        'indexes': ['product', 'attribute']
    }
    
    def save(self, *args, **kwargs):
        """Override save to update timestamp"""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.product.name} - {self.attribute.name}: {self.value}"
