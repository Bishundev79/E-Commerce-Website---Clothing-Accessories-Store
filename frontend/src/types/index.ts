// API Response Types
export interface ApiResponse<T> {
  results?: T[];
  count?: number;
  num_pages?: number;
  current_page?: number;
  has_next?: boolean;
  has_previous?: boolean;
}

// User Types
export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  date_of_birth?: string;
  user_type: 'customer' | 'admin' | 'staff';
  is_verified: boolean;
  date_joined: string;
}

export interface UserProfile {
  id: string;
  avatar?: string;
  gender?: 'male' | 'female' | 'other' | 'prefer_not_to_say';
  bio?: string;
  newsletter_subscription: boolean;
  sms_notifications: boolean;
  email_notifications: boolean;
  preferred_categories: string[];
  preferred_brands: string[];
  size_preferences?: string;
  facebook_url?: string;
  instagram_url?: string;
  twitter_url?: string;
  created_at: string;
  updated_at: string;
}

export interface Address {
  id: string;
  address_type: 'home' | 'work' | 'other';
  street_address: string;
  apartment?: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

// Product Types
export interface Category {
  id: string;
  name: string;
  slug: string;
  description?: string;
  image?: string;
  parent_category?: string;
  is_active: boolean;
  sort_order: number;
  meta_title?: string;
  meta_description?: string;
  created_at: string;
  updated_at: string;
}

export interface Brand {
  id: string;
  name: string;
  slug: string;
  description?: string;
  logo?: string;
  website?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProductImage {
  url: string;
  alt_text?: string;
  is_primary: boolean;
  sort_order: number;
}

export interface ProductVariant {
  type: 'size' | 'color' | 'material' | 'style';
  name: string;
  value: string;
  price_adjustment: number;
  stock_quantity: number;
  sku_suffix?: string;
}

export interface Product {
  id: string;
  name: string;
  slug: string;
  description: string;
  short_description?: string;
  price: number;
  compare_price?: number;
  cost_price?: number;
  sku: string;
  barcode?: string;
  weight?: number;
  dimensions?: string;
  stock_quantity: number;
  low_stock_threshold: number;
  track_inventory: boolean;
  allow_backorders: boolean;
  category: string;
  brand?: string;
  tags: string[];
  is_digital: boolean;
  is_featured: boolean;
  requires_shipping: boolean;
  is_taxable: boolean;
  status: 'draft' | 'active' | 'inactive' | 'out_of_stock' | 'discontinued';
  is_active: boolean;
  images: ProductImage[];
  variants: ProductVariant[];
  has_variants: boolean;
  meta_title?: string;
  meta_description?: string;
  view_count: number;
  purchase_count: number;
  created_at: string;
  updated_at: string;
  published_at?: string;
  // Computed fields
  category_details?: Category;
  brand_details?: Brand;
  discount_percentage: number;
  is_in_stock: boolean;
  is_low_stock: boolean;
  total_stock: number;
}

export interface ProductListItem {
  id: string;
  name: string;
  slug: string;
  short_description?: string;
  price: number;
  compare_price?: number;
  is_featured: boolean;
  status: string;
  primary_image?: string;
  discount_percentage: number;
  is_in_stock: boolean;
  category_name?: string;
  brand_name?: string;
  created_at: string;
}

// Cart Types
export interface CartItem {
  product_id: string;
  product: ProductListItem;
  quantity: number;
  selected_variant?: string;
  unit_price: number;
  total_price: number;
  added_at: string;
}

export interface Cart {
  id: string;
  items: CartItem[];
  subtotal: number;
  tax_amount: number;
  shipping_amount: number;
  discount_amount: number;
  total_amount: number;
  applied_coupon?: string;
  item_count: number;
  is_empty: boolean;
  created_at: string;
  updated_at: string;
}

export interface Wishlist {
  id: string;
  products: ProductListItem[];
  product_count: number;
  created_at: string;
  updated_at: string;
}

// Authentication Types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  password_confirm: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
}

export interface AuthResponse {
  message: string;
  user: User;
  tokens: {
    refresh: string;
    access: string;
  };
}

// Filter Types
export interface ProductFilters {
  category?: string;
  brand?: string;
  min_price?: number;
  max_price?: number;
  search?: string;
  featured?: boolean;
  sort?: string;
  order?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}

// Form Types
export interface ContactForm {
  name: string;
  email: string;
  subject: string;
  message: string;
}

export interface NewsletterForm {
  email: string;
}

// UI Types
export interface MenuItem {
  label: string;
  href: string;
  icon?: React.ComponentType<any>;
  children?: MenuItem[];
}

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

export interface NotificationItem {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
}

// Error Types
export interface ApiError {
  message: string;
  errors?: Record<string, string[]>;
  status?: number;
}

// Pagination Types
export interface PaginationInfo {
  count: number;
  num_pages: number;
  current_page: number;
  has_next: boolean;
  has_previous: boolean;
}

// Search Types
export interface SearchResult {
  results: ProductListItem[];
  count: number;
  query: string;
  pagination: PaginationInfo;
}

// Analytics Types (for admin dashboard)
export interface SalesMetrics {
  total_sales: number;
  total_orders: number;
  total_customers: number;
  average_order_value: number;
  growth_rate: number;
}

export interface ChartData {
  name: string;
  value: number;
  date?: string;
}

// Order Types (for future implementation)
export interface OrderItem {
  product: string;
  product_name: string;
  product_sku: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  selected_variant?: string;
}

export interface Order {
  id: string;
  order_number: string;
  user: User;
  items: OrderItem[];
  status: 'pending' | 'confirmed' | 'processing' | 'shipped' | 'delivered' | 'cancelled' | 'refunded';
  payment_status: 'pending' | 'paid' | 'failed' | 'refunded' | 'partially_refunded';
  payment_method: 'stripe' | 'paypal' | 'cash_on_delivery' | 'bank_transfer';
  subtotal: number;
  tax_amount: number;
  shipping_amount: number;
  discount_amount: number;
  total_amount: number;
  shipping_address: Address;
  billing_address: Address;
  shipping_method?: string;
  tracking_number?: string;
  carrier?: string;
  estimated_delivery?: string;
  payment_intent_id?: string;
  paid_at?: string;
  customer_notes?: string;
  admin_notes?: string;
  created_at: string;
  updated_at: string;
  confirmed_at?: string;
  cancelled_at?: string;
  shipped_at?: string;
  delivered_at?: string;
  // Computed methods
  can_be_cancelled: boolean;
  can_be_refunded: boolean;
}

// Order Tracking
export interface OrderTracking {
  order: string;
  tracking_events: Array<{
    status: string;
    changed_by?: string;
    notes?: string;
    changed_at: string;
  }>;
}

// Review
export interface Review {
  id: string;
  product: string;
  user: string;
  order?: string;
  rating: number;
  title?: string;
  content: string;
  is_approved: boolean;
  is_verified_purchase: boolean;
  helpful_count: number;
  images: string[];
  created_at: string;
  updated_at: string;
}

// Coupon
export interface Coupon {
  id: string;
  code: string;
  name: string;
  description?: string;
  discount_type: 'percentage' | 'fixed_amount' | 'free_shipping';
  discount_value: number;
  usage_limit?: number;
  usage_limit_per_user: number;
  used_count: number;
  minimum_amount: number;
  maximum_discount?: number;
  applicable_products: string[];
  applicable_categories: string[];
  is_active: boolean;
  starts_at: string;
  expires_at?: string;
  created_at: string;
  updated_at: string;
}

// Data Transfer Objects
export interface CreateOrderData {
  payment_method: 'stripe' | 'paypal' | 'cash_on_delivery' | 'bank_transfer';
  shipping_address: Address;
  billing_address?: Address;
  items: Array<{
    product_id: string;
    quantity: number;
    selected_variant?: string;
  }>;
  coupon_code?: string;
  customer_notes?: string;
}

export interface CreateReviewData {
  product: string;
  rating: number;
  title?: string;
  content: string;
  order?: string;
}

export interface CouponValidation {
  valid: boolean;
  coupon?: Coupon;
  discount_amount: number;
  message?: string;
  error?: string;
}

// Admin Types
export interface DashboardStats {
  orders: {
    total: number;
    last_30_days: number;
    last_7_days: number;
  };
  revenue: {
    total: number;
    last_30_days: number;
    last_7_days: number;
  };
  customers: {
    total: number;
    last_30_days: number;
  };
  products: {
    total: number;
    active: number;
    low_stock: number;
  };
  order_status_counts: Record<string, number>;
  recent_orders: Array<{
    id: string;
    order_number: string;
    customer: string;
    total: number;
    status: string;
    created_at: string;
  }>;
}

export interface AdminProductFilters {
  search?: string;
  category?: string;
  status?: string;
}

export interface AdminProductsResponse {
  products: Array<{
    id: string;
    name: string;
    sku: string;
    price: number;
    stock_quantity: number;
    status: string;
    is_active: boolean;
    category?: string;
    created_at: string;
  }>;
  pagination: {
    page: number;
    limit: number;
    total: number;
    pages: number;
  };
}

export interface CreateProductData {
  name: string;
  slug: string;
  description: string;
  short_description?: string;
  price: number;
  compare_price?: number;
  sku: string;
  stock_quantity?: number;
  category: string;
  brand?: string;
  tags?: string[];
  track_inventory?: boolean;
  is_active?: boolean;
  status?: string;
}

export interface UpdateProductData {
  name?: string;
  description?: string;
  price?: number;
  compare_price?: number;
  stock_quantity?: number;
  status?: string;
  is_active?: boolean;
}

export interface AdminOrderFilters {
  status?: string;
  search?: string;
}

export interface AdminOrdersResponse {
  orders: Array<{
    id: string;
    order_number: string;
    customer: string;
    email: string;
    total: number;
    status: string;
    payment_status: string;
    created_at: string;
    items_count: number;
  }>;
  pagination: {
    page: number;
    limit: number;
    total: number;
    pages: number;
  };
}

export interface AdminCustomersResponse {
  customers: Array<{
    id: string;
    name: string;
    email: string;
    user_type: string;
    is_verified: boolean;
    date_joined: string;
    last_login?: string;
  }>;
  pagination: {
    page: number;
    limit: number;
    total: number;
    pages: number;
  };
}

export interface AnalyticsOverview {
  sales_data: Array<{
    date: string;
    revenue: number;
    orders: number;
  }>;
  top_products: Array<{
    name: string;
    purchase_count: number;
    revenue: number;
  }>;
  category_performance: Array<{
    category: string;
    product_count: number;
  }>;
}
