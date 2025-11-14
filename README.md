# Professional E-Commerce Platform

A comprehensive, modern e-commerce platform built with Django REST API, MongoDB, and React. Features include advanced product management, user authentication, shopping cart, order processing, admin dashboard, and customer portal.

## 🚀 Features

### Customer Features
- **User Authentication**: Registration, login, email verification, password reset
- **Product Browsing**: Advanced filtering, search, categories, brands
- **Shopping Cart**: Persistent cart, quantity management, coupon codes
- **Wishlist**: Save favorite products
- **Order Management**: Order history, tracking, status updates
- **User Dashboard**: Profile management, addresses, preferences
- **Reviews & Ratings**: Product feedback system

### Admin Features
- **Comprehensive Dashboard**: Analytics, sales reports, user management
- **Product Management**: CRUD operations, inventory tracking, variants
- **Order Management**: Process orders, update status, shipping
- **Customer Management**: User accounts, support, analytics
- **Content Management**: Categories, brands, attributes
- **Discount Management**: Coupons, promotions, pricing

### Technical Features
- **Modern UI/UX**: React with TypeScript, Tailwind CSS, Framer Motion
- **RESTful API**: Django REST Framework with comprehensive endpoints
- **Database**: MongoDB with optimized schemas and indexing
- **Authentication**: JWT-based secure authentication
- **Real-time Updates**: WebSocket integration for live updates
- **Responsive Design**: Mobile-first approach
- **Performance**: Caching, lazy loading, optimization
- **Security**: Input validation, CORS, rate limiting
- **Deployment**: Docker containerization, production-ready

## 🛠 Technology Stack

### Backend
- **Framework**: Django 4.2 + Django REST Framework
- **Database**: MongoDB with MongoEngine ODM
- **Authentication**: JWT with django-rest-framework-simplejwt
- **Caching**: Redis
- **Task Queue**: Celery for background tasks
- **API Documentation**: drf-spectacular (OpenAPI/Swagger)

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS + Shadcn/ui components
- **Animations**: Framer Motion
- **State Management**: Zustand + React Query
- **Routing**: React Router v6
- **Forms**: React Hook Form + Zod validation
- **Icons**: Lucide React
- **Charts**: Recharts for analytics

### DevOps
- **Containerization**: Docker & Docker Compose
- **Web Server**: Nginx (production)
- **Process Manager**: Gunicorn
- **Development**: Hot reload, debugging tools

## 📦 Installation & Setup

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd E-Commerce-Website---Clothing-Accessories-Store-main
   ```

2. **Environment Setup**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your configuration
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/api/docs/
   - MongoDB: localhost:27017
   - Redis: localhost:6379

### Local Development Setup

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env file with your settings
python manage.py runserver
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```

#### Database Setup
```bash
# Start MongoDB (if not using Docker)
mongod --dbpath /path/to/your/db

# Start Redis (if not using Docker)
redis-server
```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

MONGODB_NAME=ecommerce_db
MONGODB_HOST=localhost
MONGODB_PORT=27017

REDIS_URL=redis://localhost:6379/0

EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

CORS_ALLOWED_ORIGINS=http://localhost:3000
```

#### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_ENVIRONMENT=development
```

## 📚 API Documentation

The API is fully documented using OpenAPI/Swagger. Access the interactive documentation at:
- **Swagger UI**: http://localhost:8000/api/docs/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

### Key API Endpoints

#### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - User profile

#### Products
- `GET /api/products/` - List products with filtering
- `GET /api/products/{id}/` - Product details
- `GET /api/products/categories/` - Product categories
- `GET /api/products/brands/` - Product brands

#### Cart & Orders
- `GET /api/cart/` - Get cart details
- `POST /api/cart/add/` - Add item to cart
- `GET /api/orders/` - Order history
- `POST /api/orders/` - Create order

## 🎨 UI/UX Features

### Modern Design System
- **Color Palette**: Professional, accessible color scheme
- **Typography**: Clean, readable font hierarchy
- **Components**: Reusable, consistent UI components
- **Animations**: Smooth, purposeful micro-interactions
- **Responsive**: Mobile-first, adaptive layouts

### User Experience
- **Intuitive Navigation**: Clear information architecture
- **Fast Loading**: Optimized performance and caching
- **Accessibility**: WCAG compliant, keyboard navigation
- **Progressive Enhancement**: Works without JavaScript

## 🔒 Security Features

- **Authentication**: Secure JWT implementation
- **Authorization**: Role-based access control
- **Input Validation**: Comprehensive data validation
- **CORS**: Properly configured cross-origin requests
- **Rate Limiting**: API endpoint protection
- **SQL Injection**: MongoDB prevents SQL injection
- **XSS Protection**: Input sanitization and CSP headers

## 📊 Performance Optimizations

- **Database**: Optimized queries and indexing
- **Caching**: Redis for session and data caching
- **Frontend**: Code splitting, lazy loading
- **Images**: Optimization and responsive images
- **CDN**: Static asset delivery optimization
- **Compression**: Gzip compression for responses

## 🚀 Deployment

### Production Deployment

1. **Update environment variables**
   ```bash
   # Set production values in .env files
   DEBUG=False
   ALLOWED_HOSTS=yourdomain.com
   ```

2. **Build and deploy**
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

3. **SSL Setup**
   ```bash
   # Configure SSL certificates in nginx configuration
   ```

### Scaling Considerations
- **Load Balancing**: Multiple backend instances
- **Database Sharding**: MongoDB horizontal scaling
- **CDN Integration**: Static asset distribution
- **Monitoring**: Application performance monitoring

## 🧪 Testing

```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests
cd frontend
npm test
```

## 📈 Monitoring & Analytics

- **Application Monitoring**: Built-in Django admin
- **Error Tracking**: Sentry integration ready
- **Performance Monitoring**: Database query optimization
- **User Analytics**: Customer behavior tracking
- **Business Metrics**: Sales, conversion, retention

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation
- Review the project structure guide

## 🔄 Updates & Roadmap

### Current Version: 1.0.0
- ✅ Core e-commerce functionality
- ✅ User authentication and management
- ✅ Product catalog and search
- ✅ Shopping cart and checkout
- ✅ Admin dashboard
- ✅ Responsive design

### Upcoming Features
- 🔄 Payment gateway integration (Stripe/PayPal)
- 🔄 Email notifications and marketing
- 🔄 Advanced analytics dashboard
- 🔄 Multi-language support
- 🔄 Mobile app (React Native)
- 🔄 AI-powered recommendations

---

**Built with ❤️ for modern e-commerce needs**

