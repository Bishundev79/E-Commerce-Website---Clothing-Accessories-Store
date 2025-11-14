"""
Product views
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Category, Brand, Product, ProductAttribute, ProductAttributeValue
from .serializers import (
    CategorySerializer,
    BrandSerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductAttributeSerializer,
    ProductAttributeValueSerializer
)


@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def categories(request):
    """Categories endpoint"""
    if request.method == 'GET':
        # Get all active categories
        categories_list = Category.objects(is_active=True).order_by('sort_order', 'name')
        
        # Filter by parent category if specified
        parent_id = request.GET.get('parent')
        if parent_id:
            if parent_id == 'null':
                categories_list = categories_list.filter(parent_category=None)
            else:
                parent = Category.objects(id=parent_id).first()
                if parent:
                    categories_list = categories_list.filter(parent_category=parent)
        
        serializer = CategorySerializer(categories_list, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only admin can create categories
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([permissions.AllowAny])
def category_detail(request, category_id):
    """Individual category endpoint"""
    category = Category.objects(id=category_id).first()
    
    if not category:
        return Response(
            {'error': 'Category not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        serializer = CategorySerializer(category)
        return Response(serializer.data)
    
    elif request.method in ['PUT', 'DELETE']:
        # Only admin can modify categories
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.method == 'PUT':
            serializer = CategorySerializer(category, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        elif request.method == 'DELETE':
            category.is_active = False
            category.save()
            return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def brands(request):
    """Brands endpoint"""
    if request.method == 'GET':
        brands_list = Brand.objects(is_active=True).order_by('name')
        serializer = BrandSerializer(brands_list, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only admin can create brands
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = BrandSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([permissions.AllowAny])
def brand_detail(request, brand_id):
    """Individual brand endpoint"""
    brand = Brand.objects(id=brand_id).first()
    
    if not brand:
        return Response(
            {'error': 'Brand not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        serializer = BrandSerializer(brand)
        return Response(serializer.data)
    
    elif request.method in ['PUT', 'DELETE']:
        # Only admin can modify brands
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.method == 'PUT':
            serializer = BrandSerializer(brand, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        elif request.method == 'DELETE':
            brand.is_active = False
            brand.save()
            return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def products(request):
    """Products endpoint with filtering and pagination"""
    if request.method == 'GET':
        # Start with active products
        products_query = Product.objects(is_active=True, status='active')
        
        # Apply filters
        category_id = request.GET.get('category')
        if category_id:
            category = Category.objects(id=category_id).first()
            if category:
                products_query = products_query.filter(category=category)
        
        brand_id = request.GET.get('brand')
        if brand_id:
            brand = Brand.objects(id=brand_id).first()
            if brand:
                products_query = products_query.filter(brand=brand)
        
        # Price range filter
        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')
        if min_price:
            try:
                products_query = products_query.filter(price__gte=float(min_price))
            except ValueError:
                pass
        if max_price:
            try:
                products_query = products_query.filter(price__lte=float(max_price))
            except ValueError:
                pass
        
        # Search query
        search = request.GET.get('search')
        if search:
            products_query = products_query.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search) |
                Q(tags__icontains=search)
            )
        
        # Featured products filter
        featured = request.GET.get('featured')
        if featured and featured.lower() == 'true':
            products_query = products_query.filter(is_featured=True)
        
        # Sorting
        sort_by = request.GET.get('sort', 'created_at')
        sort_order = request.GET.get('order', 'desc')
        
        if sort_order == 'desc':
            sort_by = f'-{sort_by}'
        
        products_query = products_query.order_by(sort_by)
        
        # Pagination
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        
        # Convert to list for pagination
        products_list = list(products_query)
        paginator = Paginator(products_list, page_size)
        
        try:
            products_page = paginator.page(page)
        except:
            products_page = paginator.page(1)
        
        serializer = ProductListSerializer(products_page.object_list, many=True)
        
        return Response({
            'results': serializer.data,
            'count': paginator.count,
            'num_pages': paginator.num_pages,
            'current_page': products_page.number,
            'has_next': products_page.has_next(),
            'has_previous': products_page.has_previous(),
        })
    
    elif request.method == 'POST':
        # Only admin can create products
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductDetailSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([permissions.AllowAny])
def product_detail(request, product_id):
    """Individual product endpoint"""
    product = Product.objects(id=product_id, is_active=True).first()
    
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if request.method == 'GET':
        # Increment view count
        product.view_count += 1
        product.save()
        
        serializer = ProductDetailSerializer(product)
        return Response(serializer.data)
    
    elif request.method in ['PUT', 'DELETE']:
        # Only admin can modify products
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.method == 'PUT':
            serializer = ProductDetailSerializer(product, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        elif request.method == 'DELETE':
            product.is_active = False
            product.save()
            return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_by_slug(request, slug):
    """Get product by slug"""
    product = Product.objects(slug=slug, is_active=True, status='active').first()
    
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Increment view count
    product.view_count += 1
    product.save()
    
    serializer = ProductDetailSerializer(product)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def featured_products(request):
    """Get featured products"""
    products_query = Product.objects(
        is_active=True,
        status='active',
        is_featured=True
    ).order_by('-created_at')
    
    limit = int(request.GET.get('limit', 10))
    products_list = list(products_query[:limit])
    
    serializer = ProductListSerializer(products_list, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def related_products(request, product_id):
    """Get related products based on category and tags"""
    product = Product.objects(id=product_id, is_active=True).first()
    
    if not product:
        return Response(
            {'error': 'Product not found.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Find products in same category or with similar tags
    related_query = Product.objects(
        is_active=True,
        status='active'
    ).filter(
        Q(category=product.category) |
        Q(tags__in=product.tags)
    ).exclude(id=product_id)
    
    limit = int(request.GET.get('limit', 8))
    related_list = list(related_query[:limit])
    
    serializer = ProductListSerializer(related_list, many=True)
    return Response(serializer.data)


@api_view(['GET', 'POST'])
@permission_classes([permissions.AllowAny])
def product_attributes(request):
    """Product attributes endpoint"""
    if request.method == 'GET':
        attributes_list = ProductAttribute.objects().order_by('sort_order', 'name')
        serializer = ProductAttributeSerializer(attributes_list, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only admin can create attributes
        if not request.user.is_authenticated or not hasattr(request.user, 'is_admin') or not request.user.is_admin():
            return Response(
                {'error': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductAttributeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def search_products(request):
    """Advanced product search"""
    query = request.GET.get('q', '')
    
    if not query:
        return Response({'results': [], 'count': 0})
    
    # Search in multiple fields
    products_query = Product.objects(
        is_active=True,
        status='active'
    ).filter(
        Q(name__icontains=query) |
        Q(description__icontains=query) |
        Q(short_description__icontains=query) |
        Q(tags__icontains=query) |
        Q(sku__icontains=query)
    )
    
    # Pagination
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 20))
    
    products_list = list(products_query)
    paginator = Paginator(products_list, page_size)
    
    try:
        products_page = paginator.page(page)
    except:
        products_page = paginator.page(1)
    
    serializer = ProductListSerializer(products_page.object_list, many=True)
    
    return Response({
        'results': serializer.data,
        'count': paginator.count,
        'num_pages': paginator.num_pages,
        'current_page': products_page.number,
        'has_next': products_page.has_next(),
        'has_previous': products_page.has_previous(),
        'query': query,
    })
