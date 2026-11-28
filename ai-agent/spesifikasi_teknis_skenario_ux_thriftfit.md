# Product & UX Specification: ThriftFit (PWA Prototype)
**Document Purpose:** Technical & UX Blueprint for AI-Agent Code Generation  
**System Architecture:** Progressive Web App (PWA) - Mobile-First Responsive Design  
**Tech Stack Recommendation:** React / Next.js (Frontend), Tailwind CSS, Node.js / Go (Backend), PostgreSQL (Database)

---

## 1. System Overview & Core Roles
ThriftFit is a **Managed Marketplace / Resale as a Service (RaaS)** platform for standardized, sanitized preloved clothing. The prototype must support a unified authentication system with role-based views (or a quick role-switcher toggle for prototype demonstration purposes):
1. **Buyer (`ROLE_BUYER`):** Browses AI-matched catalog, places bids, checks out, and posts OOTDs to ThriftAlbum.
2. **Seller (`ROLE_SELLER`):** Submits consignment requests, tracks item curation status, approves bids via one-tap, and withdraws commission balance.
3. **Curator / Admin (`ROLE_ADMIN`):** Performs 10-point quality inspection, inputs physical garment measurements, generates barcodes, and manages 90-day inventory lifecycle.

---

## 2. Detailed AI Body & Style Profiling Flow (Logic & UX)

### 2.1 User Onboarding Flow (Buyer)
* **Trigger:** Immediately after registration or via a persistent "Set My Fit Profile" banner on the home catalog.
* **Step 1: Basic Biometrics Input**
  * Gender / Fit Preference: `Pria`, `Wanita`, `Unisex / Oversized`
  * Height ($H$): Slider/Number input in `cm` (Range: $140 - 200\text{ cm}$)
  * Weight ($W$): Slider/Number input in `kg` (Range: $35 - 130\text{ kg}$)
* **Step 2: Optional Precision Measurements (Auto-estimated if skipped)**
  * Chest / Bust Circumference ($C_{user}$ in `cm`)
  * Waist Circumference ($W_{user}$ in `cm`)
  * Fit Style Preference: `Slim Fit` (tolerance $+2\text{ cm}$), `Regular Fit` (tolerance $+5\text{ cm}$), `Oversized` (tolerance $+10\text{ cm}$)

### 2.2 AI Estimation & Matching Algorithm (Rule-Based + Heuristic Logic for MVP)
If the user skips Step 2, the system calculates baseline body dimensions using BMI ($BMI = \frac{W}{(H/100)^2}$) and proportional anthropometric ratios:
* **Estimated Chest ($C_{est}$):**
  * Female: $C_{est} = (0.52 \times H) + (0.35 \times W) - 18$
  * Male: $C_{est} = (0.54 \times H) + (0.38 \times W) - 16$
* **Estimated Waist ($W_{est}$):**
  * Female: $W_{est} = (0.38 \times H) + (0.42 \times W) - 22$
  * Male: $W_{est} = (0.42 \times H) + (0.45 \times W) - 20$

### 2.3 Garment Fit Score Calculation ($FitScore$)
Every garment in the database has physical flat-lay measurements inputted by the Curator: `garment_chest_width` ($G_{chest}$, doubled for circumference: $2 \times G_{chest}$), `garment_length` ($G_{len}$), and `garment_waist` ($2 \times G_{waist}$).
* **Ease Allowance ($E$):** Difference between garment circumference and user body circumference:
  $$E_{chest} = (2 \times G_{chest}) - C_{user}$$
* **Match Classification:**
  * **95% - 100% Match (Perfect Fit):** $E_{chest}$ falls within user's preferred fit tolerance ($\pm 2\text{ cm}$). Badge: `🟢 98% Pas di Badanmu`.
  * **80% - 94% Match (Good Fit / Slightly Loose):** $E_{chest}$ is $+3\text{ cm}$ to $+8\text{ cm}$ above preference. Badge: `🟡 88% Agak Longgar (Nyaman)`.
  * **< 80% Match (Not Recommended):** Hidden when "AI Fit Filter" toggle is `ON`.

---

## 3. UI/UX Dashboard Specifications

### 3.1 Buyer Interface (`/explore`)
* **Top Bar:** Search bar, AI Fit Filter Toggle (`[ON] Hanya Ukuran Pas`), Notification Bell, Cart.
* **Catalog Card Component:**
  * High-res studio thumbnail (1:1 or 4:5 aspect ratio).
  * **Top-Left Badge:** AI Match Score (`96% Fit`).
  * **Top-Right Badge:** Hygiene & Condition Grade (`MINT • Steril Uap`).
  * **Body:** Brand/Item Name, Price (`Rp 85.000`), and **Biddable Tag** (`Bisa Tawar`).
* **Product Detail Page (`/product/:id`):**
  * Interactive 4-Angle / 360-degree image carousel.
  * **Digital Hygiene Certificate Card:** Displays laundry partner verification, steam sterilization timestamp, and 10-point inspection checklist summary.
  * **Size Comparison Visualizer:** Visual bar comparing User's Chest/Length vs. Garment's Chest/Length in `cm`.
  * **Dual Action Sticky Footer:**
    * Secondary CTA: `Ajukan Penawaran (Bid)` -> Opens bottom sheet modal with quick bid chips (`-10%`, `-15%`, `-20%` or custom input; minimum bid floor is 70% of listing price).
    * Primary CTA: `Beli Langsung`.

### 3.2 Seller Dashboard (`/seller/dashboard`)
* **Header Summary Card (Wallet & Impact):**
  * **Saldo Aktif (Withdrawable Balance):** `Rp 145.000` + `[Tarik Dana / Cash Out]` CTA button.
  * **Estimasi Saldo Tertahan (Pending Escrow):** `Rp 85.000`.
  * **Circular Impact Tracker:** Gamified eco-metric (e.g., *"Kamu telah menyelamatkan 4.2 kg limbah tekstil & 18.5 kg emisi $CO_2$"*).
* **Actionable Alerts (Incoming Bids):**
  * Card highlighting buyer offers with countdown timer (24h expiry).
  * Displays: Item thumbnail, Original Price (`Rp 85.000`), Bid Price (`Rp 70.000`), **Net Seller Payout Calculation** (`Tier 2 - 50%: Rp 35.000`), and `[Terima Tawaran]` (One-tap approve) / `[Tolak]` buttons.
* **Consignment Pipeline Tracker (Tabs):**
  * `Semua` | `Menunggu Pengiriman` | `Proses Kurasi & Laundry` | `Tayang di Katalog` | `Terjual` | `Hampir Kedaluwarsa (>80 Hari)`.
  * Each item displays a step-by-step progress stepper: `1. Diterima Hub -> 2. Cek 10 Titik -> 3. Cuci Higienis -> 4. Foto Studio -> 5. Live`.
* **Consignment Submission Modal (`/seller/submit`):**
  * Input: Estimated item count (e.g., `5 potong`), Category tags (`Atasan, Outer, Celana`), Delivery method (`Drop-off Hub UNS Kentingan` vs `Pick-up Kurir J&T/SiCepat/Paxel`), Pickup address & schedule. Generates digital consignment receipt & QR code.

### 3.3 Curator & Admin Back-Office (`/admin/curation`)
* **Inbound Queue:** List of incoming seller consignment packages scanned via QR/Receipt ID.
* **10-Point Inspection & Grading Form (Per Garment):**
  * Generate Unique SKU & Barcode ID (e.g., `TF-2026-00842`) + `[Print Thermal Barcode]` button.
  * **10-Point Checklist (Pass/Fail Toggles):** `1. Kerah`, `2. Ketiak`, `3. Kancing/Resleting`, `4. Jahitan Utama`, `5. Noda Depan`, `6. Noda Belakang`, `7. Lubang/Sobek`, `8. Pemudaran Warna`, `9. Karet/Elastisitas`, `10. Label Merek`.
  * **Auto-Grade Assignment:** `Mint` (10/10 pass, like new), `Very Good` (9-10/10, minor wear), `Good` (8/10, visible wear, no structural damage), `Reject` (<8/10, returned/donated).
  * **Physical Measurement Input (Critical for AI Profiling):**
    * `Lebar Dada / Chest Width (cm)`
    * `Panjang Baju / Length (cm)`
    * `Lingkar Pinggang / Waist (cm)` (for bottoms)
  * **Pricing & Tier Commission Simulator:** Admin inputs suggested listing price -> System automatically previews Tier split:
    * Tier 1 (`Rp 30k - 49k`): `70% ThriftFit / 30% Seller`
    * Tier 2 (`Rp 50k - 99k`): `50% ThriftFit / 50% Seller`
    * Tier 3 (`Rp 100k+`): `30% ThriftFit / 70% Seller`
* **90-Day Inventory Lifecycle Monitor:**
  * Flags items reaching Day 85 (`Aging Stock`). Triggers automated WhatsApp notification webhook offering Seller 3 options: `Perpanjang 90 Hari (Rp 10.000)`, `Tarik Barang`, or `Donasikan`.

### 3.4 ThriftAlbum Community & Loyalty (`/community`)
* **OOTD Feed:** Masonry grid of buyer-submitted outfit photos linked directly to purchased garment SKUs.
* **Post OOTD Flow:** Accessible from `Pesanan Selesai` -> Upload photo + caption -> Auto-credits `+500 Loyalty Points` (1 Point = Rp 10 discount value, i.e., Rp 5.000 voucher).

---

## 4. End-to-End State Transitions & Edge Cases

### 4.1 Item Lifecycle State Machine
```text
[SUBMITTED_BY_SELLER] 
   --> (Arrives at Hub) --> [IN_CURATION]
   --> (Fails 10-Point QC) --> [REJECTED_RETURN_OR_DONATE]
   --> (Passes QC -> Laundry -> Studio) --> [LISTED_ACTIVE] (Starts 90-day timer)
   --> (Buyer Bids) --> [BID_PENDING_SELLER_APPROVAL] (24h TTL)
   --> (Buyer Pays via QRIS/PG) --> [SOLD_ESCROW]
   --> (Buyer Confirms Delivery) --> [COMPLETED_PAYOUT_RELEASED]
   --> (If Unsold at Day 90) --> [EXPIRED_DELISTED]
```

### 4.2 Critical Business Rules for AI-Agent Implementation
1. **Concurrency Lock on Bidding:** If a buyer triggers `Beli Langsung` (Instant Buy) while a bid is pending, Instant Buy takes precedence and auto-cancels pending bids.
2. **Commission Calculation Integrity:** Commission tier is calculated based on the **final agreed transaction price** (whether Instant Buy price or Accepted Bid price), not the initial listing price.
3. **Notification Triggers (Mocked WhatsApp Webhook):** Log automated payload triggers for: `Consignment Received`, `Item Live on Catalog`, `New Bid Received`, `Bid Approved (Pay Now)`, `Day-85 Expiry Warning`.