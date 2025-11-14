import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  XMarkIcon,
  StarIcon,
  HeartIcon,
  ShoppingBagIcon,
  TruckIcon,
  ShieldCheckIcon,
  ArrowPathIcon,
  CheckIcon
} from '@heroicons/react/24/outline';
import { StarIcon as StarIconSolid } from '@heroicons/react/24/solid';
import { Button } from '../ui/button';
import { useCartStore } from '../../store/cartStore';
import { useAuthStore } from '../../store/authStore';
import { toast } from 'react-hot-toast';

interface Product {
  id: string;
  name: string;
  price: number;
  compare_price?: number;
  image: string;
  rating: number;
  reviews: number;
  description: string;
  category: string;
  sizes?: string[];
  colors?: string[];
}

interface ProductQuickViewProps {
  product: Product | null;
  isOpen: boolean;
  onClose: () => void;
}

const ProductQuickView: React.FC<ProductQuickViewProps> = ({ 
  product, 
  isOpen, 
  onClose 
}) => {
  const [selectedSize, setSelectedSize] = useState<string>('');
  const [selectedColor, setSelectedColor] = useState<string>('');
  const [quantity, setQuantity] = useState(1);
  const [isAddingToCart, setIsAddingToCart] = useState(false);
  const [addedToCart, setAddedToCart] = useState(false);
  const { addToCart } = useCartStore();
  const { isAuthenticated } = useAuthStore();

  if (!product) return null;

  const handleAddToCart = async () => {
    if (product.sizes && product.sizes.length > 0 && !selectedSize) {
      toast.error('Please select a size');
      return;
    }

    if (!isAuthenticated) {
      toast.error('Please sign in to add items to cart');
      return;
    }

    setIsAddingToCart(true);
    try {
      await addToCart(
        product.id,
        quantity,
        selectedSize || selectedColor || undefined
      );
      setAddedToCart(true);
      toast.success(`${product.name} added to cart!`, {
        icon: '🛒',
        duration: 3000,
      });
      
      // Reset added state after 3 seconds
      setTimeout(() => setAddedToCart(false), 3000);
    } catch (error: any) {
      console.error('Cart error:', error);
      toast.error(error.response?.data?.message || 'Failed to add to cart. Please try again.');
    } finally {
      setIsAddingToCart(false);
    }
  };

  const discountPercentage = product.compare_price 
    ? Math.round(((product.compare_price - product.price) / product.compare_price) * 100)
    : 0;

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex min-h-screen items-center justify-center p-4">
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black bg-opacity-50"
              onClick={onClose}
            />

            {/* Modal */}
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="relative bg-white rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
            >
              {/* Close Button */}
              <button
                onClick={onClose}
                className="absolute right-4 top-4 z-10 p-2 bg-white rounded-full shadow-md hover:bg-gray-50"
              >
                <XMarkIcon className="h-5 w-5 text-gray-500" />
              </button>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-8 p-6">
                {/* Product Image */}
                <div className="relative">
                  <img
                    src={product.image}
                    alt={product.name}
                    className="w-full h-96 object-cover rounded-lg"
                  />
                  
                  {discountPercentage > 0 && (
                    <div className="absolute top-4 left-4 bg-red-500 text-white px-3 py-1 rounded-full text-sm font-medium">
                      -{discountPercentage}%
                    </div>
                  )}

                  {/* Quick Actions */}
                  <div className="absolute bottom-4 right-4 flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="bg-white/90 backdrop-blur"
                    >
                      <HeartIcon className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                {/* Product Details */}
                <div className="space-y-6">
                  {/* Title and Price */}
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900 mb-2">
                      {product.name}
                    </h2>
                    
                    <div className="flex items-center gap-3 mb-2">
                      <span className="text-3xl font-bold text-gray-900">
                        ${product.price}
                      </span>
                      {product.compare_price && (
                        <span className="text-xl text-gray-500 line-through">
                          ${product.compare_price}
                        </span>
                      )}
                    </div>

                    {/* Rating */}
                    <div className="flex items-center gap-2">
                      <div className="flex">
                        {[...Array(5)].map((_, i) => (
                          <StarIconSolid
                            key={i}
                            className={`h-5 w-5 ${
                              i < Math.floor(product.rating)
                                ? 'text-yellow-400'
                                : 'text-gray-300'
                            }`}
                          />
                        ))}
                      </div>
                      <span className="text-sm text-gray-600">
                        {product.rating} ({product.reviews} reviews)
                      </span>
                    </div>
                  </div>

                  {/* Description */}
                  <div>
                    <h3 className="font-medium text-gray-900 mb-2">Description</h3>
                    <p className="text-gray-600">{product.description}</p>
                  </div>

                  {/* Size Selection */}
                  {product.sizes && product.sizes.length > 0 && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">Size</h3>
                      <div className="flex gap-2">
                        {product.sizes.map((size) => (
                          <button
                            key={size}
                            onClick={() => setSelectedSize(size)}
                            className={`px-4 py-2 border rounded-md transition-colors ${
                              selectedSize === size
                                ? 'border-blue-500 bg-blue-50 text-blue-700'
                                : 'border-gray-300 hover:border-gray-400'
                            }`}
                          >
                            {size}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Color Selection */}
                  {product.colors && product.colors.length > 0 && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">Color</h3>
                      <div className="flex gap-2">
                        {product.colors.map((color) => (
                          <button
                            key={color}
                            onClick={() => setSelectedColor(color)}
                            className={`w-8 h-8 rounded-full border-2 transition-all ${
                              selectedColor === color
                                ? 'border-blue-500 scale-110'
                                : 'border-gray-300'
                            }`}
                            style={{ backgroundColor: color }}
                          />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Quantity */}
                  <div>
                    <h3 className="font-medium text-gray-900 mb-2">Quantity</h3>
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() => setQuantity(Math.max(1, quantity - 1))}
                        className="p-2 border border-gray-300 rounded-md hover:bg-gray-50"
                      >
                        -
                      </button>
                      <span className="w-12 text-center">{quantity}</span>
                      <button
                        onClick={() => setQuantity(quantity + 1)}
                        className="p-2 border border-gray-300 rounded-md hover:bg-gray-50"
                      >
                        +
                      </button>
                    </div>
                  </div>

                  {/* Add to Cart Button */}
                  <Button
                    onClick={handleAddToCart}
                    disabled={isAddingToCart || addedToCart}
                    className={`w-full transition-all ${
                      addedToCart 
                        ? 'bg-green-600 hover:bg-green-700' 
                        : 'bg-blue-600 hover:bg-blue-700'
                    }`}
                    size="lg"
                  >
                    {addedToCart ? (
                      <>
                        <CheckIcon className="h-5 w-5 mr-2" />
                        Added to Cart!
                      </>
                    ) : isAddingToCart ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                        Adding...
                      </>
                    ) : !isAuthenticated ? (
                      <>
                        <ShoppingBagIcon className="h-5 w-5 mr-2" />
                        Sign in to Add to Cart
                      </>
                    ) : (
                      <>
                        <ShoppingBagIcon className="h-5 w-5 mr-2" />
                        Add to Cart - ${product.price}
                      </>
                    )}
                  </Button>

                  {/* Features */}
                  <div className="space-y-2 pt-4 border-t">
                    <div className="flex items-center gap-3 text-sm text-gray-600">
                      <TruckIcon className="h-5 w-5" />
                      <span>Free shipping on orders over $100</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm text-gray-600">
                      <ShieldCheckIcon className="h-5 w-5" />
                      <span>Secure payment</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm text-gray-600">
                      <ArrowPathIcon className="h-5 w-5" />
                      <span>30-day return policy</span>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      )}
    </AnimatePresence>
  );
};

export default ProductQuickView;
