# ThriftFit — AI-Agent Design Brief
> **Versi:** 1.0 · **Dibuat:** 2026-11-10 · **Target tool:** FigCraft / Figma Prototype
> **Tujuan dokumen ini:** Menjadi sumber tunggal kebenaran (single source of truth) untuk semua instruksi AI-Agent dalam membangun prototipe UI/UX ThriftFit.

---

## 0. Konteks Proyek

**ThriftFit** adalah unit bisnis digital rintisan mahasiswa Universitas Sebelas Maret yang bergerak di bidang **managed marketplace** dan **resale-as-a-service (RaaS)** untuk pakaian bekas layak pakai (preloved).

| Atribut | Nilai |
|---|---|
| Jenis bisnis | Service marketplace + platform |
| Kategori produk | Pakaian preloved |
| Orientasi layar | Desktop-first (1440px primary) |
| Arsitektur | Progressive Web App (PWA) |
| Fitur inti | Consignment submission · Automated cataloging · Digital bidding · AI body profiling |
| Estetika | Minimalis — bersih, editorial, photo-led |

---

## 1. Skills AI-Agent yang Digunakan

> [!IMPORTANT]
> AI-Agent **WAJIB** membaca dan mengikuti semua skill di bawah sebelum menghasilkan desain apa pun. Urutan pembacaan skill adalah prioritas eksekusi.

### 1.1 `design-taste-frontend` *(Anti-Slop Frontend)*
- **Path:** `/Users/ibanana/.gemini/antigravity-cli/skills/design-taste-frontend/SKILL.md`
- **Kapan digunakan:** Setiap kali membangun atau mereview halaman landing, catalogue, product page, atau halaman marketing ThriftFit.
- **Instruksi kunci untuk ThriftFit:**
  - **Jenis bisnis:** `service` (site-kind: `other`) — foto memimpin, bukan shader/efek.
  - Gunakan foto produk nyata preloved sebagai hero; jangan gunakan generated image atau mood stock.
  - Satu section per layar — hero sendirian di layar pertama.
  - Equal left & right content edges di semua lebar.
  - Hover micro-animations: card naik 2px, foto zoom 1.02-1.03.
  - **Wajib:** Deal palette dulu via `start.mjs deal`, jangan pilih warna berdasarkan selera.
  - Radius: `soft` (ThriftFit adalah consumer marketplace, bukan fintech).
  - **Larangan keras:** Tidak ada violet/lavender, tidak ada scroll-reveal fade-in massal, tidak ada card yang bergerak saat scroll.

### 1.2 `impeccable` *(Production-Grade UI/UX)*
- **Path:** `/Users/ibanana/.gemini/antigravity-cli/skills/impeccable/SKILL.md`
- **Kapan digunakan:** Saat mereview komponen, form, state kosong, onboarding flow, atau melakukan audit kualitas teknis.
- **Mode yang relevan:**
  - **Persuade** → Landing page, halaman marketing ThriftFit
  - **Operate** → Dashboard seller, panel bidding, form submission consignment, AI body profiling
  - **Read** → Halaman FAQ, panduan, kebijakan
- **Command prioritas untuk ThriftFit:**
  - `shape` → Rencanakan UX sebelum coding
  - `critique` → Review heuristik setiap halaman
  - `harden` → Pastikan form error handling, edge cases
  - `onboard` → Design first-run flow untuk seller dan buyer baru
  - `animate` → Tambah motion bertujuan (bukan dekoratif)

### 1.3 `apple-design` *(Fluid, Physical Motion)*
- **Path:** `/Users/ibanana/.gemini/antigravity-cli/skills/apple-design/SKILL.md`
- **Kapan digunakan:** Saat mendesain interaksi gesture-driven, sheet, transisi antar halaman, dan spring animations.
- **Prinsip kunci untuk ThriftFit:**
  - Respond on pointer-down, bukan pointer-up.
  - Spring animations untuk semua modal, sheet, dan transition — `damping: 1.0, duration: 0.4` sebagai default.
  - Interruptible animations di mana pun ada gesture (bidding sheet, photo carousel).
  - Translucent materials (`backdrop-filter`) untuk nav sticky dan modal overlay.
  - Rubber-banding di carousel foto produk.
  - `prefers-reduced-motion` wajib diimplementasi.

---

## 2. Referensi Visual

> [!WARNING]
> **ATURAN KERAS:** Referensi layout dan referensi design adalah dua hal berbeda dan tidak boleh dicampur.
> - **Referensi LAYOUT** (`/ai-agent_reference/layout/`) → hanya untuk struktur tata letak halaman, hierarki section, grid, dan komposisi.
> - **Referensi DESIGN** (`/ai-agent_reference/detail components/`) → hanya untuk detail visual: gaya button, carousel card, footer, tipografi komponen.
> Jangan gunakan referensi design untuk menentukan layout, dan jangan gunakan referensi layout untuk menentukan gaya komponen.

### 2.1 Referensi Layout

| File | Insight Layout |
|---|---|
| `layout/landing-page-main.webp` *(COUTURE)* | Hero full-width typografi besar + foto split, section "Fresh Off the Runway" dengan product grid 3-kolom, deal timer countdown, editorial "Steal the Chic Look" full-bleed, footer kolom besar dengan brand wordmark |
| `layout/landing-page-1.webp` *(AGEMAN)* | Nav horizontal minimal dengan kategori, hero foto full-bleed dengan overlay teks, section "Latest Arrivals" card horizontal scroll, section "Explore Collections" grid 2+1, editorial quote full-width, section info toko split layout, trust bar horizontal, social proof grid foto |
| `layout/landing-page-2.webp` *(MODELAN)* | Hero typografi raksasa + foto masuk dari bawah, filter bar sticky di bawah hero, product grid dengan sidebar "New Arrivals" card besar, section "Style Out Look" masonry, section kategori tag pills, promo banner full-bleed, newsletter CTA besar |
| `layout/catalogue-page-main.webp` *(SHOPNETIC Dashboard)* | Sidebar navigasi kiri (dashboard), product grid 3-kolom di tengah, cart panel kanan, tab kategori horizontal di atas grid, sort dropdown kanan, search bar di atas |

### 2.2 Referensi Design (Detail Komponen)

| File | Insight Komponen |
|---|---|
| `detail components/design-reference-main (apple-like-design).png` | Product card: foto square dengan corner radius besar, label sumber kecil (abu), nama produk bold, harga di bawah — style minimal clean |
| `detail components/design-reference-main (apple-like-design)-1 (button, carousel).png` | Carousel produk dengan staggered height (card kanan lebih rendah dari kiri), state hover → card sedikit ke belakang/fade |
| `detail components/design-reference-main (apple-like-design)-2 (footer).jpeg` | Footer CTA: rounded card besar dengan gradient dark navy sebagai background, tombol pill "Start Free Trial" dengan arrow icon, lalu area footer 4-kolom dengan logo, deskripsi, nav links, dan input email subscribe |
| `detail components/design-reference-main (apple-like-design)-3 (button, carousel).png` | Product card carousel: foto produk centered di card abu terang, pill category filter di atas (selected = hitam, unselected = outline), nama + harga di bawah, item count di subtitle header |
| `detail components/design-reference-main (apple-like-design)-4 (button, carousel).png` | Pricing card: rounded card besar dengan visual abstract/gradien di kanan, checklist features, lalu grid 2x2 card fitur kecil dengan visual gradien colorful |

---

## 3. User Roles & Kebutuhan

### 3.1 Buyer (Pembeli Preloved)

**Profil:** Mahasiswa, young professional usia 18-30, sensitif harga, fashion-conscious.

| Kebutuhan | Fitur |
|---|---|
| Menemukan pakaian preloved yang sesuai ukuran tubuh | AI Body Profiling + size recommendation |
| Browse dan filter katalog | Catalogue page dengan filter multi-dimensi |
| Melihat kondisi barang secara akurat | Detail halaman produk dengan foto multi-angle + condition report |
| Mendapatkan harga terbaik | Digital bidding system |
| Pembayaran aman | Checkout + payment gateway |
| Tracking pesanan | Order tracking page |
| Simpan item favorit | Wishlist / saved items |
| Onboarding mudah | AI body profiling onboarding flow |

### 3.2 Seller (Penitip Barang / Consignor)

**Profil:** Mahasiswa yang ingin menjual pakaian lama, atau thrifter aktif.

| Kebutuhan | Fitur |
|---|---|
| Submit barang untuk dititipkan dengan mudah | Consignment submission form |
| Memantau status barang yang dititipkan | Seller dashboard |
| Melihat performa penjualan | Analytics & reporting |
| Menerima pembayaran hasil penjualan | Payout management |
| Mendapatkan estimasi harga sebelum submit | AI pricing estimator |
| Memahami alur konsinyasi | Panduan + FAQ |

### 3.3 Admin / Kurator (Internal ThriftFit)

**Profil:** Tim ThriftFit — mahasiswa yang mengelola platform.

| Kebutuhan | Fitur |
|---|---|
| Mereview dan approve item consignment | Admin review panel |
| Mengelola katalog produk | Automated + manual cataloging |
| Memantau lelang aktif | Bidding management |
| Mengelola pengguna | User management |
| Melihat laporan bisnis | Analytics dashboard |

---

## 4. Daftar Halaman (Page Inventory)

### 4.1 Public Pages (Buyer-facing)

| ID | Halaman | Deskripsi | Priority |
|---|---|---|---|
| `P-01` | **Landing Page** | Homepage marketing ThriftFit: hero, value proposition, featured items, how it works, CTA | P0 |
| `P-02` | **Catalogue Page** | Daftar semua produk preloved dengan filter & sort | P0 |
| `P-03` | **Product Detail Page** | Halaman detail satu item: foto, deskripsi, kondisi, ukuran, tombol beli/bid | P0 |
| `P-04` | **Bidding Page** | Halaman live auction untuk item dengan status lelang aktif | P0 |
| `P-05` | **AI Body Profiling** | Onboarding flow: input ukuran tubuh → rekomendasi ukuran pakaian | P0 |
| `P-06` | **Cart & Checkout** | Keranjang belanja + alur pembayaran | P0 |
| `P-07` | **Order Tracking** | Status pesanan dan riwayat transaksi | P1 |
| `P-08` | **Wishlist / Saved** | Koleksi item yang di-save oleh buyer | P1 |
| `P-09` | **Search Results** | Halaman hasil pencarian dengan filter | P1 |
| `P-10` | **How It Works** | Penjelasan alur ThriftFit (beli & jual) | P1 |
| `P-11` | **About** | Tentang ThriftFit, tim, misi | P2 |
| `P-12` | **FAQ** | Pertanyaan umum pembeli dan penjual | P2 |

### 4.2 Auth Pages

| ID | Halaman | Deskripsi | Priority |
|---|---|---|---|
| `A-01` | **Login** | Masuk ke akun ThriftFit | P0 |
| `A-02` | **Register** | Daftar akun baru | P0 |
| `A-03` | **Forgot Password** | Reset password | P1 |
| `A-04` | **Onboarding** | First-run flow setelah register (AI body profiling + preferensi) | P0 |

### 4.3 Seller Pages

| ID | Halaman | Deskripsi | Priority |
|---|---|---|---|
| `S-01` | **Seller Dashboard** | Overview: item aktif, penjualan, payout, notifikasi | P0 |
| `S-02` | **Consignment Submission** | Form multi-step: upload foto → input detail → estimasi harga → submit | P0 |
| `S-03` | **My Items** | Daftar semua item yang dititipkan + status masing-masing | P0 |
| `S-04` | **Item Detail (Seller view)** | Detail item dari sisi seller: status, penawaran masuk, analytics | P1 |
| `S-05` | **Payout** | Riwayat dan permintaan pencairan dana | P1 |
| `S-06` | **Seller Onboarding** | Panduan cara jual + syarat dan ketentuan | P1 |

### 4.4 Admin Pages

| ID | Halaman | Deskripsi | Priority |
|---|---|---|---|
| `ADM-01` | **Admin Dashboard** | Overview platform: transaksi, item pending review, pengguna aktif | P1 |
| `ADM-02` | **Item Review** | Antrian item consignment yang perlu dikurasi | P1 |
| `ADM-03` | **Catalogue Management** | Kelola semua produk di katalog | P1 |
| `ADM-04` | **Auction Management** | Pantau dan kelola lelang aktif | P1 |
| `ADM-05` | **User Management** | Daftar dan kelola pengguna | P2 |

---

## 5. Pemetaan Komponen (Component Mapping)

> [!NOTE]
> Semua komponen bersifat **reusable** dan mengikuti satu design system tunggal. Token warna, radius, tipografi, dan spacing didefinisikan di level sistem dan tidak di-override per komponen tanpa alasan jelas.

### 5.1 Global Components (digunakan di semua halaman)

| Komponen | ID | Deskripsi | Halaman yang Menggunakan |
|---|---|---|---|
| **Navbar** | `C-NAV` | Logo kiri, navigasi tengah (kategori), ikon kanan (search, wishlist, cart, profil/login) | Semua halaman public |
| **Navbar Auth** | `C-NAV-AUTH` | Navbar dengan state logged-in: avatar + notif badge | Semua halaman post-login |
| **Footer** | `C-FOOTER` | 4 kolom: brand + deskripsi, nav links, resources, newsletter subscribe | Semua halaman public |
| **Toast / Notification** | `C-TOAST` | Notifikasi feedback: sukses, error, warning, info | Semua halaman |
| **Modal** | `C-MODAL` | Overlay modal dengan backdrop blur, spring animation | Semua halaman |
| **Loading Skeleton** | `C-SKELETON` | Placeholder saat data loading | Semua halaman dengan data async |
| **Empty State** | `C-EMPTY` | Ilustrasi + pesan saat data kosong | Catalogue, wishlist, orders, dsb |
| **Error State** | `C-ERROR` | Pesan error dengan CTA retry | Semua halaman |
| **Breadcrumb** | `C-BREADCRUMB` | Navigasi hierarki halaman | Detail page, dashboard pages |

### 5.2 Landing Page Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Hero Section** | `C-HERO` | Full-width foto editorial + headline besar + CTA. Layout split (referensi: COUTURE layout) | P-01 |
| **Value Proposition Strip** | `C-VALUE-STRIP` | 3-4 poin nilai ThriftFit dalam satu baris (ikon + teks ringkas) | P-01 |
| **Featured Items Carousel** | `C-FEATURED-CAROUSEL` | Carousel produk pilihan editor dengan spring animation + rubber-banding | P-01 |
| **Category Grid** | `C-CATEGORY-GRID` | Grid foto kategori (Pria, Wanita, Outerwear, Aksesoris) dengan overlay label | P-01 |
| **How It Works** | `C-HOW-IT-WORKS` | 3-step visual untuk buyer dan seller (tab switch) | P-01, P-10 |
| **Social Proof / UGC Grid** | `C-SOCIAL-GRID` | Grid foto dari komunitas ThriftFit (instagram-like) | P-01 |
| **CTA Banner** | `C-CTA-BANNER` | Full-bleed banner gelap dengan headline besar + tombol | P-01 |
| **Trust Bar** | `C-TRUST-BAR` | Strip horizontal: jumlah item, seller aktif, transaksi sukses | P-01 |

### 5.3 Catalogue & Product Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Filter Sidebar** | `C-FILTER` | Panel filter: kategori, ukuran, kondisi, harga, warna, brand. Collapsible per grup | P-02, P-09 |
| **Filter Chip** | `C-FILTER-CHIP` | Pill/chip aktif filter yang bisa di-X untuk dihapus | P-02, P-09 |
| **Sort Dropdown** | `C-SORT` | Dropdown sort: Terbaru, Harga naik/turun, Relevansi, Ending soon (bidding) | P-02, P-09 |
| **Product Card** | `C-PRODUCT-CARD` | Card produk: foto square + kondisi badge + nama + harga + status (Available/Bidding/Sold) | P-01, P-02, P-08, P-09 |
| **Product Card (Bidding)** | `C-PRODUCT-CARD-BID` | Varian product card: tampilkan countdown timer + harga current bid | P-02, P-04 |
| **Product Grid** | `C-PRODUCT-GRID` | Layout grid 3-kolom (desktop) untuk product cards | P-02, P-08, P-09 |
| **Pagination** | `C-PAGINATION` | Navigasi halaman atau infinite scroll trigger | P-02, P-09 |
| **Product Image Gallery** | `C-IMAGE-GALLERY` | Foto multi-angle dengan thumbnail strip di bawah, zoom on hover, full-screen mode | P-03 |
| **Condition Report** | `C-CONDITION-REPORT` | Label kondisi terstandar (Mint/Excellent/Good/Fair) + deskripsi detail kondisi | P-03 |
| **Size Guide** | `C-SIZE-GUIDE` | Modal panduan ukuran + highlight ukuran yang match dengan profil AI user | P-03 |
| **Seller Info Card** | `C-SELLER-CARD` | Mini card info seller: avatar, nama, rating, jumlah item | P-03 |
| **Related Items** | `C-RELATED-ITEMS` | Carousel item serupa di bawah halaman detail | P-03 |
| **Search Bar** | `C-SEARCH-BAR` | Input pencarian dengan autocomplete dan recent searches | Semua halaman |

### 5.4 Bidding Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Bid Timer** | `C-BID-TIMER` | Countdown timer real-time (hari:jam:menit:detik) dengan animasi pulse saat < 1 jam | P-03, P-04 |
| **Bid History Feed** | `C-BID-HISTORY` | Feed riwayat penawaran masuk dengan animasi entry baru | P-04 |
| **Place Bid Form** | `C-PLACE-BID` | Input nominal bid + tombol submit + validasi (min bid, increment) | P-04 |
| **Current Bid Display** | `C-CURRENT-BID` | Display harga bid tertinggi saat ini dengan animasi update | P-03, P-04 |
| **Bid Status Badge** | `C-BID-BADGE` | Badge status lelang: "Live", "Ending Soon", "Closed", "Won" | P-02, P-03, P-04 |
| **Winning / Outbid Alert** | `C-BID-ALERT` | Notifikasi inline: "Kamu memimpin!" atau "Kamu telah dikalahkan — bid lagi?" | P-04 |

### 5.5 AI Body Profiling Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Profiling Stepper** | `C-PROFILING-STEPPER` | Progress bar multi-step untuk alur AI body profiling | P-05, A-04 |
| **Body Measurement Input** | `C-BODY-INPUT` | Form input ukuran tubuh: tinggi, berat, lingkar dada/pinggang/pinggul + panduan visual | P-05 |
| **Body Silhouette Visual** | `C-BODY-SILHOUETTE` | Ilustrasi siluet tubuh yang update secara visual sesuai input | P-05 |
| **Size Recommendation Card** | `C-SIZE-REC-CARD` | Card rekomendasi ukuran: S/M/L/XL per brand/jenis item dengan confidence score | P-05, P-03 |
| **Style Preference Picker** | `C-STYLE-PICKER` | Multi-select grid foto style (Casual, Streetwear, Formal, Vintage, dll) | A-04 |
| **Profiling Completion State** | `C-PROFILING-DONE` | State sukses profiling: summary profil + CTA "Mulai Belanja" | P-05, A-04 |

### 5.6 Consignment Submission Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Submission Stepper** | `C-SUBMIT-STEPPER` | Progress bar 4-step: Upload foto → Detail item → Estimasi harga → Konfirmasi | S-02 |
| **Photo Uploader** | `C-PHOTO-UPLOAD` | Drag-and-drop zone + foto guide (angle yang dibutuhkan) + preview grid | S-02 |
| **Item Detail Form** | `C-ITEM-FORM` | Form: nama item, brand, kategori, ukuran, kondisi, deskripsi kerusakan | S-02 |
| **Condition Selector** | `C-CONDITION-SELECT` | Visual selector kondisi dengan deskripsi tiap level | S-02 |
| **AI Price Estimator** | `C-PRICE-ESTIMATOR` | Komponen yang menampilkan estimasi harga berbasis AI: range harga + confidence | S-02 |
| **Submission Summary** | `C-SUBMIT-SUMMARY` | Review semua data sebelum submit: foto thumb, detail item, estimasi harga | S-02 |
| **Submission Status Card** | `C-SUBMIT-STATUS` | Card status item yang dikirim: Pending Review / Approved / Listed / Sold | S-01, S-03 |

### 5.7 Dashboard Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Stats Summary Card** | `C-STATS-CARD` | Card metrik: total item aktif, total penjualan, payout pending, dsb | S-01, ADM-01 |
| **Activity Feed** | `C-ACTIVITY-FEED` | Timeline aktivitas terbaru: bid masuk, item terjual, pesan, dsb | S-01, ADM-01 |
| **Item Status Table** | `C-ITEM-TABLE` | Tabel daftar item dengan kolom status, harga, action | S-03, ADM-03 |
| **Payout History Table** | `C-PAYOUT-TABLE` | Riwayat pembayaran hasil penjualan | S-05 |
| **Admin Review Card** | `C-REVIEW-CARD` | Card untuk review item: foto, detail, tombol Approve/Reject + catatan kurator | ADM-02 |
| **Sidebar Navigation** | `C-SIDEBAR` | Navigasi sidebar dashboard (seller & admin) | S-01..S-06, ADM-01..05 |
| **Chart / Analytics** | `C-CHART` | Grafik penjualan, traffic, bid — menggunakan library ringan | S-01, ADM-01 |

### 5.8 Checkout & Order Components

| Komponen | ID | Deskripsi | Halaman |
|---|---|---|---|
| **Cart Item Row** | `C-CART-ITEM` | Baris item di keranjang: foto thumb, nama, ukuran, harga, quantity, hapus | P-06 |
| **Order Summary** | `C-ORDER-SUMMARY` | Panel kanan checkout: subtotal, ongkir, diskon, total | P-06 |
| **Shipping Form** | `C-SHIPPING-FORM` | Form alamat pengiriman dengan autofill | P-06 |
| **Payment Method Selector** | `C-PAYMENT-SELECT` | Pilihan metode pembayaran dengan ikon | P-06 |
| **Order Status Timeline** | `C-ORDER-TIMELINE` | Timeline visual status pesanan: Order placed → Packed → Shipped → Delivered | P-07 |
| **Order Card** | `C-ORDER-CARD` | Card ringkasan satu pesanan dalam daftar riwayat | P-07 |

### 5.9 Shared UI Primitives

| Komponen | ID | Deskripsi | Digunakan oleh |
|---|---|---|---|
| **Button (Primary)** | `C-BTN-PRIMARY` | Tombol solid hitam/warna aksen, pill shape, step on hover + press | Semua |
| **Button (Secondary)** | `C-BTN-SECONDARY` | Tombol outline, pill shape | Semua |
| **Button (Ghost)** | `C-BTN-GHOST` | Tombol teks saja dengan underline draw on hover | Semua |
| **Badge** | `C-BADGE` | Pill kecil untuk status, kondisi, kategori | Semua |
| **Avatar** | `C-AVATAR` | Foto profil bulat + fallback inisial | Nav, seller card, review |
| **Input Field** | `C-INPUT` | Text input dengan label float, focus ring, error state | Semua form |
| **Select / Dropdown** | `C-SELECT` | Dropdown pilihan dengan animasi spring | Semua form |
| **Checkbox / Radio** | `C-CHECK` | Checkbox dan radio button dengan custom style | Filter, form |
| **Toggle Switch** | `C-TOGGLE` | Toggle on/off dengan spring animation | Settings, filter |
| **Tab Bar** | `C-TABS` | Tab navigasi dengan animated indicator | Dashboard, catalogue |
| **Accordion** | `C-ACCORDION` | Collapsible section dengan spring animation | FAQ, filter sidebar |
| **Divider** | `C-DIVIDER` | Garis pemisah horizontal tipis | Semua |
| **Chip / Tag** | `C-CHIP` | Label kecil yang bisa di-click atau di-remove | Filter, item tags |

---

## 6. Design System Foundations

> [!IMPORTANT]
> Semua nilai di bawah adalah panduan untuk FigCraft dan AI-Agent. Nilai final ditentukan setelah proses "deal" palette sesuai instruksi skill `design-taste-frontend`.

### 6.1 Tipografi

| Level | Ukuran | Weight | Letter-spacing | Line-height |
|---|---|---|---|---|
| Display (Hero H1) | 64–96px clamp | 700-800 | -0.02em hingga -0.03em | 1.0–1.05 |
| H2 (Section heading) | 36–48px | 700 | -0.01em | 1.1 |
| H3 (Card heading) | 20–24px | 600 | 0em | 1.2 |
| Body | 16px | 400 | 0em | 1.6 |
| Label / Meta | 12–13px | 500 | +0.02em | 1.4 |
| Button | 14–15px | 600 | +0.01em | 1.0 |

Font stack: `system-ui, -apple-system, 'Helvetica Neue', sans-serif` (atau typeface editorial yang di-deal oleh skill).

### 6.2 Spacing & Grid

| Token | Nilai |
|---|---|
| Grid max-width | 1440px |
| Content wrap | 1200px |
| Gutter horizontal | 80px (1440px), 48px (1024px) |
| Grid columns | 12 |
| Column gap | 24px |
| Base spacing unit | 8px |

### 6.3 Radius (soft preset)

| Token | Nilai |
|---|---|
| `--radius-sm` | 6px |
| `--radius-md` | 12px |
| `--radius-lg` | 20px |
| `--radius-xl` | 32px |
| `--radius-pill` | 9999px |

### 6.4 Motion

| Interaksi | Spring | Durasi |
|---|---|---|
| Default UI (modal open, sheet) | damping 1.0 (no bounce) | 0.4s |
| Momentum / flick (carousel, drag) | damping 0.8 (slight bounce) | 0.4s |
| Button hover/press | ease-out | 100ms |
| Card hover lift | ease-out | 150ms |
| Page transition | damping 1.0 | 0.3s |

### 6.5 Warna (Draft — final via palette deal)

| Token | Peran | Draft value |
|---|---|---|
| `--color-bg` | Background utama | `#FFFFFF` / `#F9F9F7` |
| `--color-ink` | Teks utama | `#0A0A0A` |
| `--color-muted` | Teks sekunder | `#6B6B6B` |
| `--color-surface` | Card/surface | `#F3F3F0` |
| `--color-accent` | CTA, highlight | *Ditentukan oleh palette deal* |
| `--color-border` | Garis | `rgba(0,0,0,0.08)` |
| `--color-bid-live` | Live auction indicator | `#E03E2D` (merah tua) |
| `--color-success` | Konfirmasi sukses | `#1A7A4A` |
| `--color-warning` | Warning | `#B45309` |

> [!CAUTION]
> **Larangan keras:** Jangan gunakan violet, lavender, atau ungu apapun sebagai warna desain ThriftFit (sesuai aturan skill `design-taste-frontend`).

---

## 7. Instruksi Khusus per Halaman (Prioritas Prototype)

### P-01 Landing Page
- **Jenis section (urutan):**
  1. Hero — foto editorial preloved + headline besar + CTA "Mulai Belanja" dan "Jual Sekarang"
  2. Trust Bar — 3 angka: item tersedia, seller aktif, transaksi sukses
  3. Featured Items — Carousel dengan 6-8 item pilihan editor
  4. Category Grid — 4 kategori (2x2 atau 1+3 layout)
  5. How It Works — Tab "Beli" / "Jual" dengan 3 langkah visual
  6. Bidding Spotlight — 2-3 item lelang aktif dengan countdown timer
  7. Social Proof — Grid foto editorial
  8. CTA Banner — Dark full-bleed dengan headline "Pakaian lama, hidup baru."
  9. Footer
- **Layout reference:** COUTURE (`landing-page-main.webp`) untuk struktur section dan AGEMAN (`landing-page-1.webp`) untuk trust bar dan social proof grid.
- **Design reference:** `design-reference-main (apple-like-design)-2 (footer)` untuk footer style. `design-reference-main (apple-like-design)` untuk product card style.

### P-02 Catalogue Page
- Filter sidebar kiri (280px) + product grid kanan (3 kolom)
- Filter sidebar collapsible per grup: Kategori, Ukuran, Kondisi, Harga, Warna, Jenis listing (beli langsung / lelang)
- Sort bar di atas grid: total item ditemukan + dropdown sort
- Filter chips aktif di bawah sort bar
- **Layout reference:** Shopnetic catalogue (`catalogue-page-main.webp`)

### P-03 Product Detail Page
- Layout 2-kolom: gallery kiri (60%) + detail kanan (40%)
- Gallery: foto besar + thumbnail strip
- Detail: nama, brand, kondisi badge, deskripsi, ukuran (highlight AI match), seller card, harga / bid info, tombol aksi
- Jika item adalah lelang: tampilkan `C-BID-TIMER`, `C-CURRENT-BID`, `C-PLACE-BID`
- Related items di bawah (carousel)

### S-02 Consignment Submission
- Stepper 4 langkah di atas
- Setiap step di-validate sebelum lanjut
- Step 1 (Upload Foto): drag-drop zone + panduan angle foto
- Step 2 (Detail Item): form dengan conditional fields sesuai kategori
- Step 3 (Estimasi Harga): AI estimator loading state → reveal range harga → seller bisa set harga dasar / minimum bid
- Step 4 (Konfirmasi): review summary + syarat konsinyasi + tombol submit
- Konfirmasi sukses: modal dengan animasi spring + summary + CTA "Tambah Item Lain" atau "Ke Dashboard"

### A-04 Onboarding (Post-Register)
- 3 step: Profil dasar → AI Body Profiling → Style preference
- Bisa di-skip semua kecuali profil dasar
- Setiap step memiliki progress bar dan tombol "Lewati" di sudut kanan atas
- Final state: welcome screen dengan nama user + rekomendasi 3 item pertama

---

## 8. Larangan & Anti-Pattern

> [!CAUTION]
> Hal-hal berikut **dilarang keras** dan harus ditolak jika AI-Agent menghasilkannya:

1. **Scroll-reveal fade-in massal** — tidak ada card yang fade in saat di-scroll.
2. **Violet/lavender** dalam desain sendiri — warna ini dilarang oleh skill.
3. **Gradien dekoratif di background** — background flat, foto yang berbicara.
4. **Animasi tilt pada card** — tidak ada tilt/3D transform saat hover.
5. **Carousel/tab yang berganti otomatis secara timed** — tidak ada auto-play.
6. **Fake reviews atau angka palsu** — semua data harus di-mark `data-assumed` jika asumsi.
7. **Dua section dengan komposisi visual yang sama berturut-turut** — variasi komposisi wajib.
8. **Image tanpa alt text** — semua gambar harus memiliki deskripsi aksesibel.
9. **Multiple button style** — satu pasang button style saja (primary + secondary + ghost).
10. **Dashboard-style UI di halaman publik** — public pages adalah editorial/product, bukan dashboard.

---

## 9. Checklist Kualitas (Gate)

Sebelum menghasilkan desain akhir per halaman, AI-Agent wajib memverifikasi:

- [ ] Hero mengisi penuh layar pertama (1440×900) tanpa bagian section kedua terlihat
- [ ] Setiap section 1–2 layar tingginya, tidak kurang, tidak terlalu banyak ruang kosong
- [ ] Left dan right content edge simetris
- [ ] Semua foto atau visual terisi (tidak ada frame kosong)
- [ ] Tidak ada caption/keterangan di bawah gambar
- [ ] Tombol CTA menggunakan kata kerja + objek ("Mulai Belanja", bukan hanya "Klik di sini")
- [ ] Setiap heading mengandung kata benda (substantif)
- [ ] Interaksi hover tersedia di semua link, card, dan button
- [ ] `prefers-reduced-motion` dipertimbangkan di semua animasi
- [ ] Kontras teks memenuhi WCAG AA minimum
- [ ] Tidak ada dua section berturut-turut dengan komposisi visual identik

---

## 10. Catatan untuk FigCraft

Saat mengekspor ke FigCraft / Figma:

1. Buat **1 halaman Figma = 1 frame desktop (1440px lebar)** per page ID di atas.
2. Prioritaskan prototype P0 terlebih dahulu: `P-01`, `P-02`, `P-03`, `P-04`, `P-05`, `P-06`, `A-01`, `A-02`, `A-04`, `S-01`, `S-02`.
3. Semua komponen dari Section 5 harus ada di **satu halaman "Components"** tersendiri sebagai reusable component library.
4. Gunakan **Auto Layout** untuk semua komponen agar responsive adjustment mudah.
5. Definisikan **Design Tokens** (warna, tipografi, radius, spacing) sebagai Figma Variables sebelum membangun halaman.
6. Prototype connections prioritas: Landing → Catalogue → Product Detail → Bidding; Register → Onboarding → AI Body Profiling; Seller login → Seller Dashboard → Submission.
