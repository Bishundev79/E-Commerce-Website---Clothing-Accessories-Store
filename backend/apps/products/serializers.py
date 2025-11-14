"""
Product serializers
"""
from rest_framework import serializers
from .models import Category, Brand, Product, ProductImage, ProductVariant, ProductAttribute, ProductAttributeValue


class CategorySerializer(serializers.Serializer):
    """Category serializer"""
    
    id = serializers.CharField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(max_length=100)
    description = serializers.CharField(max_length=500, required=False)
    image = serializers.URLField(required=False)
    parent_category = serializers.CharField(required=False)
    is_active = serializers.BooleanField(default=True)
    sort_order = serializers.IntegerField(default=0)
    meta_title = serializers.CharField(max_length=60, required=False)
    meta_description = serializers.CharField(max_length=160, required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        """Create new category"""
        parent_id = validated_data.pop('parent_category', None)
        category = Category(**validated_data)
        
        if parent_id:
            parent = Category.objects(id=parent_id).first()
            if parent:
                category.parent_category = parent
        
        category.save()
        return category
    
    def update(self, instance, validated_data):
        """Update category instance"""
        parent_id = validated_data.pop('parent_category', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if parent_id:
            parent = Category.objects(id=parent_id).first()
            if parent:
                instance.parent_category = parent
        
        instance.save()
        return instance


class BrandSerializer(serializers.Serializer):
    """Brand serializer"""
    
    id = serializers.CharField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(max_length=100)
    description = serializers.CharField(max_length=500, required=False)
    logo = serializers.URLField(required=False)
    website = serializers.URLField(required=False)
    is_active = serializers.BooleanField(default=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        """Create new brand"""
        brand = Brand(**validated_data)
        brand.save()
        return brand
    
    def update(self, instance, validated_data):
        """Update brand instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ProductImageSerializer(serializers.Serializer):
    """Product image serializer"""
    
    url = serializers.URLField()
    alt_text = serializers.CharField(max_length=255, required=False)
    is_primary = serializers.BooleanField(default=False)
    sort_order = serializers.IntegerField(default=0)


class ProductVariantSerializer(serializers.Serializer):
    """Product variant serializer"""
    
    type = serializers.ChoiceField(choices=ProductVariant.VARIANT_TYPE_CHOICES)
    name = serializers.CharField(max_length=50)
    value = serializers.CharField(max_length=100)
    price_adjustment = serializers.FloatField(default=0.0)
    stock_quantity = serializers.IntegerField(default=0)
    sku_suffix = serializers.CharField(max_length=20, required=False)


class ProductListSerializer(serializers.Serializer):
    """Product list serializer (minimal data)"""
    
    id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    slug = serializers.CharField()
    short_description = serializers.CharField()
    price = serializers.FloatField()
    compare_price = serializers.FloatField(required=False)
    is_featured = serializers.BooleanField()
    status = serializers.CharField()
    primary_image = serializers.SerializerMethodField()
    discount_percentage = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    brand_name = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(read_only=True)
    
    def get_primary_image(self, obj):
        """Get primary image URL"""
        primary_image = obj.get_primary_image()
        return primary_image.url if primary_image else None
    
    def get_discount_percentage(self, obj):
        """Get discount percentage"""
        return obj.get_discount_percentage()
    
    def get_is_in_stock(self, obj):
        """Check if product is in stock"""
        return obj.is_in_stock()
    
    def get_category_name(self, obj):
        """Get category name"""
        return obj.category.name if obj.category else None
    
    def get_brand_name(self, obj):
        """Get brand name"""
        return obj.brand.name if obj.brand else None


class ProductDetailSerializer(serializers.Serializer):
    """Product detail serializer (full data)"""
    
    id = serializers.CharField(read_only=True)
    name = serializers.CharField(max_length=255)
    slug = serializers.CharField(max_length=255)
    description = serializers.CharField()
    short_description = serializers.CharField(max_length=500, required=False)
    price = serializers.FloatField(min_value=0)
    compare_price = serializers.FloatField(min_value=0, required=False)
    cost_price = serializers.FloatField(min_value=0, required=False)
    sku = serializers.CharField(max_length=100)
    barcode = serializers.CharField(max_length=100, required=False)
    weight = serializers.FloatField(min_value=0, required=False)
    dimensions = serializers.CharField(required=False)
    stock_quantity = serializers.IntegerField(min_value=0, default=0)
    low_stock_threshold = serializers.IntegerField(default=10)
    track_inventory = serializers.BooleanField(default=True)
    allow_backorders = serializers.BooleanField(default=False)
    category = serializers.CharField()  # Category ID
    brand = serializers.CharField(required=False)  # Brand ID
    tags = serializers.ListField(child=serializers.CharField(max_length=50), required=False)
    is_digital = serializers.BooleanField(default=False)
    is_featured = serializers.BooleanField(default=False)
    requires_shipping = serializers.BooleanField(default=True)
    is_taxable = serializers.BooleanField(default=True)
    status = serializers.ChoiceField(choices=Product.PRODUCT_STATUS_CHOICES, default='draft')
    is_active = serializers.BooleanField(default=True)
    images = ProductImageSerializer(many=True, required=False)
    variants = ProductVariantSerializer(many=True, required=False)
    has_variants = serializers.BooleanField(default=False)
    meta_title = serializers.CharField(max_length=60, required=False)
    meta_description = serializers.CharField(max_length=160, required=False)
    view_count = serializers.IntegerField(read_only=True)
    purchase_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    published_at = serializers.DateTimeField(read_only=True)
    
    # Additional computed fields
    category_details = serializers.SerializerMethodField()
    brand_details = serializers.SerializerMethodField()
    discount_percentage = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    is_low_stock = serializers.SerializerMethodField()
    total_stock = serializers.SerializerMethodField()
    
    def get_category_details(self, obj):
        """Get category details"""
        if obj.category:
            return CategorySerializer(obj.category).data
        return None
    
    def get_brand_details(self, obj):
        """Get brand details"""
        if obj.brand:
            return BrandSerializer(obj.brand).data
        return None
    
    def get_discount_percentage(self, obj):
        """Get discount percentage"""
        return obj.get_discount_percentage()
    
    def get_is_in_stock(self, obj):
        """Check if product is in stock"""
        return obj.is_in_stock()
    
    def get_is_low_stock(self, obj):
        """Check if product is low in stock"""
        return obj.is_low_stock()
    
    def get_total_stock(self, obj):
        """Get total stock including variants"""
        return obj.get_total_stock()
    
    def validate_sku(self, value):
        """Validate SKU uniqueness"""
        instance = getattr(self, 'instance', None)
        if Product.objects(sku=value).exclude(id=instance.id if instance else None).first():
            raise serializers.ValidationError("Product with this SKU already exists.")
        return value
    
    def validate_slug(self, value):
        """Validate slug uniqueness"""
        instance = getattr(self, 'instance', None)
        if Product.objects(slug=value).exclude(id=instance.id if instance else None).first():
            raise serializers.ValidationError("Product with this slug already exists.")
        return value
    
    def create(self, validated_data):
        """Create new product"""
        # Extract related data
        category_id = validated_data.pop('category')
        brand_id = validated_data.pop('brand', None)
        images_data = validated_data.pop('images', [])
        variants_data = validated_data.pop('variants', [])
        
        # Create product
        product = Product(**validated_data)
        
        # Set category
        category = Category.objects(id=category_id).first()
        if not category:
            raise serializers.ValidationError("Category not found.")
        product.category = category
        
        # Set brand
        if brand_id:
            brand = Brand.objects(id=brand_id).first()
            if brand:
                product.brand = brand
        
        # Add images
        if images_data:
            product.images = [ProductImage(**img_data) for img_data in images_data]
        
        # Add variants
        if variants_data:
            product.variants = [ProductVariant(**var_data) for var_data in variants_data]
            product.has_variants = True
        
        product.save()
        return product
    
    def update(self, instance, validated_data):
        """Update product instance"""
        # Extract related data
        category_id = validated_data.pop('category', None)
        brand_id = validated_data.pop('brand', None)
        images_data = validated_data.pop('images', None)
        variants_data = validated_data.pop('variants', None)
        
        # Update basic fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        # Update category
        if category_id:
            category = Category.objects(id=category_id).first()
            if category:
                instance.category = category
        
        # Update brand
        if brand_id:
            brand = Brand.objects(id=brand_id).first()
            if brand:
                instance.brand = brand
        
        # Update images
        if images_data is not None:
            instance.images = [ProductImage(**img_data) for img_data in images_data]
        
        # Update variants
        if variants_data is not None:
            instance.variants = [ProductVariant(**var_data) for var_data in variants_data]
            instance.has_variants = len(variants_data) > 0
        
        instance.save()
        return instance


class ProductAttributeSerializer(serializers.Serializer):
    """Product attribute serializer"""
    
    id = serializers.CharField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(max_length=100)
    type = serializers.ChoiceField(choices=ProductAttribute.ATTRIBUTE_TYPE_CHOICES)
    options = serializers.ListField(child=serializers.CharField(), required=False)
    is_required = serializers.BooleanField(default=False)
    is_filterable = serializers.BooleanField(default=True)
    sort_order = serializers.IntegerField(default=0)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        """Create new product attribute"""
        attribute = ProductAttribute(**validated_data)
        attribute.save()
        return attribute
    
    def update(self, instance, validated_data):
        """Update product attribute instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ProductAttributeValueSerializer(serializers.Serializer):
    """Product attribute value serializer"""
    
    id = serializers.CharField(read_only=True)
    product = serializers.CharField()  # Product ID
    attribute = serializers.CharField()  # Attribute ID
    value = serializers.CharField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        """Create new product attribute value"""
        product_id = validated_data.pop('product')
        attribute_id = validated_data.pop('attribute')
        
        product = Product.objects(id=product_id).first()
        attribute = ProductAttribute.objects(id=attribute_id).first()
        
        if not product or not attribute:
            raise serializers.ValidationError("Product or attribute not found.")
        
        attr_value = ProductAttributeValue(
            product=product,
            attribute=attribute,
            **validated_data
        )
        attr_value.save()
        return attr_value
    
    def update(self, instance, validated_data):
        """Update product attribute value instance"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
