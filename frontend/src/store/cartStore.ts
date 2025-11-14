import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { Cart, Wishlist } from '../types';
import apiService from '../services/api';

interface CartState {
  cart: Cart | null;
  wishlist: Wishlist | null;
  isLoading: boolean;
  error: string | null;
  
  // Cart actions
  getCart: () => Promise<void>;
  addToCart: (productId: string, quantity?: number, selectedVariant?: string) => Promise<void>;
  updateCartItem: (productId: string, quantity: number, selectedVariant?: string) => Promise<void>;
  removeFromCart: (productId: string, selectedVariant?: string) => Promise<void>;
  clearCart: () => Promise<void>;
  applyCoupon: (couponCode: string) => Promise<void>;
  
  // Wishlist actions
  getWishlist: () => Promise<void>;
  addToWishlist: (productId: string) => Promise<void>;
  removeFromWishlist: (productId: string) => Promise<void>;
  
  // Utility actions
  clearError: () => void;
  setLoading: (loading: boolean) => void;
}

export const useCartStore = create<CartState>()(
  persist(
    (set, get) => ({
      cart: null,
      wishlist: null,
      isLoading: false,
      error: null,

      getCart: async () => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.getCart();
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to load cart',
          });
        }
      },

      addToCart: async (productId: string, quantity = 1, selectedVariant?: string) => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.addToCart(productId, quantity, selectedVariant);
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to add item to cart',
          });
          throw error;
        }
      },

      updateCartItem: async (productId: string, quantity: number, selectedVariant?: string) => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.updateCartItem(productId, quantity, selectedVariant);
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to update cart item',
          });
          throw error;
        }
      },

      removeFromCart: async (productId: string, selectedVariant?: string) => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.removeFromCart(productId, selectedVariant);
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to remove item from cart',
          });
          throw error;
        }
      },

      clearCart: async () => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.clearCart();
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to clear cart',
          });
          throw error;
        }
      },

      applyCoupon: async (couponCode: string) => {
        try {
          set({ isLoading: true, error: null });
          
          const cart = await apiService.applyCoupon(couponCode);
          
          set({
            cart,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to apply coupon',
          });
          throw error;
        }
      },

      getWishlist: async () => {
        try {
          set({ isLoading: true, error: null });
          
          const wishlist = await apiService.getWishlist();
          
          set({
            wishlist,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to load wishlist',
          });
        }
      },

      addToWishlist: async (productId: string) => {
        try {
          set({ isLoading: true, error: null });
          
          await apiService.addToWishlist(productId);
          
          // Refresh wishlist after adding
          const updatedWishlist = await apiService.getWishlist();
          
          set({
            wishlist: updatedWishlist,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to add item to wishlist',
          });
          throw error;
        }
      },

      removeFromWishlist: async (productId: string) => {
        try {
          set({ isLoading: true, error: null });
          
          await apiService.removeFromWishlist(productId);
          
          // Refresh wishlist after removing
          const updatedWishlist = await apiService.getWishlist();
          
          set({
            wishlist: updatedWishlist,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            isLoading: false,
            error: error.response?.data?.message || 'Failed to remove item from wishlist',
          });
          throw error;
        }
      },

      clearError: () => set({ error: null }),
      
      setLoading: (loading: boolean) => set({ isLoading: loading }),
    }),
    {
      name: 'cart-storage',
      partialize: (state) => ({
        cart: state.cart,
        wishlist: state.wishlist,
      }),
    }
  )
);
