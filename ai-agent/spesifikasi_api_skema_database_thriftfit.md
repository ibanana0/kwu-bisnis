# API Contracts & PostgreSQL Database Schema: ThriftFit (PWA RaaS)

**Document Purpose:** Backend & Database Blueprint for AI-Agent Code Generation  
**Database Engine:** PostgreSQL 15+  
**Architecture Pattern:** Layered Architecture (`Routes -> Handlers -> Services -> Repositories`)  

---

## 1. Entity-Relationship Overview (ERD)

```text
[users] 1 --- 1 [user_body_profiles]
[users] 1 --- * [consignments] 1 --- * [items]
[items] 1 --- * [bids]
[items] 1 --- 1 [order_items] * --- 1 [orders]
[users] 1 --- * [wallet_transactions]
[users] 1 --- * [thrift_album_posts] 1 --- * [thrift_album_likes]
[users] 1 --- * [loyalty_point_logs]
```

---

## 2. PostgreSQL Database Schema (DDL)

### 2.1 Users, KYC & AI Body Profiling
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TYPE user_role AS ENUM ('BUYER', 'SELLER', 'ADMIN');
CREATE TYPE kyc_status AS ENUM ('UNVERIFIED', 'PENDING', 'VERIFIED', 'REJECTED');
CREATE TYPE fit_preference AS ENUM ('SLIM', 'REGULAR', 'OVERSIZED');
CREATE TYPE gender_fit AS ENUM ('PRIA', 'WANITA', 'UNISEX');

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    phone_whatsapp VARCHAR(20) UNIQUE NOT NULL,
    role user_role NOT NULL DEFAULT 'BUYER',
    
    -- Seller KYC & Payout Info
    kyc_document_url TEXT,
    kyc_status kyc_status NOT NULL DEFAULT 'UNVERIFIED',
    bank_name VARCHAR(50),
    bank_account_number VARCHAR(50),
    bank_account_holder VARCHAR(120),
    
    -- Balances & Gamification
    wallet_available NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    wallet_escrow NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    loyalty_points INT NOT NULL DEFAULT 0,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_body_profiles (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    gender_preference gender_fit NOT NULL DEFAULT 'UNISEX',
    height_cm INT NOT NULL CHECK (height_cm BETWEEN 120 AND 220),
    weight_kg NUMERIC(5, 2) NOT NULL CHECK (weight_kg BETWEEN 30 AND 200),
    chest_circumference_cm NUMERIC(5, 2) NOT NULL,
    waist_circumference_cm NUMERIC(5, 2) NOT NULL,
    fit_style fit_preference NOT NULL DEFAULT 'REGULAR',
    is_auto_estimated BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 2.2 Consignments & Curated Inventory (RaaS Core)
```sql
CREATE TYPE delivery_method AS ENUM ('DROP_OFF_UNS', 'PICKUP_3PL');
CREATE TYPE consignment_status AS ENUM ('SUBMITTED', 'RECEIVED_AT_HUB', 'IN_CURATION', 'COMPLETED');
CREATE TYPE item_stage AS ENUM (
    'PENDING_CURATION', 
    'REJECTED', 
    'IN_LAUNDRY', 
    'IN_STUDIO', 
    'LISTED_ACTIVE', 
    'BID_LOCKED', 
    'SOLD_ESCROW', 
    'COMPLETED', 
    'EXPIRED_DELISTED', 
    'RETURNED_OR_DONATED'
);
CREATE TYPE item_grade AS ENUM ('MINT', 'VERY_GOOD', 'GOOD');

CREATE TABLE consignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    receipt_code VARCHAR(30) UNIQUE NOT NULL, -- e.g., TF-CNS-20260601-001
    seller_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    estimated_item_count INT NOT NULL CHECK (estimated_item_count > 0),
    category_notes TEXT,
    method delivery_method NOT NULL,
    pickup_address TEXT,
    courier_name VARCHAR(50),
    courier_tracking_no VARCHAR(100),
    status consignment_status NOT NULL DEFAULT 'SUBMITTED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sku_barcode VARCHAR(40) UNIQUE NOT NULL, -- e.g., TF-2026-00842
    consignment_id UUID NOT NULL REFERENCES consignments(id) ON DELETE CASCADE,
    seller_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    
    -- Product Metadata
    title VARCHAR(150) NOT NULL,
    brand VARCHAR(80),
    category VARCHAR(50) NOT NULL, -- TOP, OUTER, BOTTOM, DRESS
    gender_target gender_fit NOT NULL DEFAULT 'UNISEX',
    description TEXT,
    
    -- 10-Point Inspection & Hygiene Certification
    grade item_grade NOT NULL,
    inspection_checklist JSONB NOT NULL, -- Stores 10-point pass/fail flags
    laundry_partner_name VARCHAR(100) DEFAULT 'Mitra Eco-Laundry Jebres UNS',
    sanitized_at TIMESTAMPTZ,
    
    -- Physical Flat-Lay Measurements for AI Fit Profiling
    chest_width_cm NUMERIC(5, 2) NOT NULL,
    length_cm NUMERIC(5, 2) NOT NULL,
    waist_width_cm NUMERIC(5, 2),
    
    -- Media (4-Angle / 360 Studio Photos)
    image_urls JSONB NOT NULL DEFAULT '[]'::jsonb,
    
    -- Pricing & Tiered Commission Rules
    listing_price NUMERIC(12, 2) NOT NULL CHECK (listing_price >= 30000),
    min_bid_price NUMERIC(12, 2) NOT NULL, -- Default 70% of listing_price
    commission_tier INT NOT NULL CHECK (commission_tier IN (1, 2, 3)), -- 1: 70%, 2: 50%, 3: 30%
    
    -- Lifecycle & 90-Day Inventory Turnover
    stage item_stage NOT NULL DEFAULT 'PENDING_CURATION',
    rack_location VARCHAR(30),
    listed_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ, -- listed_at + 90 days
    relist_count INT NOT NULL DEFAULT 0,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_items_stage_expires ON items(stage, expires_at);
CREATE INDEX idx_items_measurements ON items(chest_width_cm, length_cm, gender_target);
```

### 2.3 Interactive Bidding, Orders & Escrow Wallet
```sql
CREATE TYPE bid_status AS ENUM ('PENDING', 'APPROVED', 'REJECTED', 'EXPIRED', 'CONVERTED_TO_ORDER');
CREATE TYPE order_status AS ENUM ('UNPAID', 'PAID_PROCESSING', 'SHIPPED', 'DELIVERED', 'COMPLETED', 'CANCELLED');

CREATE TABLE bids (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    item_id UUID NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    buyer_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    seller_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    offered_price NUMERIC(12, 2) NOT NULL,
    projected_seller_payout NUMERIC(12, 2) NOT NULL,
    status bid_status NOT NULL DEFAULT 'PENDING',
    expires_at TIMESTAMPTZ NOT NULL, -- 24h TTL
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_number VARCHAR(40) UNIQUE NOT NULL,
    buyer_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    subtotal_amount NUMERIC(12, 2) NOT NULL,
    points_redeemed INT NOT NULL DEFAULT 0,
    discount_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    shipping_cost NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    total_paid NUMERIC(12, 2) NOT NULL,
    
    -- Payment Gateway & 3PL Logistics
    payment_gateway_ref VARCHAR(100),
    qris_payload TEXT,
    shipping_address TEXT NOT NULL,
    courier_service VARCHAR(50),
    waybill_number VARCHAR(100),
    status order_status NOT NULL DEFAULT 'UNPAID',
    
    paid_at TIMESTAMPTZ,
    delivered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    item_id UUID UNIQUE NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    bid_id UUID REFERENCES bids(id) ON DELETE SET NULL,
    final_price NUMERIC(12, 2) NOT NULL,
    platform_commission_amount NUMERIC(12, 2) NOT NULL,
    seller_net_payout NUMERIC(12, 2) NOT NULL
);

CREATE TABLE wallet_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reference_id UUID, -- order_item_id or withdrawal_id
    tx_type VARCHAR(30) NOT NULL, -- ESCROW_IN, ESCROW_RELEASE, WITHDRAWAL, RELIST_FEE
    amount NUMERIC(12, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'COMPLETED',
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 2.4 ThriftAlbum Community & Gamification
```sql
CREATE TABLE thrift_album_posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_item_id UUID UNIQUE NOT NULL REFERENCES order_items(id) ON DELETE CASCADE,
    item_id UUID NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    ootd_image_url TEXT NOT NULL,
    caption TEXT NOT NULL,
    likes_count INT NOT NULL DEFAULT 0,
    points_awarded INT NOT NULL DEFAULT 500,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE thrift_album_likes (
    post_id UUID NOT NULL REFERENCES thrift_album_posts(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (post_id, user_id)
);

CREATE TABLE loyalty_point_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    points_delta INT NOT NULL, -- e.g., +500 or -500
    reason VARCHAR(100) NOT NULL, -- THRIFTALBUM_POST, CHECKOUT_REDEEM
    reference_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## 3. API Endpoint to Database Mapping & Contracts

### 3.1 Auth, User & AI Body Profiling

| Endpoint | Tables Touched | Key Operations & Business Logic |
| :--- | :--- | :--- |
| `POST /api/v1/auth/register` | `users` | Inserts new user record with hashed password. |
| `POST /api/v1/auth/login` | `users` | Verifies credentials, returns JWT (`sub`, `role`). |
| `GET /api/v1/users/me` | `users`, `user_body_profiles` | Left-joins profile data, wallet balances, and `loyalty_points`. |
| `PATCH /api/v1/users/me/kyc` | `users` | Updates `kyc_document_url`, bank details, sets `kyc_status = 'PENDING'`. |
| `PUT /api/v1/users/me/body-profile` | `user_body_profiles` | Upserts `height_cm`, `weight_kg`. If `chest_circumference_cm` is null, computes anthropometric estimate and sets `is_auto_estimated = true`. |

### 3.2 Seller Consignment & Inventory Lifecycle

| Endpoint | Tables Touched | Key Operations & Business Logic |
| :--- | :--- | :--- |
| `POST /api/v1/consignments` | `consignments` | Generates `receipt_code`, inserts consignment request (`DROP_OFF_UNS` or `PICKUP_3PL`). |
| `GET /api/v1/consignments` | `consignments`, `items` | Lists consignments with aggregated item counts per `item_stage`. |
| `GET /api/v1/consignments/:id/tracking` | `consignments`, `items` | Returns item-level status timeline (`Diterima Hub -> Kurasi -> Laundry -> Studio -> Live`). |
| `GET /api/v1/seller/items` | `items` | Queries `WHERE seller_id = :uid`, computes remaining days (`expires_at - NOW()`). |
| `POST /api/v1/seller/items/:id/relist-action` | `items`, `wallet_transactions` | Handles Day 85-90 action: extends `expires_at` by 90 days (deducts `Rp 10.000` fee) or sets `RETURNED_OR_DONATED`. |

### 3.3 Catalog & AI Fit Matching

| Endpoint | Tables Touched | Key Operations & Business Logic |
| :--- | :--- | :--- |
| `GET /api/v1/products` | `items`, `user_body_profiles` | Filters `stage = 'LISTED_ACTIVE'`. Computes `fit_score` dynamically by comparing `2 * items.chest_width_cm` against `user_body_profiles.chest_circumference_cm` + `fit_style` tolerance. |
| `GET /api/v1/products/:id` | `items`, `user_body_profiles` | Returns 4-angle `image_urls`, `inspection_checklist`, `sanitized_at`, and personal `fit_score` breakdown. |

### 3.4 Bidding, Checkout & Wallet

| Endpoint | Tables Touched | Key Operations & Business Logic |
| :--- | :--- | :--- |
| `POST /api/v1/products/:id/bids` | `bids`, `items` | Validates `offered_price >= items.min_bid_price` and `stage = 'LISTED_ACTIVE'`. Computes `projected_seller_payout` using tiered commission rules. |
| `GET /api/v1/bids` | `bids`, `items` | Fetches active bids for Buyer or incoming `PENDING` bids for Seller. |
| `PATCH /api/v1/bids/:id/respond` | `bids`, `items` | If `APPROVED`, updates `bids.status = 'APPROVED'` and locks item (`items.stage = 'BID_LOCKED'`) for 24h. |
| `POST /api/v1/orders/checkout` | `orders`, `order_items`, `items`, `users`, `loyalty_point_logs` | Creates `UNPAID` order, deducts `loyalty_points` if redeemed (`1 pt = Rp 10`), generates QRIS payload. |
| `POST /api/v1/webhooks/payment` | `orders`, `order_items`, `items`, `users`, `wallet_transactions` | Marks order `PAID_PROCESSING`, sets `items.stage = 'SOLD_ESCROW'`, credits `users.wallet_escrow` with `seller_net_payout`. |
| `PATCH /api/v1/orders/:id/confirm-delivery` | `orders`, `order_items`, `items`, `users`, `wallet_transactions` | Marks order `COMPLETED`, moves funds from `wallet_escrow` to `wallet_available` (`ESCROW_RELEASE`). |
| `GET /api/v1/wallet` | `users`, `wallet_transactions` | Returns `wallet_available`, `wallet_escrow`, and transaction ledger. |
| `POST /api/v1/wallet/withdraw` | `users`, `wallet_transactions` | Validates `kyc_status = 'VERIFIED'`, deducts `wallet_available`, logs `WITHDRAWAL`. |

### 3.5 ThriftAlbum & Admin Back-Office

| Endpoint | Tables Touched | Key Operations & Business Logic |
| :--- | :--- | :--- |
| `GET /api/v1/thrift-album` | `thrift_album_posts`, `users`, `items` | Paginated social OOTD feed joined with item details. |
| `POST /api/v1/thrift-album` | `thrift_album_posts`, `order_items`, `users`, `loyalty_point_logs` | Verifies `order_item` belongs to user and order is `COMPLETED`. Inserts post and adds `+500` to `users.loyalty_points`. |
| `POST /api/v1/thrift-album/:id/like` | `thrift_album_likes`, `thrift_album_posts` | Toggles like row and increments/decrements `likes_count`. |
| `GET /api/v1/admin/consignments` | `consignments`, `users` | Lists inbound packages for hub scanning. |
| `POST /api/v1/admin/items/curate` | `items`, `consignments` | Inserts curated item, generates `sku_barcode`, auto-assigns `commission_tier` (`1: <50k`, `2: 50k-99k`, `3: >=100k`), sets `expires_at = NOW() + 90 days` when published. |
| `PATCH /api/v1/admin/items/:id/stage` | `items` | Updates operational stage (`IN_LAUNDRY -> IN_STUDIO -> LISTED_ACTIVE`) and triggers WhatsApp webhook payload. |
| `GET /api/v1/admin/inventory/expiring` | `items`, `users` | Queries `WHERE stage = 'LISTED_ACTIVE' AND expires_at <= NOW() + INTERVAL '5 days'` for Day-85 alerts. |