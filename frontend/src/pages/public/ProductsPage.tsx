import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link, useSearchParams } from 'react-router-dom';
import { 
  HeartIcon,
  ShoppingBagIcon,
  StarIcon,
  EyeIcon
} from '@heroicons/react/24/outline';
import { HeartIcon as HeartIconSolid } from '@heroicons/react/24/solid';
import { Button } from '../../components/ui/button';
import ProductQuickView from '../../components/products/ProductQuickView';
import SearchFilters from '../../components/search/SearchFilters';
import { useCartStore } from '../../store/cartStore';
import { useAuthStore } from '../../store/authStore';
import { toast } from 'react-hot-toast';

const ProductsPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '');
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category') || 'all');
  const [sortBy, setSortBy] = useState('featured');
  const [priceRange, setPriceRange] = useState<[number, number]>([0, 1000]);
  const [quickViewProduct, setQuickViewProduct] = useState<any>(null);
  const [isQuickViewOpen, setIsQuickViewOpen] = useState(false);
  const [isFiltersOpen, setIsFiltersOpen] = useState(false);
  const [wishlistItems, setWishlistItems] = useState<Set<string>>(new Set());
  const { addToCart } = useCartStore();
  const { isAuthenticated } = useAuthStore();

  const openQuickView = (product: any) => {
    setQuickViewProduct(product);
    setIsQuickViewOpen(true);
  };

  const closeQuickView = () => {
    setIsQuickViewOpen(false);
    setQuickViewProduct(null);
  };

  const toggleWishlist = (productId: string, productName: string) => {
    if (!isAuthenticated) {
      toast.error('Please sign in to add items to wishlist');
      return;
    }

    const newWishlist = new Set(wishlistItems);
    if (newWishlist.has(productId)) {
      newWishlist.delete(productId);
      toast.success(`${productName} removed from wishlist`);
    } else {
      newWishlist.add(productId);
      toast.success(`${productName} added to wishlist! ❤️`);
    }
    setWishlistItems(newWishlist);
  };

  // All products with proper category-appropriate images
  const allProducts = [
    // CLOTHING
    {
      id: '1', name: "Men's Premium Shirt", price: 89.99, compare_price: 129.99,
      category: 'clothing', image: 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.8, reviews: 124,
      description: 'Premium cotton shirt with modern fit',
      sizes: ['S', 'M', 'L', 'XL', 'XXL'],
      colors: ['#FFFFFF', '#000000', '#4B5563', '#3B82F6']
    },
    {
      id: '2', name: "Women's Elegant Dress", price: 179.99, compare_price: 229.99,
      category: 'clothing', image: 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.6, reviews: 89,
      description: 'Sophisticated dress for special occasions',
      sizes: ['XS', 'S', 'M', 'L', 'XL'],
      colors: ['#000000', '#DC2626', '#7C3AED', '#DB2777']
    },
    {
      id: '3', name: 'Premium Denim Jeans', price: 119.99, compare_price: 159.99,
      category: 'clothing', image: 'https://images.unsplash.com/photo-1571945153237-4929e783af4a?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.9, reviews: 156,
      description: 'High-quality denim with perfect fit',
      sizes: ['28', '30', '32', '34', '36', '38'],
      colors: ['#1F2937', '#4B5563', '#6B7280', '#9CA3AF']
    },
    {
      id: '4', name: 'Designer T-Shirt', price: 49.99, compare_price: 69.99,
      category: 'clothing', image: 'https://images.unsplash.com/photo-1618354691373-d851c5c3a990?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.7, reviews: 203,
      description: 'Comfortable designer t-shirt',
      sizes: ['S', 'M', 'L', 'XL', 'XXL'],
      colors: ['#FFFFFF', '#000000', '#EF4444', '#3B82F6', '#10B981', '#F59E0B']
    },
    {
      id: '5', name: 'Wool Sweater', price: 159.99, compare_price: 199.99,
      category: 'clothing', image: 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.5, reviews: 167,
      description: 'Warm and stylish wool sweater',
      sizes: ['S', 'M', 'L', 'XL'],
      colors: ['#8B5CF6', '#EC4899', '#F97316', '#059669']
    },
    
    // ACCESSORIES
    {
      id: '6', name: 'Luxury Watch', price: 599.99, compare_price: 799.99,
      category: 'accessories', image: 'https://images.unsplash.com/photo-1524592094714-0f0654e20314?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.9, reviews: 145,
      description: 'Premium timepiece with Swiss movement'
    },
    {
      id: '7', name: 'Designer Handbag', price: 299.99, compare_price: 399.99,
      category: 'accessories', image: 'https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.8, reviews: 112,
      description: 'Elegant leather handbag'
    },
    {
      id: '8', name: 'Premium Sunglasses', price: 199.99, compare_price: 249.99,
      category: 'accessories', image: 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.7, reviews: 98,
      description: 'Stylish sunglasses with UV protection'
    },
    
    // SHOES
    {
      id: '9', name: 'Designer Sneakers', price: 159.99, compare_price: 199.99,
      category: 'shoes', image: 'https://images.unsplash.com/photo-1549298916-b41d501d3772?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.6, reviews: 234,
      description: 'Comfortable designer sneakers'
    },
    {
      id: '10', name: 'High Heels', price: 229.99, compare_price: 289.99,
      category: 'shoes', image: 'https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.4, reviews: 76,
      description: 'Elegant high heels for special occasions'
    },
    {
      id: '11', name: 'Leather Boots', price: 279.99, compare_price: 349.99,
      category: 'shoes', image: 'https://images.unsplash.com/photo-1608256246200-53e635b5b65f?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', rating: 4.8, reviews: 189,
      description: 'Premium leather boots for all seasons'
    }
  ];

  const categories = [
    { id: 'all', name: 'All Products', count: allProducts.length },
    { id: 'clothing', name: 'Clothing', count: allProducts.filter(p => p.category === 'clothing').length },
    { id: 'accessories', name: 'Accessories', count: allProducts.filter(p => p.category === 'accessories').length },
    { id: 'shoes', name: 'Shoes', count: allProducts.filter(p => p.category === 'shoes').length }
  ];

  // Filter products
  const filteredProducts = allProducts.filter(product => {
    const matchesSearch = product.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         product.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || product.category === selectedCategory;
    const matchesPrice = product.price >= priceRange[0] && product.price <= priceRange[1];
    return matchesSearch && matchesCategory && matchesPrice;
  });

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section with Advertisement */}
      <section className="relative h-80 bg-gradient-to-r from-indigo-900 to-purple-900 overflow-hidden">
        <div className="absolute inset-0">
          <img 
            src="/images/products/A.JPG" 
            alt="Products Collection" 
            className="w-full h-full object-cover opacity-40"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-black/70 to-transparent" />
        </div>
        
        <div className="relative z-10 container mx-auto px-4 h-full flex items-center">
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="max-w-2xl text-white"
          >
            <h1 className="text-4xl md:text-5xl font-bold mb-4">
              Discover Our <span className="text-transparent bg-clip-text bg-gradient-to-r from-yellow-400 to-pink-500">Collection</span>
            </h1>
            <p className="text-lg mb-6 text-gray-200">
              Premium quality fashion and accessories for every style and occasion
            </p>
          </motion.div>
        </div>
      </section>

      <div className="container mx-auto px-4 py-8">
        {/* Search and Filters */}
        <SearchFilters
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          priceRange={priceRange}
          onPriceRangeChange={setPriceRange}
          sortBy={sortBy}
          onSortChange={setSortBy}
          categories={categories}
          isOpen={isFiltersOpen}
          onToggle={() => setIsFiltersOpen(!isFiltersOpen)}
        />

        {/* Products Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {filteredProducts.map((product, index) => (
            <motion.div
              key={product.id}
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.6 }}
              className="bg-white rounded-2xl shadow-lg overflow-hidden group hover:shadow-xl transition-shadow duration-300"
              whileHover={{ y: -5 }}
            >
              <div className="relative aspect-square overflow-hidden">
                <img
                  src={product.image}
                  alt={product.name}
                  className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                />
                
                {/* Quick Actions */}
                <div className="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button 
                    onClick={() => toggleWishlist(product.id, product.name)}
                    className={`p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white transition-colors ${
                      wishlistItems.has(product.id) ? 'text-red-500' : 'text-gray-700'
                    }`}
                  >
                    {wishlistItems.has(product.id) ? (
                      <HeartIconSolid className="h-5 w-5" />
                    ) : (
                      <HeartIcon className="h-5 w-5" />
                    )}
                  </button>
                  <button 
                    onClick={() => openQuickView(product)}
                    className="p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white"
                  >
                    <EyeIcon className="h-5 w-5 text-gray-700" />
                  </button>
                </div>

                {/* Add to Cart Button */}
                <div className="absolute bottom-4 left-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                  <Button className="w-full bg-black/80 backdrop-blur-sm text-white hover:bg-black">
                    <ShoppingBagIcon className="h-4 w-4 mr-2" />
                    Add to Cart
                  </Button>
                </div>
              </div>

              <div className="p-4">
                <h3 className="font-bold text-lg mb-2 line-clamp-2">{product.name}</h3>
                <p className="text-sm text-gray-600 mb-3 line-clamp-2">{product.description}</p>
                
                {/* Rating */}
                <div className="flex items-center mb-3">
                  <div className="flex items-center">
                    {[...Array(5)].map((_, i) => (
                      <StarIcon
                        key={i}
                        className={`h-4 w-4 ${
                          i < Math.floor(product.rating) ? 'text-yellow-400 fill-current' : 'text-gray-300'
                        }`}
                      />
                    ))}
                  </div>
                  <span className="text-sm text-gray-600 ml-2">
                    {product.rating} ({product.reviews})
                  </span>
                </div>

                {/* Price */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-xl font-bold text-gray-900">${product.price}</span>
                    {product.compare_price && (
                      <span className="text-sm text-gray-500 line-through">${product.compare_price}</span>
                    )}
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* No Results */}
        {filteredProducts.length === 0 && (
          <div className="text-center py-12">
            <h3 className="text-xl font-semibold text-gray-900 mb-2">No products found</h3>
            <p className="text-gray-600">Try adjusting your search or filter criteria</p>
          </div>
        )}
      </div>

      {/* Product Quick View Modal */}
      <ProductQuickView
        product={quickViewProduct}
        isOpen={isQuickViewOpen}
        onClose={closeQuickView}
      />
    </div>
  );
};

export default ProductsPage;
