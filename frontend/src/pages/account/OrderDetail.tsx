import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useParams, Link } from 'react-router-dom';
import {
  ShoppingBagIcon,
  CalendarIcon,
  TruckIcon,
  CheckCircleIcon,
  XCircleIcon,
  ClockIcon,
  ArrowLeftIcon,
  MapPinIcon,
  CreditCardIcon,
  ArrowPathIcon,
  DocumentTextIcon
} from '@heroicons/react/24/outline';
import { Button } from '../../components/ui/button';
import { toast } from 'react-hot-toast';
import apiService from '../../services/api';

interface OrderItem {
  product: string;
  product_name: string;
  product_sku: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  selected_variant?: string;
}

interface Address {
  first_name: string;
  last_name: string;
  company?: string;
  address_line_1: string;
  address_line_2?: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  phone?: string;
  email?: string;
}

interface Order {
  id: string;
  order_number: string;
  status: string;
  payment_status: string;
  payment_method: string;
  items: OrderItem[];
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
  customer_notes?: string;
  created_at: string;
  updated_at: string;
}

const OrderDetail: React.FC = () => {
  const { orderId } = useParams<{ orderId: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (orderId) {
      fetchOrderDetail();
    }
  }, [orderId]);

  const fetchOrderDetail = async () => {
    try {
      setLoading(true);
      const response = await apiService.get<Order>(`/orders/${orderId}/`);
      setOrder(response);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to load order details');
    } finally {
      setLoading(false);
    }
  };

  const cancelOrder = async () => {
    if (!order) return;
    
    try {
      await apiService.post(`/orders/${orderId}/cancel/`);
      toast.success('Order cancelled successfully');
      fetchOrderDetail(); // Refresh order details
    } catch (err: any) {
      toast.error(err.response?.data?.error || 'Failed to cancel order');
    }
  };

  const getStatusIcon = (status: string) => {
    const icons: Record<string, React.ComponentType<any>> = {
      pending: ClockIcon,
      confirmed: CheckCircleIcon,
      processing: ArrowPathIcon,
      shipped: TruckIcon,
      delivered: CheckCircleIcon,
      cancelled: XCircleIcon,
    };
    return icons[status] || ClockIcon;
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      pending: 'yellow',
      confirmed: 'blue',
      processing: 'purple',
      shipped: 'green',
      delivered: 'green',
      cancelled: 'red',
    };
    return colors[status] || 'gray';
  };

  const canBeCancelled = (order: Order) => {
    return order.status === 'pending' || order.status === 'confirmed';
  };

  const getPaymentStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      pending: 'yellow',
      paid: 'green',
      failed: 'red',
      refunded: 'gray',
    };
    return colors[status] || 'gray';
  };

  const formatAddress = (address: Address) => {
    const parts = [
      `${address.first_name} ${address.last_name}`,
      address.company,
      address.address_line_1,
      address.address_line_2,
      `${address.city}, ${address.state} ${address.postal_code}`,
      address.country,
    ].filter(Boolean);
    
    return parts.join(', ');
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="text-center py-12">
        <h3 className="text-lg font-semibold text-red-600 mb-2">Error</h3>
        <p className="text-gray-600">{error}</p>
        <Link to="/account/orders">
          <Button className="mt-4">Back to Orders</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div className="flex items-center gap-4">
          <Link to="/account/orders">
            <Button variant="outline" size="sm">
              <ArrowLeftIcon className="h-4 w-4 mr-1" />
              Back to Orders
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{order.order_number}</h1>
            <p className="text-gray-600">
              Placed on {new Date(order.created_at).toLocaleDateString()}
            </p>
          </div>
        </div>
        {canBeCancelled(order) && (
          <Button 
            onClick={cancelOrder}
            className="text-red-600 border-red-300 hover:bg-red-50"
          >
            <XCircleIcon className="h-4 w-4 mr-2" />
            Cancel Order
          </Button>
        )}
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-xl shadow-sm border p-6"
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Order Status</h3>
            {React.createElement(getStatusIcon(order.status), { 
              className: `h-6 w-6 text-${getStatusColor(order.status)}-600` 
            })}
          </div>
          <span className={`inline-flex px-3 py-1 text-sm font-medium rounded-full bg-${getStatusColor(order.status)}-100 text-${getStatusColor(order.status)}-800`}>
            {order.status.replace('_', ' ').toUpperCase()}
          </span>
          {order.estimated_delivery && (
            <p className="text-sm text-gray-600 mt-2">
              Est. Delivery: {new Date(order.estimated_delivery).toLocaleDateString()}
            </p>
          )}
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-white rounded-xl shadow-sm border p-6"
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Payment</h3>
            <CreditCardIcon className="h-6 w-6 text-gray-400" />
          </div>
          <span className={`inline-flex px-3 py-1 text-sm font-medium rounded-full bg-${getPaymentStatusColor(order.payment_status)}-100 text-${getPaymentStatusColor(order.payment_status)}-800`}>
            {order.payment_status.toUpperCase()}
          </span>
          <p className="text-sm text-gray-600 mt-2">
            {order.payment_method.replace('_', ' ').toUpperCase()}
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white rounded-xl shadow-sm border p-6"
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Shipping</h3>
            <TruckIcon className="h-6 w-6 text-gray-400" />
          </div>
          {order.tracking_number ? (
            <div>
              <p className="text-sm font-medium text-gray-900">{order.tracking_number}</p>
              <p className="text-sm text-gray-600">{order.carrier}</p>
            </div>
          ) : (
            <p className="text-sm text-gray-600">Not shipped yet</p>
          )}
        </motion.div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Order Items */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          className="lg:col-span-2 space-y-6"
        >
          {/* Items */}
          <div className="bg-white rounded-xl shadow-sm border p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Order Items</h2>
            <div className="space-y-4">
              {order.items.map((item, index) => (
                <div key={index} className="flex justify-between items-center pb-4 border-b last:border-0">
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">{item.product_name}</h3>
                    <p className="text-sm text-gray-600">SKU: {item.product_sku}</p>
                    <p className="text-sm text-gray-600">
                      Quantity: {item.quantity} × ${item.unit_price.toFixed(2)}
                      {item.selected_variant && ` (${item.selected_variant})`}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-medium text-gray-900">
                      ${item.total_price.toFixed(2)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Addresses */}
          <div className="bg-white rounded-xl shadow-sm border p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Shipping Information</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-sm font-medium text-gray-900 mb-2 flex items-center">
                  <MapPinIcon className="h-4 w-4 mr-1" />
                  Shipping Address
                </h3>
                <p className="text-sm text-gray-600 whitespace-pre-line">
                  {formatAddress(order.shipping_address)}
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-900 mb-2 flex items-center">
                  <CreditCardIcon className="h-4 w-4 mr-1" />
                  Billing Address
                </h3>
                <p className="text-sm text-gray-600 whitespace-pre-line">
                  {formatAddress(order.billing_address)}
                </p>
              </div>
            </div>
          </div>

          {/* Notes */}
          {(order.customer_notes || order.shipping_method) && (
            <div className="bg-white rounded-xl shadow-sm border p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Additional Information</h2>
              {order.shipping_method && (
                <div className="mb-3">
                  <h3 className="text-sm font-medium text-gray-900 mb-1">Shipping Method</h3>
                  <p className="text-sm text-gray-600">{order.shipping_method}</p>
                </div>
              )}
              {order.customer_notes && (
                <div>
                  <h3 className="text-sm font-medium text-gray-900 mb-1">Customer Notes</h3>
                  <p className="text-sm text-gray-600">{order.customer_notes}</p>
                </div>
              )}
            </div>
          )}
        </motion.div>

        {/* Order Summary */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.1 }}
          className="space-y-6"
        >
          <div className="bg-white rounded-xl shadow-sm border p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Order Summary</h2>
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Subtotal</span>
                <span>${order.subtotal.toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Tax</span>
                <span>${order.tax_amount.toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Shipping</span>
                <span>
                  {order.shipping_amount === 0 ? 'FREE' : `$${order.shipping_amount.toFixed(2)}`}
                </span>
              </div>
              {order.discount_amount > 0 && (
                <div className="flex justify-between text-sm text-green-600">
                  <span>Discount</span>
                  <span>-${order.discount_amount.toFixed(2)}</span>
                </div>
              )}
              <div className="border-t pt-3">
                <div className="flex justify-between text-lg font-semibold">
                  <span>Total</span>
                  <span>${order.total_amount.toFixed(2)}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="bg-white rounded-xl shadow-sm border p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Actions</h2>
            <div className="space-y-3">
              {order.tracking_number && (
                <Button variant="outline" className="w-full">
                  <TruckIcon className="h-4 w-4 mr-2" />
                  Track Package
                </Button>
              )}
              <Button variant="outline" className="w-full">
                <DocumentTextIcon className="h-4 w-4 mr-2" />
                Download Invoice
              </Button>
              <Link to="/support">
                <Button variant="outline" className="w-full">
                  Get Support
                </Button>
              </Link>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default OrderDetail;
