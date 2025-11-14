import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRightIcon, StarIcon, ShoppingBagIcon, HeartIcon, EyeIcon } from '@heroicons/react/24/solid';
import { Button } from '../../components/ui/button';

const HomePage: React.FC = () => {
  const [currentSlide, setCurrentSlide] = useState(0);
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });

  // Track mouse position for 3D effects
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setMousePosition({
        x: (e.clientX / window.innerWidth) * 2 - 1,
        y: (e.clientY / window.innerHeight) * 2 - 1,
      });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  // Hero slides data with actual images
  const heroSlides = [
    {
      id: 1,
      image: 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
      title: 'Premium Fashion',
      subtitle: 'Discover luxury clothing and accessories',
      description: 'Elevate your style with our curated collection of premium fashion',
      cta: 'Shop Collection',
      link: '/products'
    },
    {
      id: 2,
      image: 'https://images.unsplash.com/photo-1445205170230-053b83016050?ixlib=rb-4.0.3&auto=format&fit=crop&w=2071&q=80',
      title: 'Latest Trends',
      subtitle: 'Stay ahead with fashion-forward designs',
      description: 'Discover the newest styles and trending pieces for every occasion',
      cta: 'Explore Trends',
      link: '/products'
    },
    {
      id: 3,
      image: 'https://images.unsplash.com/photo-1483985988355-763728e1935b?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
      title: 'Exclusive Accessories',
      subtitle: 'Complete your look with premium accessories',
      description: 'From luxury watches to designer bags - find the perfect finishing touch',
      cta: 'View Accessories',
      link: '/accessories'
    },
    {
      id: 4,
      image: 'https://images.unsplash.com/photo-1558769132-cb1aea458c5e?ixlib=rb-4.0.3&auto=format&fit=crop&w=2074&q=80',
      title: 'Footwear Collection',
      subtitle: 'Step up your style game',
      description: 'Premium shoes for every occasion - from casual to formal',
      cta: 'Shop Shoes',
      link: '/products?category=shoes'
    }
  ];

  // Featured products with proper category images
  const featuredProducts = [
    {
      id: "1",
      name: "Premium Men's Shirt",
      slug: "premium-mens-shirt",
      price: 89.99,
      compare_price: 129.99,
      category_name: "clothing",
      brand_name: "Premium Brand",
      is_featured: true,
      is_in_stock: true,
      discount_percentage: 31,
      primary_image: "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
      short_description: "High-quality premium men's shirt with modern fit"
    },
    {
      id: "2",
      name: "Luxury Watch",
      slug: "luxury-watch",
      price: 299.99,
      compare_price: 399.99,
      category_name: "accessories",
      brand_name: "Luxury Timepieces",
      is_featured: true,
      is_in_stock: true,
      discount_percentage: 25,
      primary_image: "https://images.unsplash.com/photo-1524592094714-0f0654e20314?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
      short_description: "Elegant luxury watch with precision craftsmanship"
    },
    {
      id: "3",
      name: "Designer Sneakers",
      slug: "designer-sneakers",
      price: 159.99,
      compare_price: 199.99,
      category_name: "shoes",
      brand_name: "Designer Footwear",
      is_featured: true,
      is_in_stock: true,
      discount_percentage: 20,
      primary_image: "https://images.unsplash.com/photo-1549298916-b41d501d3772?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
      short_description: "Stylish designer sneakers for ultimate comfort"
    },
    {
      id: "4",
      name: "Women's Elegant Dress",
      slug: "womens-elegant-dress",
      price: 179.99,
      compare_price: 249.99,
      category_name: "clothing",
      brand_name: "Elegant Collection",
      is_featured: true,
      is_in_stock: true,
      discount_percentage: 28,
      primary_image: "https://images.unsplash.com/photo-1539008835657-9e8e9680c956?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
      short_description: "Beautiful elegant dress for special occasions"
    }
  ];

  // Auto-slide functionality
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % heroSlides.length);
    }, 5000);

    return () => clearInterval(timer);
  }, [heroSlides.length]);

  const categories = [
    {
      name: "Clothing",
      description: "Latest fashion trends",
      image: "/api/placeholder/400/300",
      link: "/products?category=clothing"
    },
    {
      name: "Accessories",
      description: "Complete your look",
      image: "/api/placeholder/400/300",
      link: "/products?category=accessories"
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Hero Section with 3D Effects */}
      <section className="relative h-[700px] overflow-hidden">
        <AnimatePresence mode="wait">
          {heroSlides.map((slide, index) => (
            index === currentSlide && (
              <motion.div
                key={slide.id}
                className="absolute inset-0"
                initial={{ opacity: 0, scale: 1.1 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                transition={{ duration: 0.8, ease: "easeInOut" }}
              >
                <div className="relative h-full">
                  {/* Background Image with Parallax */}
                  <motion.div
                    className="absolute inset-0"
                    style={{
                      transform: `translate3d(${mousePosition.x * 10}px, ${mousePosition.y * 10}px, 0) rotateX(${mousePosition.y * 2}deg) rotateY(${mousePosition.x * 2}deg)`,
                      transformStyle: 'preserve-3d',
                    }}
                  >
                    <img
                      src={slide.image}
                      alt={slide.title}
                      className="w-full h-full object-cover"
                    />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/40 to-transparent" />
                  </motion.div>

                  {/* Content with 3D Transform */}
                  <div className="relative z-10 container mx-auto px-4 h-full flex items-center">
                    <motion.div
                      className="max-w-3xl text-white"
                      style={{
                        transform: `translate3d(${mousePosition.x * -5}px, ${mousePosition.y * -5}px, 50px)`,
                        transformStyle: 'preserve-3d',
                      }}
                    >
                      <motion.h1
                        className="text-6xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-white to-blue-200 bg-clip-text text-transparent"
                        initial={{ y: 100, opacity: 0, rotateX: 90 }}
                        animate={{ y: 0, opacity: 1, rotateX: 0 }}
                        transition={{ delay: 0.2, duration: 0.8, ease: "easeOut" }}
                      >
                        {slide.title}
                      </motion.h1>
                      
                      <motion.p
                        className="text-2xl md:text-3xl mb-6 text-blue-100 font-light"
                        initial={{ y: 80, opacity: 0, rotateX: 90 }}
                        animate={{ y: 0, opacity: 1, rotateX: 0 }}
                        transition={{ delay: 0.4, duration: 0.8, ease: "easeOut" }}
                      >
                        {slide.subtitle}
                      </motion.p>
                      
                      <motion.p
                        className="text-lg mb-10 text-gray-200 max-w-2xl leading-relaxed"
                        initial={{ y: 60, opacity: 0, rotateX: 90 }}
                        animate={{ y: 0, opacity: 1, rotateX: 0 }}
                        transition={{ delay: 0.6, duration: 0.8, ease: "easeOut" }}
                      >
                        {slide.description}
                      </motion.p>
                      
                      <motion.div
                        initial={{ y: 40, opacity: 0, scale: 0.8 }}
                        animate={{ y: 0, opacity: 1, scale: 1 }}
                        transition={{ delay: 0.8, duration: 0.6, ease: "easeOut" }}
                        whileHover={{ scale: 1.05, rotateY: 5 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        <Link to={slide.link}>
                          <Button 
                            size="lg" 
                            className="text-xl px-12 py-4 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-2xl hover:shadow-blue-500/25 transition-all duration-300"
                          >
                            {slide.cta}
                            <ArrowRightIcon className="ml-3 h-6 w-6" />
                          </Button>
                        </Link>
                      </motion.div>
                    </motion.div>
                  </div>

                </div>
              </motion.div>
            )
          ))}
        </AnimatePresence>

        {/* Slide indicators */}
        <div className="absolute bottom-6 left-1/2 transform -translate-x-1/2 z-20">
          <div className="flex space-x-2">
            {heroSlides.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentSlide(index)}
                className={`w-3 h-3 rounded-full transition-colors ${
                  index === currentSlide ? 'bg-white' : 'bg-white/50'
                }`}
              />
            ))}
          </div>
        </div>
      </section>

      {/* Categories Section */}
      <section className="py-16 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Shop by Category
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Discover our wide range of products across different categories
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {categories.map((category, index) => (
              <motion.div
                key={category.name}
                className="group relative overflow-hidden rounded-2xl shadow-lg"
                initial={{ y: 50, opacity: 0 }}
                whileInView={{ y: 0, opacity: 1 }}
                transition={{ delay: index * 0.2 }}
                viewport={{ once: true }}
              >
                <div className="aspect-[4/3] bg-gray-200">
                  <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
                  <div className="absolute bottom-6 left-6 text-white">
                    <h3 className="text-2xl font-bold mb-2">{category.name}</h3>
                    <p className="text-gray-200 mb-4">{category.description}</p>
                    <Link to={category.link}>
                      <Button variant="secondary" className="group-hover:bg-white group-hover:text-gray-900 transition-colors">
                        Explore
                        <ArrowRightIcon className="ml-2 h-4 w-4" />
                      </Button>
                    </Link>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Featured Products Section with 3D Cards */}
      <section className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <motion.div 
            className="text-center mb-16"
            initial={{ opacity: 0, y: 50 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            viewport={{ once: true }}
          >
            <h2 className="text-5xl md:text-6xl font-bold bg-gradient-to-r from-gray-900 via-blue-800 to-purple-800 bg-clip-text text-transparent mb-6">
              Featured Products
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed">
              Handpicked products that we think you'll love - crafted with precision and designed for excellence
            </p>
          </motion.div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
            {featuredProducts.map((product, index) => (
              <ProductCard3D key={product.id} product={product} index={index} />
            ))}
          </div>

          <motion.div 
            className="text-center mt-16"
            initial={{ opacity: 0, scale: 0.8 }}
            whileInView={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            viewport={{ once: true }}
          >
            <Link to="/products">
              <Button 
                size="lg" 
                variant="outline" 
                className="text-lg px-10 py-4 border-2 border-gray-800 hover:bg-gray-800 hover:text-white transition-all duration-300 hover:scale-105"
              >
                View All Products
                <ArrowRightIcon className="ml-3 h-6 w-6" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <motion.div
              className="text-center"
              initial={{ y: 50, opacity: 0 }}
              whileInView={{ y: 0, opacity: 1 }}
              transition={{ delay: 0.1 }}
              viewport={{ once: true }}
            >
              <div className="w-16 h-16 bg-primary rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold mb-2">Free Shipping</h3>
              <p className="text-gray-600">Free shipping on orders over $100</p>
            </motion.div>

            <motion.div
              className="text-center"
              initial={{ y: 50, opacity: 0 }}
              whileInView={{ y: 0, opacity: 1 }}
              transition={{ delay: 0.2 }}
              viewport={{ once: true }}
            >
              <div className="w-16 h-16 bg-primary rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold mb-2">Quality Guarantee</h3>
              <p className="text-gray-600">30-day money-back guarantee</p>
            </motion.div>

            <motion.div
              className="text-center"
              initial={{ y: 50, opacity: 0 }}
              whileInView={{ y: 0, opacity: 1 }}
              transition={{ delay: 0.3 }}
              viewport={{ once: true }}
            >
              <div className="w-16 h-16 bg-primary rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192L5.636 18.364M12 2.25a9.75 9.75 0 100 19.5 9.75 9.75 0 000-19.5z" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold mb-2">24/7 Support</h3>
              <p className="text-gray-600">Round-the-clock customer support</p>
            </motion.div>
          </div>
        </div>
      </section>
    </div>
  );
};

// Enhanced 3D Product Card Component
interface ProductCardProps {
  product: {
    id: string;
    name: string;
    slug: string;
    price: number;
    compare_price: number;
    category_name: string;
    brand_name: string;
    is_featured: boolean;
    is_in_stock: boolean;
    discount_percentage: number;
    primary_image: string;
    short_description: string;
  };
  index: number;
}

const ProductCard3D: React.FC<ProductCardProps> = ({ product, index }) => {
  const [isHovered, setIsHovered] = useState(false);

  return (
    <motion.div
      className="group cursor-pointer perspective-1000"
      initial={{ y: 100, opacity: 0, rotateX: 45 }}
      whileInView={{ y: 0, opacity: 1, rotateX: 0 }}
      transition={{ 
        delay: index * 0.15, 
        duration: 0.8,
        ease: "easeOut"
      }}
      viewport={{ once: true }}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
      whileHover={{ 
        y: -10,
        rotateY: 5,
        rotateX: 5,
        scale: 1.02
      }}
      style={{ transformStyle: 'preserve-3d' }}
    >
      <Link to={`/products/${product.slug}`}>
        <div className="relative bg-white rounded-2xl shadow-xl overflow-hidden transform-gpu transition-all duration-500 hover:shadow-2xl hover:shadow-blue-500/20">
          {/* Image Container with 3D Effect */}
          <div className="relative overflow-hidden">
            <motion.div 
              className="aspect-[4/5] bg-gradient-to-br from-gray-100 to-gray-200"
              whileHover={{ scale: 1.1 }}
              transition={{ duration: 0.6, ease: "easeOut" }}
            >
              <img
                src={product.primary_image}
                alt={product.name}
                className="w-full h-full object-cover transition-transform duration-700"
                style={{
                  transform: isHovered ? 'scale(1.1) rotateZ(2deg)' : 'scale(1)',
                }}
              />
              
              {/* Overlay with gradient */}
              <div className="absolute inset-0 bg-gradient-to-t from-black/20 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
            </motion.div>

            {/* Discount Badge */}
            {product.discount_percentage > 0 && (
              <motion.div 
                className="absolute top-4 left-4 bg-gradient-to-r from-red-500 to-pink-500 text-white px-3 py-1 rounded-full text-sm font-bold shadow-lg"
                initial={{ scale: 0, rotate: -180 }}
                animate={{ scale: 1, rotate: 0 }}
                transition={{ delay: index * 0.1 + 0.5, type: "spring", stiffness: 200 }}
              >
                -{product.discount_percentage}%
              </motion.div>
            )}

            {/* Quick Action Buttons */}
            <motion.div 
              className="absolute top-4 right-4 flex flex-col space-y-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300"
              initial={{ x: 50 }}
              whileInView={{ x: 0 }}
              transition={{ delay: index * 0.1 + 0.3 }}
            >
              <motion.button
                className="p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white transition-colors"
                whileHover={{ scale: 1.1, rotate: 10 }}
                whileTap={{ scale: 0.9 }}
              >
                <HeartIcon className="h-5 w-5 text-gray-700 hover:text-red-500 transition-colors" />
              </motion.button>
              <motion.button
                className="p-2 bg-white/90 backdrop-blur-sm rounded-full shadow-lg hover:bg-white transition-colors"
                whileHover={{ scale: 1.1, rotate: -10 }}
                whileTap={{ scale: 0.9 }}
              >
                <EyeIcon className="h-5 w-5 text-gray-700 hover:text-blue-500 transition-colors" />
              </motion.button>
            </motion.div>

            {/* Stock Status */}
            {!product.is_in_stock && (
              <div className="absolute inset-0 bg-black/60 flex items-center justify-center backdrop-blur-sm">
                <span className="text-white font-bold text-lg">Out of Stock</span>
              </div>
            )}
          </div>

          {/* Product Info with 3D Transform */}
          <motion.div 
            className="p-6 bg-white"
            style={{
              transform: isHovered ? 'translateZ(20px)' : 'translateZ(0px)',
              transformStyle: 'preserve-3d'
            }}
            transition={{ duration: 0.3 }}
          >
            <div className="mb-2">
              <span className="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-1 rounded-full">
                {product.category_name}
              </span>
            </div>
            
            <h3 className="font-bold text-lg text-gray-900 mb-2 group-hover:text-blue-600 transition-colors line-clamp-2">
              {product.name}
            </h3>
            
            <p className="text-sm text-gray-600 mb-3 line-clamp-2">
              {product.short_description}
            </p>
            
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-2">
                <span className="text-2xl font-bold text-gray-900">
                  ${product.price}
                </span>
                {product.compare_price && product.compare_price > product.price && (
                  <span className="text-sm text-gray-500 line-through">
                    ${product.compare_price}
                  </span>
                )}
              </div>
              
              <div className="flex items-center space-x-1">
                {[...Array(5)].map((_, i) => (
                  <StarIcon 
                    key={i} 
                    className={`h-4 w-4 ${i < 4 ? 'text-yellow-400' : 'text-gray-300'}`} 
                  />
                ))}
                <span className="text-sm text-gray-600 ml-1">(4.5)</span>
              </div>
            </div>

            {/* Add to Cart Button */}
            <motion.button
              className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white py-3 px-4 rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-300 flex items-center justify-center space-x-2"
              whileHover={{ 
                scale: 1.02,
                boxShadow: "0 20px 40px rgba(59, 130, 246, 0.3)"
              }}
              whileTap={{ scale: 0.98 }}
            >
              <ShoppingBagIcon className="h-5 w-5" />
              <span>Add to Cart</span>
            </motion.button>
          </motion.div>
        </div>
      </Link>
    </motion.div>
  );
};

export default HomePage;
