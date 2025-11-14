import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  ChartBarIcon,
  ShoppingBagIcon,
  UsersIcon,
  CubeIcon,
  CurrencyDollarIcon,
  ArrowTrendingUpIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { Link } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import apiService from '../../services/api';

interface DashboardStats {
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

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      setLoading(true);
      const response = await apiService.get<DashboardStats>('/admin/dashboard/');
      setStats(response);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to load dashboard');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !stats) {
    return (
      <div className="text-center py-12">
        <h3 className="text-lg font-semibold text-red-600 mb-2">Error</h3>
        <p className="text-gray-600">{error}</p>
        <Button onClick={fetchDashboardStats} className="mt-4">
          Try Again
        </Button>
      </div>
    );
  }

  const statCards = [
    {
      title: 'Total Orders',
      value: stats.orders.total.toLocaleString(),
      change: stats.orders.last_7_days,
      changeLabel: 'this week',
      icon: ShoppingBagIcon,
      color: 'blue',
    },
    {
      title: 'Total Revenue',
      value: `$${stats.revenue.total.toLocaleString()}`,
      change: stats.revenue.last_7_days,
      changeLabel: 'this week',
      icon: CurrencyDollarIcon,
      color: 'green',
    },
    {
      title: 'Total Customers',
      value: stats.customers.total.toLocaleString(),
      change: stats.customers.last_30_days,
      changeLabel: 'this month',
      icon: UsersIcon,
      color: 'purple',
    },
    {
      title: 'Products',
      value: stats.products.total.toLocaleString(),
      change: stats.products.active,
      changeLabel: 'active',
      icon: CubeIcon,
      color: 'orange',
    },
  ];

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

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600">Welcome to your B_Kart admin dashboard</p>
        </div>
        <div className="flex gap-3">
          <Button variant="outline">
            <ChartBarIcon className="h-4 w-4 mr-2" />
            View Reports
          </Button>
          <Button>
            <ArrowTrendingUpIcon className="h-4 w-4 mr-2" />
            Analytics
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat, index) => (
          <motion.div
            key={stat.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-white rounded-xl shadow-sm border p-6"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.title}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                <div className="flex items-center mt-2">
                  <span className="text-sm text-green-600 font-medium">
                    +{stat.change}
                  </span>
                  <span className="text-sm text-gray-500 ml-1">
                    {stat.changeLabel}
                  </span>
                </div>
              </div>
              <div className={`p-3 bg-${stat.color}-100 rounded-lg`}>
                <stat.icon className={`h-6 w-6 text-${stat.color}-600`} />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Low Stock Alert */}
      {stats.products.low_stock > 0 && (
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="bg-yellow-50 border border-yellow-200 rounded-xl p-4"
        >
          <div className="flex items-center">
            <ExclamationTriangleIcon className="h-5 w-5 text-yellow-600 mr-3" />
            <div className="flex-1">
              <h3 className="text-sm font-medium text-yellow-800">
                Low Stock Alert
              </h3>
              <p className="text-sm text-yellow-700">
                {stats.products.low_stock} products are running low on inventory
              </p>
            </div>
            <Link to="/admin/products">
              <Button variant="outline" size="sm" className="text-yellow-700 border-yellow-300">
                Manage Products
              </Button>
            </Link>
          </div>
        </motion.div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Orders */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-xl shadow-sm border p-6"
        >
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Orders</h2>
            <Link to="/admin/orders">
              <Button variant="outline" size="sm">View All</Button>
            </Link>
          </div>
          <div className="space-y-3">
            {stats.recent_orders.map((order) => (
              <div key={order.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{order.order_number}</p>
                  <p className="text-sm text-gray-600">{order.customer}</p>
                </div>
                <div className="text-right">
                  <p className="font-medium text-gray-900">${order.total.toFixed(2)}</p>
                  <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full bg-${getStatusColor(order.status)}-100 text-${getStatusColor(order.status)}-800`}>
                    {order.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Order Status Overview */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-white rounded-xl shadow-sm border p-6"
        >
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Order Status Overview</h2>
          <div className="space-y-3">
            {Object.entries(stats.order_status_counts).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className={`w-3 h-3 rounded-full bg-${getStatusColor(status)}-500 mr-3`}></div>
                  <span className="text-sm font-medium text-gray-700 capitalize">
                    {status.replace('_', ' ')}
                  </span>
                </div>
                <span className="text-sm font-semibold text-gray-900">{count}</span>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="bg-white rounded-xl shadow-sm border p-6"
      >
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Link to="/admin/products">
            <Button variant="outline" className="w-full h-20 flex flex-col">
              <CubeIcon className="h-6 w-6 mb-2" />
              <span>Manage Products</span>
            </Button>
          </Link>
          <Link to="/admin/orders">
            <Button variant="outline" className="w-full h-20 flex flex-col">
              <ShoppingBagIcon className="h-6 w-6 mb-2" />
              <span>View Orders</span>
            </Button>
          </Link>
          <Link to="/admin/customers">
            <Button variant="outline" className="w-full h-20 flex flex-col">
              <UsersIcon className="h-6 w-6 mb-2" />
              <span>Customers</span>
            </Button>
          </Link>
          <Link to="/admin/analytics">
            <Button variant="outline" className="w-full h-20 flex flex-col">
              <ChartBarIcon className="h-6 w-6 mb-2" />
              <span>Analytics</span>
            </Button>
          </Link>
        </div>
      </motion.div>
    </div>
  );
};

export default AdminDashboard;
