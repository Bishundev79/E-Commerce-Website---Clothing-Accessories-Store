import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { 
  User, 
  Product, 
  ProductListItem, 
  Category, 
  Brand, 
  Cart, 
  Wishlist,
  LoginCredentials,
  RegisterData,
  AuthResponse,
  ProductFilters,
  ApiResponse,
  Address,
  UserProfile,
  Order,
  OrderItem,
  OrderTracking,
  Review,
  CreateOrderData,
  CreateReviewData,
  CouponValidation,
  DashboardStats,
  AdminProductFilters,
  AdminProductsResponse,
  CreateProductData,
  UpdateProductData,
  AdminOrderFilters,
  AdminOrdersResponse,
  AdminCustomersResponse,
  AnalyticsOverview
} from '../types';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8003/api',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor to handle token refresh
    this.api.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const refreshToken = localStorage.getItem('refresh_token');
            if (refreshToken) {
              const response = await this.api.post('/auth/token/refresh/', {
                refresh: refreshToken,
              });
              
              const { access } = response.data;
              localStorage.setItem('access_token', access);
              
              return this.api(originalRequest);
            }
          } catch (refreshError) {
            // Refresh failed, redirect to login
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            window.location.href = '/login';
          }
        }

        return Promise.reject(error);
      }
    );
  }

  // Authentication
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await this.api.post('/auth/login/', credentials);
    const { tokens } = response.data;
    
    localStorage.setItem('access_token', tokens.access);
    localStorage.setItem('refresh_token', tokens.refresh);
    
    return response.data;
  }

  async register(data: RegisterData): Promise<AuthResponse> {
    const response = await this.api.post('/auth/register/', data);
    const { tokens } = response.data;
    
    localStorage.setItem('access_token', tokens.access);
    localStorage.setItem('refresh_token', tokens.refresh);
    
    return response.data;
  }

  async logout(): Promise<void> {
    const refreshToken = localStorage.getItem('refresh_token');
    if (refreshToken) {
      await this.api.post('/auth/logout/', { refresh_token: refreshToken });
    }
    
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get('/auth/profile/');
    return response.data;
  }

  async updateProfile(data: Partial<User>): Promise<User> {
    const response = await this.api.put('/auth/profile/', data);
    return response.data;
  }

  async getUserProfile(): Promise<UserProfile> {
    const response = await this.api.get('/auth/profile/details/');
    return response.data;
  }

  async updateUserProfile(data: Partial<UserProfile>): Promise<UserProfile> {
    const response = await this.api.put('/auth/profile/details/', data);
    return response.data;
  }

  async getAddresses(): Promise<Address[]> {
    const response = await this.api.get('/auth/addresses/');
    return response.data;
  }

  async createAddress(data: Omit<Address, 'id' | 'created_at' | 'updated_at'>): Promise<Address> {
    const response = await this.api.post('/auth/addresses/', data);
    return response.data;
  }

  async updateAddress(id: string, data: Partial<Address>): Promise<Address> {
    const response = await this.api.put(`/auth/addresses/${id}/`, data);
    return response.data;
  }

  async deleteAddress(id: string): Promise<void> {
    await this.api.delete(`/auth/addresses/${id}/`);
  }

  async forgotPassword(email: string): Promise<{ message: string }> {
    const response = await this.api.post('/auth/forgot-password/', { email });
    return response.data;
  }

  async resetPassword(token: string, newPassword: string): Promise<{ message: string }> {
    const response = await this.api.post('/auth/reset-password/', {
      token,
      new_password: newPassword,
    });
    return response.data;
  }

  async verifyEmail(token: string): Promise<{ message: string }> {
    const response = await this.api.post('/auth/verify-email/', { token });
    return response.data;
  }

  // Products
  async getProducts(filters?: ProductFilters): Promise<ApiResponse<ProductListItem>> {
    const params = new URLSearchParams();
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value.toString());
        }
      });
    }

    const response = await this.api.get(`/products/?${params.toString()}`);
    return response.data;
  }

  async getProduct(id: string): Promise<Product> {
    const response = await this.api.get(`/products/${id}/`);
    return response.data;
  }

  async getProductBySlug(slug: string): Promise<Product> {
    const response = await this.api.get(`/products/slug/${slug}/`);
    return response.data;
  }

  async getFeaturedProducts(limit = 10): Promise<ProductListItem[]> {
    const response = await this.api.get(`/products/featured/?limit=${limit}`);
    return response.data;
  }

  async getRelatedProducts(productId: string, limit = 8): Promise<ProductListItem[]> {
    const response = await this.api.get(`/products/${productId}/related/?limit=${limit}`);
    return response.data;
  }

  async searchProducts(query: string, filters?: ProductFilters): Promise<ApiResponse<ProductListItem>> {
    const params = new URLSearchParams({ q: query });
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value.toString());
        }
      });
    }

    const response = await this.api.get(`/products/search/?${params.toString()}`);
    return response.data;
  }

  // Categories
  async getCategories(parentId?: string): Promise<Category[]> {
    const params = parentId ? `?parent=${parentId}` : '';
    const response = await this.api.get(`/products/categories/${params}`);
    return response.data;
  }

  async getCategory(id: string): Promise<Category> {
    const response = await this.api.get(`/products/categories/${id}/`);
    return response.data;
  }

  // Brands
  async getBrands(): Promise<Brand[]> {
    const response = await this.api.get('/products/brands/');
    return response.data;
  }

  async getBrand(id: string): Promise<Brand> {
    const response = await this.api.get(`/products/brands/${id}/`);
    return response.data;
  }

  // Cart
  async getCart(): Promise<Cart> {
    const response = await this.api.get('/cart/');
    return response.data;
  }

  async addToCart(productId: string, quantity = 1, selectedVariant?: string): Promise<Cart> {
    const response = await this.api.post('/cart/add/', {
      product_id: productId,
      quantity,
      selected_variant: selectedVariant,
    });
    return response.data;
  }

  async updateCartItem(productId: string, quantity: number, selectedVariant?: string): Promise<Cart> {
    const response = await this.api.put(`/cart/update/${productId}/`, {
      quantity,
      selected_variant: selectedVariant,
    });
    return response.data;
  }

  async removeFromCart(productId: string, selectedVariant?: string): Promise<Cart> {
    const params = selectedVariant ? `?selected_variant=${selectedVariant}` : '';
    const response = await this.api.delete(`/cart/remove/${productId}/${params}`);
    return response.data;
  }

  async clearCart(): Promise<Cart> {
    const response = await this.api.delete('/cart/clear/');
    return response.data;
  }

  async applyCoupon(couponCode: string): Promise<Cart> {
    const response = await this.api.post('/cart/apply-coupon/', {
      coupon_code: couponCode,
    });
    return response.data;
  }

  // Utility methods
  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  }

  // Orders
  async getOrderHistory(): Promise<Order[]> {
    const response = await this.api.get('/orders/history/');
    return response.data;
  }

  async getOrderDetail(orderId: string): Promise<Order> {
    const response = await this.api.get(`/orders/${orderId}/`);
    return response.data;
  }

  async createOrder(orderData: CreateOrderData): Promise<Order> {
    const response = await this.api.post('/orders/create/', orderData);
    return response.data;
  }

  async cancelOrder(orderId: string): Promise<void> {
    await this.api.post(`/orders/${orderId}/cancel/`);
  }

  async trackOrder(orderId: string): Promise<OrderTracking> {
    const response = await this.api.get(`/orders/${orderId}/track/`);
    return response.data;
  }

  // Reviews
  async getProductReviews(productId: string): Promise<Review[]> {
    const response = await this.api.get(`/orders/reviews/product/${productId}/`);
    return response.data;
  }

  async createReview(reviewData: CreateReviewData): Promise<Review> {
    const response = await this.api.post('/orders/reviews/create/', reviewData);
    return response.data;
  }

  // Coupons
  async validateCoupon(code: string, cartTotal: number): Promise<CouponValidation> {
    const response = await this.api.post('/orders/coupons/validate/', {
      code,
      cart_total: cartTotal,
    });
    return response.data;
  }

  // Wishlist
  async getWishlist(): Promise<Wishlist> {
    const response = await this.api.get('/orders/wishlist/');
    return response.data;
  }

  async addToWishlist(productId: string): Promise<void> {
    await this.api.post('/orders/wishlist/add/', { product: productId });
  }

  async removeFromWishlist(productId: string): Promise<void> {
    await this.api.delete(`/orders/wishlist/remove/${productId}/`);
  }

  // Admin endpoints
  async getDashboardStats(): Promise<DashboardStats> {
    const response = await this.api.get('/admin/dashboard/');
    return response.data;
  }

  async getAdminProducts(page = 1, limit = 20, filters?: AdminProductFilters): Promise<AdminProductsResponse> {
    const params = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value.toString());
        }
      });
    }

    const response = await this.api.get(`/admin/products/?${params.toString()}`);
    return response.data;
  }

  async createAdminProduct(productData: CreateProductData): Promise<Product> {
    const response = await this.api.post('/admin/products/create/', productData);
    return response.data;
  }

  async updateAdminProduct(productId: string, productData: UpdateProductData): Promise<Product> {
    const response = await this.api.put(`/admin/products/${productId}/update/`, productData);
    return response.data;
  }

  async deleteAdminProduct(productId: string): Promise<void> {
    await this.api.delete(`/admin/products/${productId}/delete/`);
  }

  async getAdminOrders(page = 1, limit = 20, filters?: AdminOrderFilters): Promise<AdminOrdersResponse> {
    const params = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value.toString());
        }
      });
    }

    const response = await this.api.get(`/admin/orders/?${params.toString()}`);
    return response.data;
  }

  async getAdminCustomers(page = 1, limit = 20, search?: string): Promise<AdminCustomersResponse> {
    const params = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
    if (search) {
      params.append('search', search);
    }

    const response = await this.api.get(`/admin/customers/?${params.toString()}`);
    return response.data;
  }

  async getAnalyticsOverview(days = 30): Promise<AnalyticsOverview> {
    const response = await this.api.get(`/admin/analytics/?days=${days}`);
    return response.data;
  }

  async updateOrderStatus(orderId: string, status: string, notes?: string): Promise<Order> {
    const response = await this.api.put(`/admin/orders/${orderId}/status/`, {
      status,
      notes,
    });
    return response.data;
  }

  getAuthToken(): string | null {
    return localStorage.getItem('access_token');
  }

  // Generic API method for custom requests
  async request<T>(method: 'GET' | 'POST' | 'PUT' | 'DELETE', url: string, data?: any): Promise<T> {
    const response: AxiosResponse<T> = await this.api.request({
      method,
      url,
      data,
    });
    return response.data;
  }

  // Generic HTTP methods
  async get<T>(url: string, params?: any): Promise<T> {
    const response: AxiosResponse<T> = await this.api.get(url, { params });
    return response.data;
  }

  async post<T>(url: string, data?: any): Promise<T> {
    const response: AxiosResponse<T> = await this.api.post(url, data);
    return response.data;
  }

  async put<T>(url: string, data?: any): Promise<T> {
    const response: AxiosResponse<T> = await this.api.put(url, data);
    return response.data;
  }

  async delete<T>(url: string): Promise<T> {
    const response: AxiosResponse<T> = await this.api.delete(url);
    return response.data;
  }
}

export const apiService = new ApiService();
export default apiService;
