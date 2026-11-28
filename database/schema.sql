-- ============================================================================
-- DIGITAL MARKET — UNIFIED MULTI-ROLE MARKETPLACE SQL SCHEMA
-- Supports Unified User Accounts (Customer, Seller, Delivery Partner, Admin)
-- ============================================================================

PRAGMA foreign_keys = ON;

-- 1. UNIFIED USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    public_uid VARCHAR(20) UNIQUE NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    mobile VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    profile_photo VARCHAR(255) DEFAULT 'default/avatar.png',
    is_verified BOOLEAN DEFAULT 0,
    is_blocked BOOLEAN DEFAULT 0,
    is_admin BOOLEAN DEFAULT 0,
    active_role VARCHAR(30) DEFAULT 'customer',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. USER SAVED ADDRESSES
CREATE TABLE IF NOT EXISTS addresses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    label VARCHAR(50) DEFAULT 'Home',
    recipient_name VARCHAR(120) NOT NULL,
    mobile VARCHAR(20) NOT NULL,
    street_address TEXT NOT NULL,
    city VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    pin_code VARCHAR(15) NOT NULL,
    is_default BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. SELLER PROFILES (Linked 1-to-1 with Unified User)
CREATE TABLE IF NOT EXISTS sellers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    seller_code VARCHAR(20) UNIQUE NOT NULL,
    seller_name VARCHAR(120) NOT NULL,
    shop_name VARCHAR(150) NOT NULL,
    shop_description TEXT,
    contact_number VARCHAR(20) NOT NULL,
    pickup_address TEXT NOT NULL,
    pickup_pin_code VARCHAR(15) NOT NULL,
    business_category VARCHAR(80) NOT NULL,
    bank_account_name VARCHAR(120),
    bank_account_number VARCHAR(50),
    ifsc_code VARCHAR(20),
    upi_id VARCHAR(80),
    document_path VARCHAR(255),
    approval_status VARCHAR(30) DEFAULT 'pending', -- pending | approved | rejected | suspended
    custom_commission_rate FLOAT DEFAULT NULL,
    escrow_balance FLOAT DEFAULT 0.0,
    withdrawable_balance FLOAT DEFAULT 0.0,
    total_earned FLOAT DEFAULT 0.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 4. DELIVERY PARTNER PROFILES (Linked 1-to-1 with Unified User)
CREATE TABLE IF NOT EXISTS delivery_partners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    partner_code VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    vehicle_number VARCHAR(40),
    driving_license_no VARCHAR(60),
    identity_doc_path VARCHAR(255),
    service_pin_codes TEXT NOT NULL,
    bank_details VARCHAR(150),
    upi_id VARCHAR(80),
    approval_status VARCHAR(30) DEFAULT 'pending', -- pending | approved | rejected | suspended
    is_online BOOLEAN DEFAULT 0,
    current_lat FLOAT DEFAULT NULL,
    current_lng FLOAT DEFAULT NULL,
    withdrawable_balance FLOAT DEFAULT 0.0,
    total_earned FLOAT DEFAULT 0.0,
    completed_deliveries INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5. PRODUCT CATEGORIES
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    slug VARCHAR(120) UNIQUE NOT NULL,
    description TEXT,
    icon_path VARCHAR(255) DEFAULT 'categories/default.png',
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 6. PRODUCTS
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_code VARCHAR(25) UNIQUE NOT NULL,
    seller_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(220) UNIQUE NOT NULL,
    description TEXT NOT NULL,
    price FLOAT NOT NULL,
    discount_percent FLOAT DEFAULT 0.0,
    weight_grams INTEGER DEFAULT 0,
    dimensions VARCHAR(80),
    serviceable_pins TEXT DEFAULT 'ALL',
    images_json TEXT DEFAULT '[]',
    approval_status VARCHAR(30) DEFAULT 'approved', -- pending | approved | rejected
    is_active BOOLEAN DEFAULT 1,
    rating_avg FLOAT DEFAULT 0.0,
    review_count INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (seller_id) REFERENCES sellers(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- 7. INVENTORY LEDGER
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER UNIQUE NOT NULL,
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    reserved_quantity INTEGER NOT NULL DEFAULT 0,
    low_stock_threshold INTEGER DEFAULT 5,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- 8. SHOPPING CART ITEMS
CREATE TABLE IF NOT EXISTS cart_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, product_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- 9. ORDERS (Split per Seller after Checkout)
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number VARCHAR(30) UNIQUE NOT NULL,
    checkout_group_id VARCHAR(30) NOT NULL,
    customer_id INTEGER NOT NULL,
    seller_id INTEGER NOT NULL,
    shipping_name VARCHAR(120) NOT NULL,
    shipping_mobile VARCHAR(20) NOT NULL,
    shipping_address TEXT NOT NULL,
    shipping_pin_code VARCHAR(15) NOT NULL,
    subtotal_amount FLOAT NOT NULL,
    discount_amount FLOAT DEFAULT 0.0,
    delivery_charge FLOAT DEFAULT 0.0,
    commission_amount FLOAT DEFAULT 0.0,
    seller_net_amount FLOAT NOT NULL,
    total_payable FLOAT NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    payment_status VARCHAR(30) DEFAULT 'pending', -- pending | paid | refunded
    order_status VARCHAR(40) DEFAULT 'Order Placed',
    delivery_otp VARCHAR(6) NOT NULL,
    cancellation_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES users(id),
    FOREIGN KEY (seller_id) REFERENCES sellers(id)
);

-- 10. ORDER ITEMS
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    unit_price FLOAT NOT NULL,
    quantity INTEGER NOT NULL,
    line_total FLOAT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 11. PAYMENTS
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    payment_uid VARCHAR(35) UNIQUE NOT NULL,
    checkout_group_id VARCHAR(30) NOT NULL,
    user_id INTEGER NOT NULL,
    amount FLOAT NOT NULL,
    method VARCHAR(30) NOT NULL,
    gateway_ref VARCHAR(100),
    status VARCHAR(30) DEFAULT 'success', -- pending | success | failed | refunded
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 12. DELIVERIES & TRACKING
CREATE TABLE IF NOT EXISTS deliveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER UNIQUE NOT NULL,
    delivery_partner_id INTEGER DEFAULT NULL,
    pickup_address TEXT NOT NULL,
    drop_address TEXT NOT NULL,
    drop_pin_code VARCHAR(15) NOT NULL,
    delivery_fee FLOAT NOT NULL,
    assignment_mode VARCHAR(20) DEFAULT 'manual', -- auto | manual
    status VARCHAR(40) DEFAULT 'awaiting_pickup', -- awaiting_pickup | assigned | picked_up | out_for_delivery | delivered
    picked_up_at DATETIME,
    delivered_at DATETIME,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (delivery_partner_id) REFERENCES delivery_partners(id)
);

-- 13. PLATFORM COMMISSION SETTINGS & LOGS
CREATE TABLE IF NOT EXISTS commissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER UNIQUE NOT NULL,
    seller_id INTEGER NOT NULL,
    gross_amount FLOAT NOT NULL,
    commission_rate FLOAT NOT NULL,
    commission_earned FLOAT NOT NULL,
    gateway_fee FLOAT DEFAULT 0.0,
    tax_amount FLOAT DEFAULT 0.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (seller_id) REFERENCES sellers(id)
);

-- 14. CUSTOMER WALLETS
CREATE TABLE IF NOT EXISTS wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    balance FLOAT DEFAULT 0.0,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 15. FINANCIAL TRANSACTIONS LEDGER
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    txn_uid VARCHAR(35) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    role_context VARCHAR(30) NOT NULL, -- customer | seller | delivery | admin
    txn_type VARCHAR(20) NOT NULL,     -- credit | debit
    amount FLOAT NOT NULL,
    description VARCHAR(255) NOT NULL,
    reference_id VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 16. WITHDRAWAL REQUESTS (Sellers & Delivery Partners)
CREATE TABLE IF NOT EXISTS withdrawals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    withdrawal_uid VARCHAR(30) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    role_type VARCHAR(20) NOT NULL, -- seller | delivery
    amount FLOAT NOT NULL,
    payout_details VARCHAR(200) NOT NULL,
