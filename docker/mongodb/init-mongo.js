// MongoDB initialization script
db = db.getSiblingDB('ecommerce_db');

// Create collections with indexes
db.createCollection('users');
db.users.createIndex({ "email": 1 }, { unique: true });
db.users.createIndex({ "user_type": 1 });
db.users.createIndex({ "is_active": 1 });

db.createCollection('categories');
db.categories.createIndex({ "slug": 1 }, { unique: true });
db.categories.createIndex({ "parent_category": 1 });
db.categories.createIndex({ "is_active": 1 });

db.createCollection('brands');
db.brands.createIndex({ "slug": 1 }, { unique: true });
db.brands.createIndex({ "is_active": 1 });

db.createCollection('products');
db.products.createIndex({ "slug": 1 }, { unique: true });
db.products.createIndex({ "sku": 1 }, { unique: true });
db.products.createIndex({ "category": 1 });
db.products.createIndex({ "brand": 1 });
db.products.createIndex({ "status": 1 });
db.products.createIndex({ "is_active": 1 });
db.products.createIndex({ "is_featured": 1 });
db.products.createIndex({ "price": 1 });
db.products.createIndex({ "created_at": -1 });

db.createCollection('carts');
db.carts.createIndex({ "user": 1 });
db.carts.createIndex({ "session_id": 1 });
db.carts.createIndex({ "is_active": 1 });

db.createCollection('orders');
db.orders.createIndex({ "user": 1 });
db.orders.createIndex({ "order_number": 1 }, { unique: true });
db.orders.createIndex({ "status": 1 });
db.orders.createIndex({ "created_at": -1 });

// Insert sample data
db.categories.insertMany([
  {
    _id: ObjectId(),
    name: "Clothing",
    slug: "clothing",
    description: "Fashion clothing for all occasions",
    is_active: true,
    sort_order: 1,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    _id: ObjectId(),
    name: "Accessories",
    slug: "accessories",
    description: "Fashion accessories and jewelry",
    is_active: true,
    sort_order: 2,
    created_at: new Date(),
    updated_at: new Date()
  }
]);

db.brands.insertMany([
  {
    _id: ObjectId(),
    name: "United Colors of Benetton",
    slug: "united-colors-of-benetton",
    description: "Italian fashion brand",
    is_active: true,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    _id: ObjectId(),
    name: "H&M",
    slug: "hm",
    description: "Swedish multinational clothing-retail company",
    is_active: true,
    created_at: new Date(),
    updated_at: new Date()
  }
]);

print('MongoDB initialization completed successfully!');
