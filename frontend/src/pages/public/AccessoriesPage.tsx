import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import { 
  FunnelIcon, 
  Squares2X2Icon, 
  ListBulletIcon,
  HeartIcon,
  ShoppingBagIcon,
  StarIcon,
  EyeIcon,
  AdjustmentsHorizontalIcon
} from '@heroicons/react/24/outline';
import { HeartIcon as HeartSolidIcon } from '@heroicons/react/24/solid';
import { Button } from '../../components/ui/button';

interface AccessoryProduct {
  id: string;
  name: string;
  slug: string;
  price: number;
  compare_price?: number;
  category: string;
  subcategory: string;
  brand: string;
  image: string;
  images: string[];
  description: string;
  rating: number;
  reviews: number;
  inStock: boolean;
  isNew?: boolean;
  isSale?: boolean;
  discount?: number;
  colors: string[];
  sizes?: string[];
  material?: string;
  tags: string[];
}

const AccessoriesPage: React.FC = () => {
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sortBy, setSortBy] = useState('featured');
  const [filterCategory, setFilterCategory] = useState('all');
  const [priceRange, setPriceRange] = useState([0, 500]);
  const [showFilters, setShowFilters] = useState(false);
  const [wishlist, setWishlist] = useState<string[]>([]);
  const [hoveredProduct, setHoveredProduct] = useState<string | null>(null);

  // Accessories data using the img/ images for accessories
  const accessories: AccessoryProduct[] = [
    {
      id: '1',
      name: 'Premium Leather Watch',
      slug: 'premium-leather-watch',
      price: 299.99,
      compare_price: 399.99,
      category: 'accessories',
      subcategory: 'watches',
      brand: 'Luxury Time',
      image: 'https://images.unsplash.com/photo-1524592094714-0f0654e20314?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80',
      images: ['/images/img1.png', '/images/products/A.JPG', '/images/products/B.JPG'],
      description: 'Elegant leather watch with premium craftsmanship and timeless design',
      rating: 4.8,
      reviews: 124,
      inStock: true,
      isNew: true,
      discount: 25,
      colors: ['Black', 'Brown', 'Navy'],
      material: 'Genuine Leather',
      tags: ['luxury', 'formal', 'business']
    },
    {
      id: '2',
      name: 'Designer Handbag Collection',
      slug: 'designer-handbag-collection',
      price: 189.99,
      compare_price: 249.99,
      category: 'accessories',
      subcategory: 'bags',
      brand: 'Fashion Elite',
      image: '/images/img2.png',
      images: ['/images/img2.png', '/images/products/C.JPG', '/images/products/D.JPG'],
      description: 'Stylish designer handbag perfect for any occasion',
      rating: 4.6,
      reviews: 89,
      inStock: true,
      isSale: true,
      discount: 24,
      colors: ['Black', 'Beige', 'Red'],
      material: 'Premium Synthetic',
      tags: ['trendy', 'casual', 'elegant']
    },
    {
      id: '3',
      name: 'Luxury Jewelry Set',
      slug: 'luxury-jewelry-set',
      price: 159.99,
      compare_price: 199.99,
      category: 'accessories',
      subcategory: 'jewelry',
      brand: 'Sparkle & Shine',
      image: '/images/img3.png',
      images: ['/images/img3.png', '/images/products/e.JPG', '/images/products/f.JPG'],
      description: 'Exquisite jewelry set with matching necklace and earrings',
      rating: 4.9,
      reviews: 156,
      inStock: true,
      isNew: true,
      discount: 20,
      colors: ['Gold', 'Silver', 'Rose Gold'],
      material: '18K Gold Plated',
      tags: ['luxury', 'formal', 'gift']
    },
    {
      id: '4',
      name: 'Premium Sunglasses',
      slug: 'premium-sunglasses',
      price: 129.99,
      compare_price: 179.99,
      category: 'accessories',
      subcategory: 'eyewear',
      brand: 'Vision Pro',
      image: '/images/img4.png',
      images: ['/images/img4.png', '/images/products/g.JPG', '/images/products/h.JPG'],
      description: 'High-quality sunglasses with UV protection and stylish design',
      rating: 4.7,
      reviews: 203,
      inStock: true,
      isSale: true,
      discount: 28,
      colors: ['Black', 'Tortoise', 'Blue'],
      material: 'Acetate Frame',
      tags: ['casual', 'summer', 'protection']
    },
    {
      id: '5',
      name: 'Silk Scarf Collection',
      slug: 'silk-scarf-collection',
      price: 79.99,
      compare_price: 99.99,
      category: 'accessories',
      subcategory: 'scarves',
      brand: 'Elegant Silk',
      image: '/images/products/YO.JPG',
      images: ['/images/products/YO.JPG', '/images/products/YO2.JPG', '/images/products/YO3.JPG'],
      description: 'Luxurious silk scarves with beautiful patterns and colors',
      rating: 4.5,
      reviews: 67,
      inStock: true,
      discount: 20,
      colors: ['Floral', 'Abstract', 'Geometric'],
      material: '100% Silk',
      tags: ['elegant', 'versatile', 'gift']
    },
    {
      id: '6',
      name: 'Leather Belt Set',
      slug: 'leather-belt-set',
      price: 89.99,
      compare_price: 119.99,
      category: 'accessories',
      subcategory: 'belts',
      brand: 'Classic Leather',
      image: '/images/products/A.JPG',
      images: ['/images/products/A.JPG', '/images/products/B.JPG', '/images/products/C.JPG'],
      description: 'Premium leather belts for formal and casual wear',
      rating: 4.4,
      reviews: 91,
      inStock: true,
      discount: 25,
      colors: ['Black', 'Brown', 'Tan'],
      sizes: ['S', 'M', 'L', 'XL'],
      material: 'Genuine Leather',
      tags: ['formal', 'casual', 'essential']
    }
  ];

  const categories = [
    { id: 'all', name: 'All Accessories', count: accessories.length },
    { id: 'watches', name: 'Watches', count: accessories.filter(p => p.subcategory === 'watches').length },
    { id: 'bags', name: 'Bags', count: accessories.filter(p => p.subcategory === 'bags').length },
    { id: 'jewelry', name: 'Jewelry', count: accessories.filter(p => p.subcategory === 'jewelry').length },
    { id: 'eyewear', name: 'Eyewear', count: accessories.filter(p => p.subcategory === 'eyewear').length },
    { id: 'scarves', name: 'Scarves', count: accessories.filter(p => p.subcategory === 'scarves').length },
    { id: 'belts', name: 'Belts', count: accessories.filter(p => p.subcategory === 'belts').length }
  ];

  const sortOptions = [
    { value: 'featured', label: 'Featured' },
    { value: 'price-low', label: 'Price: Low to High' },
    { value: 'price-high', label: 'Price: High to Low' },
    { value: 'rating', label: 'Highest Rated' },
    { value: 'newest', label: 'Newest First' }
  ];

  // Filter and sort products
  const filteredProducts = accessories
    .filter(product => {
      if (filterCategory !== 'all' && product.subcategory !== filterCategory) return false;
      if (product.price < priceRange[0] || product.price > priceRange[1]) return false;
      return true;
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'price-low': return a.price - b.price;
        case 'price-high': return b.price - a.price;
        case 'rating': return b.rating - a.rating;
        case 'newest': return (a.isNew ? 1 : 0) - (b.isNew ? 1 : 0);
        default: return 0;
      }
    });

  const toggleWishlist = (productId: string) => {
    setWishlist(prev => 
      prev.includes(productId) 
        ? prev.filter(id => id !== productId)
        : [...prev, productId]
    );
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section */}
      <section className="relative h-96 bg-gradient-to-r from-purple-900 via-blue-900 to-indigo-900 overflow-hidden">
        <div className="absolute inset-0">
          <img 
            src="/images/img1.png" 
            alt="Accessories Collection" 
            className="w-full h-full object-cover opacity-30"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-black/60 to-transparent" />
        </div>
        
        <div className="relative z-10 container mx-auto px-4 h-full flex items-center">
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="max-w-2xl text-white"
          >
            <h1 className="text-5xl md:text-6xl font-bold mb-6">
              Premium <span className="text-transparent bg-clip-text bg-gradient-to-r from-yellow-400 to-orange-500">Accessories</span>
            </h1>
            <p className="text-xl mb-8 text-gray-200">
              Complete your perfect look with our curated collection of luxury accessories
            </p>
            <div className="flex flex-wrap gap-4">
              <Button size="lg" className="bg-gradient-to-r from-yellow-500 to-orange-500 hover:from-yellow-600 hover:to-orange-600">
                Shop Collection
              </Button>
              <Button size="lg" variant="outline" className="border-white text-white hover:bg-white hover:text-gray-900">
                View Lookbook
              </Button>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Sidebar Filters */}
          <motion.div 
            className={`lg:w-80 ${showFilters ? 'block' : 'hidden lg:block'}`}
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="bg-white rounded-2xl shadow-lg p-6 sticky top-4">
              <h3 className="text-xl font-bold mb-6">Filters</h3>
              
              {/* Categories */}
              <div className="mb-6">
                <h4 className="font-semibold mb-3">Categories</h4>
                <div className="space-y-2">
                  {categories.map(category => (
                    <button
                      key={category.id}
                      onClick={() => setFilterCategory(category.id)}
                      className={`w-full text-left px-3 py-2 rounded-lg transition-colors ${
                        filterCategory === category.id 
                          ? 'bg-blue-100 text-blue-800 font-medium' 
                          : 'hover:bg-gray-100'
                      }`}
                    >
                      <span>{category.name}</span>
                      <span className="float-right text-sm text-gray-500">({category.count})</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Price Range */}
              <div className="mb-6">
                <h4 className="font-semibold mb-3">Price Range</h4>
                <div className="space-y-3">
                  <div className="flex justify-between text-sm text-gray-600">
                    <span>${priceRange[0]}</span>
                    <span>${priceRange[1]}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="500"
                    value={priceRange[1]}
                    onChange={(e) => setPriceRange([priceRange[0], parseInt(e.target.value)])}
                    className="w-full"
                  />
                </div>
              </div>

              {/* Quick Filters */}
              <div className="mb-6">
                <h4 className="font-semibold mb-3">Quick Filters</h4>
                <div className="flex flex-wrap gap-2">
                  {['New Arrivals', 'On Sale', 'Premium', 'Luxury'].map(filter => (
                    <button
                      key={filter}
                      className="px-3 py-1 text-sm border border-gray-300 rounded-full hover:border-blue-500 hover:text-blue-600 transition-colors"
                    >
                      {filter}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>

          {/* Products Section */}
          <div className="flex-1">
            {/* Toolbar */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
              <div className="flex items-center gap-4">
                <button
                  onClick={() => setShowFilters(!showFilters)}
                  className="lg:hidden flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                >
                  <FunnelIcon className="h-5 w-5" />
                  Filters
                </button>
                <p className="text-gray-600">
                  Showing {filteredProducts.length} of {accessories.length} products
                </p>
              </div>

              <div className="flex items-center gap-4">
                {/* Sort Dropdown */}
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  {sortOptions.map(option => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>

                {/* View Mode Toggle */}
                <div className="flex border border-gray-300 rounded-lg overflow-hidden">
                  <button
                    onClick={() => setViewMode('grid')}
                    className={`p-2 ${viewMode === 'grid' ? 'bg-blue-500 text-white' : 'hover:bg-gray-50'}`}
                  >
                    <Squares2X2Icon className="h-5 w-5" />
                  </button>
                  <button
                    onClick={() => setViewMode('list')}
                    className={`p-2 ${viewMode === 'list' ? 'bg-blue-500 text-white' : 'hover:bg-gray-50'}`}
                  >
                    <ListBulletIcon className="h-5 w-5" />
                  </button>
                </div>
              </div>
            </div>

            {/* Products Grid/List */}
            <motion.div 
              className={`grid gap-6 ${
                viewMode === 'grid' 
                  ? 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3' 
                  : 'grid-cols-1'
              }`}
              layout
            >
              <AnimatePresence>
                {filteredProducts.map((product, index) => (
                  <ProductCard
                    key={product.id}
                    product={product}
                    index={index}
                    viewMode={viewMode}
                    isWishlisted={wishlist.includes(product.id)}
                    onToggleWishlist={() => toggleWishlist(product.id)}
                    onHover={setHoveredProduct}
                    isHovered={hoveredProduct === product.id}
                  />
                ))}
              </AnimatePresence>
            </motion.div>

            {/* Load More Button */}
            <div className="text-center mt-12">
              <Button size="lg" variant="outline" className="px-8">
                Load More Products
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Product Card Component
interface ProductCardProps {
  product: AccessoryProduct;
  index: number;
  viewMode: 'grid' | 'list';
  isWishlisted: boolean;
  onToggleWishlist: () => void;
  onHover: (id: string | null) => void;
  isHovered: boolean;
}

const ProductCard: React.FC<ProductCardProps> = ({
  product,
  index,
  viewMode,
  isWishlisted,
  onToggleWishlist,
  onHover,
  isHovered
}) => {
  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -50 }}
      transition={{ delay: index * 0.1, duration: 0.6 }}
      className={`bg-white rounded-2xl shadow-lg overflow-hidden group cursor-pointer transform-gpu ${
        viewMode === 'list' ? 'flex' : ''
      }`}
      onMouseEnter={() => onHover(product.id)}
      onMouseLeave={() => onHover(null)}
      whileHover={{ y: -5, scale: viewMode === 'grid' ? 1.02 : 1 }}
    >
      {/* Image Section */}
      <div className={`relative overflow-hidden ${viewMode === 'list' ? 'w-64 flex-shrink-0' : 'aspect-square'}`}>
        <img
          src={product.image}
          alt={product.name}
          className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
        />
        
        {/* Badges */}
        <div className="absolute top-4 left-4 flex flex-col gap-2">
          {product.isNew && (
            <span className="px-2 py-1 bg-green-500 text-white text-xs font-bold rounded-full">
              NEW
            </span>
          )}
          {product.isSale && (
            <span className="px-2 py-1 bg-red-500 text-white text-xs font-bold rounded-full">
              SALE
            </span>
          )}
          {product.discount && (
            <span className="px-2 py-1 bg-orange-500 text-white text-xs font-bold rounded-full">
              -{product.discount}%
            </span>
          )}
        </div>

        {/* Action Buttons */}
        <div className="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
          <motion.button
            onClick={(e) => {
              e.preventDefault();
              onToggleWishlist();
            }}
            className="p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white transition-colors"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            {isWishlisted ? (
              <HeartSolidIcon className="h-5 w-5 text-red-500" />
            ) : (
              <HeartIcon className="h-5 w-5 text-gray-700" />
            )}
          </motion.button>
          
          <motion.button
            className="p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white transition-colors"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <EyeIcon className="h-5 w-5 text-gray-700" />
          </motion.button>
        </div>

        {/* Quick Add to Cart */}
        <div className="absolute bottom-4 left-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
          <Button className="w-full bg-black/80 backdrop-blur-sm text-white hover:bg-black">
            <ShoppingBagIcon className="h-4 w-4 mr-2" />
            Add to Cart
          </Button>
        </div>
      </div>

      {/* Content Section */}
      <div className="p-6 flex-1">
        <div className="mb-2">
          <span className="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-1 rounded-full">
            {product.subcategory}
          </span>
        </div>

        <Link to={`/products/${product.slug}`}>
          <h3 className="font-bold text-lg text-gray-900 mb-2 group-hover:text-blue-600 transition-colors line-clamp-2">
            {product.name}
          </h3>
        </Link>

        <p className="text-sm text-gray-600 mb-3 line-clamp-2">
          {product.description}
        </p>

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
            {product.rating} ({product.reviews} reviews)
          </span>
        </div>

        {/* Colors */}
        {product.colors && (
          <div className="flex items-center gap-2 mb-3">
            <span className="text-sm text-gray-600">Colors:</span>
            <div className="flex gap-1">
              {product.colors.slice(0, 3).map((color, i) => (
                <div
                  key={i}
                  className="w-4 h-4 rounded-full border border-gray-300"
                  style={{ backgroundColor: color.toLowerCase() }}
                  title={color}
                />
              ))}
              {product.colors.length > 3 && (
                <span className="text-xs text-gray-500">+{product.colors.length - 3}</span>
              )}
            </div>
          </div>
        )}

        {/* Price */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-2xl font-bold text-gray-900">
              ${product.price}
            </span>
            {product.compare_price && (
              <span className="text-lg text-gray-500 line-through">
                ${product.compare_price}
              </span>
            )}
          </div>
          
          {!product.inStock && (
            <span className="text-sm text-red-500 font-medium">Out of Stock</span>
          )}
        </div>
      </div>
    </motion.div>
  );
};

export default AccessoriesPage;
