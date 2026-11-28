# Frontend UI Architecture & Component Specification: ThriftFit (PWA)
**Document Purpose:** Frontend Blueprint for AI-Agent Code Generation  
**Framework & Styling:** React / Next.js (App Router), Tailwind CSS, Lucide Icons  
**Design Philosophy:** Mobile-First PWA, Clean Circular-Fashion Aesthetic, Role-Based Adaptive UI  
**Color Tokens:**
* Primary Brand: `#006AFF` (Electric Blue - Trust & Tech)
* Surface / Background: `#F8FAFC` (Slate 50) & `#FFFFFF` (Pure White)
* Semantic Fit/Mint: `#10B981` (Emerald 500 - Verified Hygiene & Perfect Fit)
* Semantic Warning/Bid: `#F59E0B` (Amber 500 - Good Fit & Bidding Alerts)
* Semantic Danger/Reject: `#EF4444` (Red 500 - Expiry Warning / Reject)

---

## 1. Reusable Component Library Specifications

AI-Agent MUST implement these modular components inside `/src/components/ui/` and `/src/components/domain/` before assembling pages.

### 1.1 Layout & Navigation Components
1. **`AppShell`**
   * **Props:** `currentRole: 'BUYER' | 'SELLER' | 'ADMIN'`, `activeRoute: string`, `unreadNotifCount: number`, `children: ReactNode`
   * **UI Anatomy:**
     * *Top Sticky Header:* Brand Logo (`ThriftFit`), Quick Search Bar (Buyer only), **Demo Role Switcher Pill** (`[Pembeli | Penjual | Kurator]` for prototype testing), and Notification Bell.
     * *Bottom Navigation Bar (Mobile `< 768px`):* Dynamic 4-tab bar adapting to `currentRole`:
       * `BUYER`: `Explore` (`/explore`), `ThriftAlbum` (`/community`), `Tawaran & Pesanan` (`/orders`), `Profil Fit` (`/profile`).
       * `SELLER`: `Dashboard` (`/seller/dashboard`), `Titip Jual +` (`/seller/submit`), `Inventori` (`/seller/items`), `Dompet` (`/seller/wallet`).
       * `ADMIN`: `Antrean Hub` (`/admin/curation`), `Stok H-85` (`/admin/expiring`), `Logistik` (`/admin/orders`).

2. **`RoleGuardWrapper`**
   * **Props:** `allowedRoles: UserRole[]`, `requireKyc?: boolean`, `children: ReactNode`
   * **Behavior:** Checks JWT session state (`GET /api/v1/users/me`). Redirects unauthorized roles to their default home route. If `requireKyc === true` and `user.kyc_status !== 'VERIFIED'`, renders an inline KYC verification blocker banner.

### 1.2 Domain Badges & Data Visualizers
3. **`FitScoreBadge`**
   * **Props:** `score: number` (0–100), `fitLabel: string`, `size?: 'sm' | 'md'`
   * **Visual Logic:**
     * `score >= 95`: Emerald pill (`bg-emerald-50 text-emerald-700 border-emerald-200`) $\rightarrow$ `🟢 {score}% Pas di Badanmu`
     * `score >= 80 && score < 95`: Amber pill (`bg-amber-50 text-amber-700 border-amber-200`) $\rightarrow$ `🟡 {score}% Agak Longgar`
     * `score === null`: Neutral slate pill $\rightarrow$ `📏 Isi Profil Ukuran`

4. **`HygieneGradeBadge`**
   * **Props:** `grade: 'MINT' | 'VERY_GOOD' | 'GOOD'`, `isSanitized: boolean`
   * **Visual Logic:** Displays grade tier alongside a verified steam-sterilization shield icon (`🛡️ {grade} • Steril Uap`).

5. **`SizeComparisonBar`**
   * **Props:** `userChestCm: number`, `garmentChestCm: number` (already doubled $2 \times G_{chest}$), `userWaistCm?: number`, `garmentWaistCm?: number`, `fitPreference: 'SLIM' | 'REGULAR' | 'OVERSIZED'`
   * **UI Anatomy:** Dual horizontal progress bar comparing user body measurement vs. garment flat-lay circumference in `cm`, highlighting the **Ease Allowance** difference (e.g., `+4 cm kelonggaran nyaman`).

6. **`OperationalStepper`**
   * **Props:** `currentStage: ItemStage`
   * **UI Anatomy:** 5-node connected stepper showing real-time RaaS progress:
     1. `Diterima Hub` (`RECEIVED_AT_HUB`)
     2. `Kurasi 10 Titik` (`IN_CURATION`)
     3. `Cuci Eco-Laundry` (`IN_LAUNDRY`)
     4. `Foto Studio` (`IN_STUDIO`)
     5. `Tayang Katalog` (`LISTED_ACTIVE`)

7. **`CountdownTimer`**
   * **Props:** `targetIsoDate: string`, `variant: 'BID_24H' | 'EXPIRY_90D'`, `onExpire?: () => void`
   * **Behavior:** Live ticking `HH:MM:SS` (for 24h bids) or `DD Hari Tersisa` (for 90-day listing lifespan). Turns red when `< 2 hours` or `< 5 days`.

### 1.3 Interactive Domain Cards
8. **`ProductCatalogCard`**
   * **Props:** `item: ItemDTO`, `onSelect: (id: string) => void`
   * **UI Anatomy:** Aspect-ratio `4:5` image container with `FitScoreBadge` (top-left) and `HygieneGradeBadge` (top-right). Below image: Brand tag, 2-line truncated title, Price in IDR (`Rp 85.000`), and subtle pill `Bisa Tawar` if `stage === 'LISTED_ACTIVE'`.

9. **`BidActionCard`**
   * **Props:** `bid: BidDTO`, `onRespond: (bidId: string, action: 'APPROVED' | 'REJECTED') => Promise<void>`
   * **UI Anatomy:** Card displaying garment thumbnail, Buyer's offered price vs. Listing price, highlighted green box showing **Net Seller Payout** (`Estimasi Bersih Masuk Dompet: Rp 35.000 [Tier 2 - 50%]`), `CountdownTimer`, and dual action buttons (`[Tolak]` & `[Terima Tawaran]`).

10. **`WalletSummaryCard`**
    * **Props:** `availableBalance: number`, `escrowBalance: number`, `kycStatus: KycStatus`, `onWithdrawClick: () => void`
    * **UI Anatomy:** Gradient card displaying `Saldo Siap Tarik` (`wallet_available`), `Saldo Tertahan Escrow` (`wallet_escrow`), circular eco-impact counter (kg textile saved), and primary `[Tarik Dana]` button.

11. **`OOTDPostCard`**
    * **Props:** `post: ThriftAlbumPostDTO`, `onToggleLike: (postId: string) => Promise<void>`, `onProductClick: (itemId: string) => void`
    * **UI Anatomy:** Masonry social card with user avatar, OOTD photo, caption, interactive heart counter, and clickable bottom chip linking to the purchased garment SKU (`Beli Gaya Serupa • {item.title}`).

### 1.4 Modals, Bottom Sheets & Complex Forms
12. **`BodyProfileWizardModal`**
    * **Props:** `isOpen: boolean`, `initialData?: BodyProfileDTO`, `onClose: () => void`, `onSaved: (profile: BodyProfileDTO) => void`
    * **UI Anatomy:** 2-step interactive modal. Step 1: Gender radio pills, Height slider (`140-200 cm`), Weight slider (`35-130 kg`). Step 2: Fit preference selector (`Slim`, `Regular`, `Oversized`) + optional Chest/Waist numeric inputs (displays auto-estimated values if left blank).

13. **`BidBottomSheet`**
    * **Props:** `isOpen: boolean`, `item: ItemDetailDTO`, `onClose: () => void`, `onBidSuccess: (bid: BidDTO) => void`
    * **UI Anatomy:** Slide-up sheet showing listing price, quick discount chips (`-10%`, `-15%`, `-20%`), custom numeric input with real-time validation (`offered_price >= item.min_bid_price`), and submit button.

14. **`InspectionChecklistForm`**
    * **Props:** `consignmentId: string`, `onSuccess: (createdItem: ItemDTO) => void`
    * **UI Anatomy:** Curator back-office form with 10 pass/fail toggle switches (`Kerah`, `Ketiak`, `Kancing/Resleting`, `Jahitan`, `Noda Depan`, `Noda Belakang`, `Sobek`, `Warna`, `Elastisitas`, `Label`), auto-calculated `Grade` badge, flat-lay `cm` measurement inputs, 4-photo uploader, price input with live **Commission Tier Preview**, and SKU Barcode generator.

15. **`QRISPaymentModal`**
    * **Props:** `order: OrderDTO`, `onClose: () => void`, `onSimulatePaymentSuccess: (orderId: string) => void`
    * **UI Anatomy:** Displays QRIS matrix rendered from `order.qris_payload`, total amount after loyalty points deduction, 15-minute payment countdown, and a `[Simulasi Bayar Sukses]` button for prototype testing.

---

## 2. Role & Page Matrix (Complete UX-to-API Blueprint)

### MATRIX A: `role = BUYER` (Pembeli — Persona: "Sara")

#### A1. `role = BUYER` | `page = Home / Explore Catalog` (`/explore`)
* **UI Layout & State:**
  * Persistent top banner if `user_body_profiles` is null: `"Lengkapi Profil Tubuh AI agar anti salah ukuran!"` (triggers `BodyProfileWizardModal`).
  * Filter bar with Category chips (`Semua`, `Atasan`, `Outer`, `Bawahan`), Grade filter (`Mint`, `Very Good`), and prominent **AI Fit Toggle Switch** (`[ON] Hanya Ukuran Pas`).
  * 2-column responsive grid rendering `ProductCatalogCard`.
* **User Interactions & API Triggers:**
  * *Page Mount / Filter Change:* Calls `GET /api/v1/products?ai_fit={bool}&category={cat}&grade={grade}` to fetch matched items sorted by `fit_score DESC`.
  * *Save AI Body Profile:* Submitting `BodyProfileWizardModal` calls `PUT /api/v1/users/me/body-profile`, then automatically refetches `GET /api/v1/products` to update all `FitScoreBadge` values.

#### A2. `role = BUYER` | `page = Product Detail` (`/product/:id`)
* **UI Layout & State:**
  * Swipeable 4-angle / 360° studio photo carousel.
  * Header with Title, Brand, Price, `FitScoreBadge`, and `HygieneGradeBadge`.
  * **Digital Hygiene Certificate Box:** Displays `laundry_partner_name`, `sanitized_at` timestamp, and expandable 10-point inspection summary (`inspection_checklist`).
  * **Fit Visualizer Section:** Renders `SizeComparisonBar` comparing Sara's dimensions vs. garment flat-lay `cm`.
  * Sticky bottom bar with `[Ajukan Penawaran]` and `[Beli Langsung]`.
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/products/:id`.
  * *Submit Bid:* Opening `BidBottomSheet` and clicking submit calls `POST /api/v1/products/:id/bids` with `{ offered_price }`. Displays toast `"Tawaran terkirim ke penjual! Menunggu konfirmasi 24 jam."`
  * *Instant Buy:* Clicking `[Beli Langsung]` navigates to `/checkout?item_id=:id`.

#### A3. `role = BUYER` | `page = Checkout` (`/checkout`)
* **UI Layout & State:**
  * Item summary card (supports both Instant Buy price and Approved Bid price).
  * Shipping address input & 3PL courier selector (`J&T`, `SiCepat`, `Paxel` — Eco-Polymailer packaging included).
  * **Loyalty Points Switch:** Shows available `loyalty_points` (e.g., `500 Poin = Diskon Rp 5.000`) with toggle to apply discount.
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/users/me` (to fetch `loyalty_points`) and `GET /api/v1/products/:id` (or `GET /api/v1/bids` if checking out an approved bid).
  * *Click `[Bayar via QRIS]`:* Calls `POST /api/v1/orders/checkout` with `{ item_id, bid_id?, points_to_redeem, shipping_address, courier_service }`. Opens `QRISPaymentModal` with returned `qris_payload`.
  * *Payment Confirmation (Prototype Webhook Trigger):* Clicking `[Simulasi Bayar Sukses]` calls `POST /api/v1/webhooks/payment` with `{ order_id, status: 'PAID' }`, updating item state to `SOLD_ESCROW`.

#### A4. `role = BUYER` | `page = Bids & Orders` (`/orders`)
* **UI Layout & State:**
  * Two segmented tabs: **`Penawaran Saya (Bids)`** and **`Riwayat Pesanan (Orders)`**.
  * *Bids Tab:* Lists active offers with status badges (`PENDING`, `APPROVED`, `REJECTED`). Approved bids show a green `[Checkout Sekarang]` button and `CountdownTimer`.
  * *Orders Tab:* Lists orders with `waybill_number` tracking status. Delivered orders display `[Konfirmasi Diterima]` and `[Upload OOTD +500 Poin]`.
* **User Interactions & API Triggers:**
  * *Tab Switch:* Calls `GET /api/v1/bids` (Bids tab) or `GET /api/v1/orders` (Orders tab).
  * *Confirm Delivery:* Clicking `[Konfirmasi Diterima]` calls `PATCH /api/v1/orders/:id/confirm-delivery` (triggers `ESCROW_RELEASE` to seller).
  * *Post OOTD:* Submitting photo & caption in OOTD modal calls `POST /api/v1/thrift-album` with `{ order_item_id, ootd_image_url, caption }`, instantly adding `+500` loyalty points.

#### A5. `role = BUYER` | `page = ThriftAlbum Community` (`/community`)
* **UI Layout & State:**
  * Top banner displaying current user `loyalty_points` balance.
  * 2-column Masonry grid rendering `OOTDPostCard`.
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/thrift-album`.
  * *Like Post:* Clicking heart icon on `OOTDPostCard` calls `POST /api/v1/thrift-album/:id/like` (optimistic UI toggle).

---

### MATRIX B: `role = SELLER` (Penjual — Persona: "Nia")

#### B1. `role = SELLER` | `page = Seller Home / Dashboard` (`/seller/dashboard`)
* **UI Layout & State:**
  * Top Section: `WalletSummaryCard` showing `wallet_available`, `wallet_escrow`, and environmental impact stats.
  * Priority Section: **"Tawaran Masuk (Perlu Respon)"** rendering horizontal/vertical list of `BidActionCard`.
  * Pipeline Section: Filterable tabs (`Semua`, `Proses Kurasi`, `Tayang`, `Terjual`, `Hampir Kedaluwarsa`) displaying seller items with `OperationalStepper` and `CountdownTimer` (90-day tracker).
* **User Interactions & API Triggers:**
  * *Page Mount:* Parallel calls to `GET /api/v1/wallet`, `GET /api/v1/bids?role=seller`, `GET /api/v1/consignments`, and `GET /api/v1/seller/items`.
  * *One-Tap Bid Approval:* Clicking `[Terima Tawaran]` on `BidActionCard` calls `PATCH /api/v1/bids/:id/respond` with `{ action: 'APPROVED' }`. Locks item to `BID_LOCKED` and notifies buyer.
  * *Day-85 Relist Action:* On items nearing 90 days, clicking `[Perpanjang 90 Hari (Rp 10.000)]` or `[Tarik / Donasi]` calls `POST /api/v1/seller/items/:id/relist-action`.

#### B2. `role = SELLER` | `page = Consignment Submission` (`/seller/submit`)
* **UI Layout & State:**
  * Wrapped in `RoleGuardWrapper`. If `kyc_status === 'UNVERIFIED'`, displays inline KTP/KTM & Bank Account form first.
  * Zero-Effort Submission Form: Numeric stepper for `estimated_item_count`, quick category checkboxes (`Atasan`, `Outer`, `Celana/Rok`, `Dress`), and delivery toggle (`Drop-off Hub UNS Kentingan` vs. `Pick-up Kurir 3PL`).
  * Success State: Digital Consignment Receipt card with unique `receipt_code` (`TF-CNS-...`) and QR code for hub drop-off.
* **User Interactions & API Triggers:**
  * *Submit KYC (if needed):* Calls `PATCH /api/v1/users/me/kyc`.
  * *Submit Consignment:* Calls `POST /api/v1/consignments` with `{ estimated_item_count, category_notes, method, pickup_address? }`.

#### B3. `role = SELLER` | `page = Consignment Tracking Detail` (`/seller/consignments/:id`)
* **UI Layout & State:**
  * Displays batch receipt code, courier tracking info, and itemized breakdown showing each garment's individual `OperationalStepper` status (`Diterima Hub` $\rightarrow$ `Kurasi 10 Titik` $\rightarrow$ `Eco-Laundry` $\rightarrow$ `Foto Studio` $\rightarrow$ `Tayang`).
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/consignments/:id/tracking`.

#### B4. `role = SELLER` | `page = Seller Wallet & Cash Out` (`/seller/wallet`)
* **UI Layout & State:**
  * `WalletSummaryCard` + Withdrawal form (`amount`, destination bank account preview).
  * Ledger table showing itemized commission breakdowns (`ESCROW_IN`, `ESCROW_RELEASE`, `WITHDRAWAL`, `RELIST_FEE`) with transparent Tier 1/2/3 percentage tags.
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/wallet`.
  * *Cash Out:* Clicking `[Ajukan Pencairan]` calls `POST /api/v1/wallet/withdraw` with `{ amount }`.

---

### MATRIX C: `role = ADMIN` (Kurator & Operasional Hub UNS)

#### C1. `role = ADMIN` | `page = Hub Inbound & Curation Workbench` (`/admin/curation`)
* **UI Layout & State:**
  * Wrapped in `RoleGuardWrapper` (`allowedRoles=['ADMIN']`).
  * *Left/Top Panel (Inbound Queue):* List of incoming seller consignments (`SUBMITTED` / `RECEIVED_AT_HUB`) searchable by `receipt_code`.
  * *Main Panel (Workbench):* Renders `InspectionChecklistForm` when a consignment package is selected, plus a list of already curated items in that batch with quick stage-advance buttons (`[Selesai Laundry -> Masuk Studio]`, `[Publish ke Katalog]`).
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/admin/consignments`.
  * *Submit Garment Curation:* Submitting `InspectionChecklistForm` calls `POST /api/v1/admin/items/curate` with 10-point checklist JSON, physical `cm` measurements, grade, studio images, and listing price. Generates `sku_barcode` and prints thermal tag preview.
  * *Advance Operational Stage:* Clicking stage action button calls `PATCH /api/v1/admin/items/:id/stage` with `{ stage: 'IN_STUDIO' | 'LISTED_ACTIVE' }` (triggers automated WhatsApp notification webhook).

#### C2. `role = ADMIN` | `page = 90-Day Inventory Lifecycle Monitor` (`/admin/expiring`)
* **UI Layout & State:**
  * Table listing all `LISTED_ACTIVE` garments with `expires_at <= NOW() + 5 days` (`H-85 Aging Stock`), showing `sku_barcode`, `rack_location`, seller contact, and `CountdownTimer`.
  * Action button `[Kirim Pengingat WA H-85]` per row.
* **User Interactions & API Triggers:**
  * *Page Mount:* Calls `GET /api/v1/admin/inventory/expiring`.