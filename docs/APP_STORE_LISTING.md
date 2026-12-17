# AdFeed Clean: Google Shopping — Shopify App Store Listing Documentation

This document contains the official metadata, copy, visual asset specifications, pricing terms, and submission checklist for publishing **AdFeed Clean: Google Shopping** to the Shopify App Store.

---

## 1. App Store Metadata & Basic Information

| Field | Submission Value (English) | Submission Value (Japanese) |
| :--- | :--- | :--- |
| **App Name** *(max 30 chars)* | `AdFeed Clean: Google Shopping` *(29 chars)* | `AdFeed Clean: Google Shopping` *(29文字)* |
| **App Subtitle** *(max 61 chars)* | `Fix GMC promo overlay bans via 3-min XML feed. Keep badges.` *(59 chars)* | `自社ストアのセール帯はそのまま。3分でGMC補助XML自動連携` *(30文字)* |
| **Category** | Marketing & Conversion ➔ Advertising | マーケティング・コンバージョン ➔ 広告 |
| **Subcategory** | Sourcing & Selling products ➔ Product feeds | 仕入れ・販売 ➔ 商品フィード |
| **Primary Language** | English | 日本語（多言語対応） |
| **Supported Languages** | English, Japanese | 英語、日本語 |
| **Search Keywords / Tags** | `google shopping`, `promotional overlay`, `merchant center`, `supplemental feed`, `xml feed`, `watermark remover`, `promo badge`, `image clean`, `pmax`, `variant protection` | `Googleショッピング`, `プロモーション用のオーバーレイ`, `Merchant Center`, `補助フィード`, `XMLフィード`, `透かし削除`, `セール帯`, `白抜き画像`, `P-MAX`, `審査落ち防止` |

---

## 2. Key Benefits (Feature Bullets)

### Benefit 1: 3-Minute GMC XML Supplemental Feed (No Compromise Between Store & Ads)
- **EN**: **Keep High-Converting Badges on Store, Policy-Safe on Google Shopping.** Shopify's native Google & YouTube app cannot map separate image metafields. AdFeed Clean generates a live **GMC Supplemental XML Feed URL**—paste it once in Merchant Center (3 min) so Google gets clean `g:image_link` photos while your storefront keeps its sale badges.
- **JA**: **自社ストアの売れるセール帯は不変。GMCへXML補助フィードを1回貼るだけ（3分）。** Shopify標準のGoogle & YouTubeアプリでは不可能な「広告用画像だけの差し替え」を、自動更新される**GMC準拠XML補助フィードURL**で実現。ストアのCVRを落とさずGoogle広告の審査落ちを回避します。

### Benefit 2: Zero-UI Always-On Protection (All Variants Cleaned in ~5s)
- **EN**: **Zero Manual Editing. Instant Background Sync via Webhooks.** Upload promotional images to Shopify as usual. Our event-driven AI detects badges, ribbons, text, and watermarks across parent and all variant images in ~5 seconds, updating both your XML feed and private metafield (`safemedia.clean_ad_image_url`).
- **JA**: **手作業ゼロ・全バリアント約5秒で自動クリーンアップ。** 通常通りShopifyに装飾画像を登録・更新するだけでWebhookが自動起動。親商品・全バリアントの文字や帯・透かしをAIが約5秒で消去し、XML補助フィードと専用メタフィールド（`safemedia.clean_ad_image_url`）を自動更新します。

### Benefit 3: 1-Click Rollback & Variant Lock (Store Integrity Standard)
- **EN**: **100% Non-Destructive. 1-Click Rollback & Variant Protection.** Never overwrites master storefront images or breaks variant selectors (`MediaImage` IDs). Point-in-time cloud snapshots and an emergency circuit breaker keep your live catalog completely safe.
- **JA**: **完全非破壊・1クリック復元＆バリアント完全保護。** 元画像やテーマ、カラー・サイズごとのバリアント紐付け（`MediaImage` ID）を一切壊しません。世代管理スナップショットによる1クリック復元と緊急停止スイッチを完備しています。

---

## 3. App Store Listing Detailed Description

### English Version (for Shopify App Store Global)

```markdown
# Fix Google Shopping "Promotional Overlay" Disapprovals—Without Removing Storefront Sale Badges

Google Merchant Center strictly prohibits promotional overlays—such as **"20% OFF" badges, "SALE" ribbons, "Free Shipping" callouts, and supplier watermarks**—on primary product images. Policy violations trigger item disapprovals and stall your Shopping & Performance Max (PMax) revenue.

Yet stripping those badges from your Shopify storefront hurts conversion rate, and Shopify's native **Google & YouTube** app doesn't let you map a separate clean image metafield.

**AdFeed Clean: Google Shopping solves this in 3 minutes with an automated GMC Supplemental XML Feed.**

---

### How Dual-Feed Smart Routing Works (3-Minute Setup)

1. **Upload As Usual:** Keep uploading high-converting promotional photos to Shopify Admin—your storefront and theme stay 100% untouched.
2. **Automatic AI Cleanup (~5s/image):** Whenever you add or update a product, our background AI detects and removes badges, promo text, and watermarks across parent and **all variant images**.
3. **Paste 1 XML URL into Google Merchant Center (3 Min):** Copy your auto-updating **GMC Supplemental RSS/XML Feed URL** from the dashboard and paste it once into *Merchant Center ➔ Settings ➔ Data sources ➔ Supplemental sources*. Google overrides **only `g:image_link`** with your clean images—no manual Photoshop, no CSV exports.
4. **Works With Third-Party Feed Tools Too:** Clean URLs are also stored in a private product metafield (`safemedia.clean_ad_image_url`) for instant use with Simprosys, DataFeedWatch, Feedonomics, or Meta Catalog.

---

### Built for Live Store Safety (Fail-Safe Guarantee)

* **100% Non-Destructive:** Original storefront photos and theme files are never modified.
* **All-Variant Mapping Protection:** Multi-variant products (size, color, style) are verified before and after processing so variant selectors never break.
* **1-Click Snapshot Rollback:** Immutable cloud snapshots let you restore previous states in one click, backed by an emergency Circuit Breaker.
* **Risk-Free Start:** Test AI quality on **5 free sample previews** before subscribing.

---

### Transparent Hybrid Pricing

* **5 Free Canary Previews:** Verify AI cleanup quality and variant safety at $0 before committing.
* **14-Day Free Trial:** Sync up to 50 live catalog images free for 14 days.
* **$65.00 USD / month (Pro Plan):** Includes **500 images/month** at no extra charge ($0.05/image beyond 500, protected by a **$100/month hard safety cap** so you never face surprise bills).
* No long-term commitments. Cancel anytime from your Shopify Admin.
```

---

### Japanese Version (日本語版)

```markdown
# 自社ストアの「売れるセール帯」を残したまま、3分でGoogleショッピングの画像審査落ちを自動回避

Google Merchant Center（GMC）では、商品メイン画像への**「SALE帯」「20%OFFバッジ」「送料無料アイコン」「サプライヤー透かし・テキスト」**の掲載が厳格に禁止されており、「プロモーション用のオーバーレイ」として広告不承認・P-MAX配信停止の原因となります。

しかし、自社ストアの画像からセール帯を外すと購入率（CVR）が低下してしまい、Shopify標準の**「Google & YouTube」アプリでは広告用に別画像のメタフィールドを指定できません**。

**『AdFeed Clean: Google Shopping』は、GMC準拠の「XML補助フィード」を自動生成することで、このジレンマを所要3分で完全自動化します。**

---

### デュアルフィード自動分離配信の仕組み（導入3分）

1. **通常通り画像をアップロード:** 自社ストアにはこれまで通りセール帯や装飾入りの商品画像を登録するだけ（ストア表示・テーマは1ピクセルも変更しません）。
2. **AIが全バリアントを約5秒で自動白抜き:** 商品登録・更新のWebhookを検知し、親商品および**全バリアント画像**の文字・帯・透かしだけをAIが自然に消去します。
3. **GMCにXML補助フィードURLを1回貼るだけ（3分）:** ダッシュボードで自動発行される**GMC準拠RSS/XML補助フィードURL**を、Google Merchant Centerの「データソース ➔ 補助ソース」に1回登録するだけ。広告用の `g:image_link` だけが常にクリーン画像へ自動上書きされます。
4. **外部フィードツールとも連携可能:** 専用メタフィールド（`safemedia.clean_ad_image_url`）にも自動保存されるため、Simprosys・DataFeedWatch・Metaカタログ等でも即座に活用できます。

---

### ストアを絶対に壊さないフェイルセーフ設計

* **完全非破壊アーキテクチャ:** 元画像やテーマファイルの直接上書きは一切行いません。
* **全バリアント紐付け保護:** カラー・サイズ等の `MediaImage` IDを前後検証し、バリアント選択が外れる事故を徹底防止します。
* **1クリック・タイムマシン復元＆緊急停止:** 世代管理クラウドスナップショットからいつでも1クリックで復元可能。万一の緊急停止スイッチも完備しています。
* **リスクゼロで事前検証:** 課金前に**5商品の無料カナリアテスト**でAIの仕上がりと安全性を確認できます。

---

### 安心のハイブリッド料金プラン

* **5件の無料カナリアプレビュー:** 課金前に無料でAI品質とバリアント保護を検証可能。
* **14日間の無料トライアル:** 最大50枚まで本番カタログ同期・GMC連携を無料検証。
* **月額 $65.00 USD（約9,800円）:** 月間**500枚まで追加費用なし**（501枚目以降は $0.05/枚、想定外の請求を防ぐ**月間上限 $100 セーフティキャップ付き**）。
* 契約縛りなし。Shopify管理画面からいつでも1クリックで解約可能。
```

---

## 4. Visual Assets Specifications & Location

All visual assets have been generated at exact platform specifications and are stored in the repository:

| Asset Name | Target Dimensions | Format | File Path | Worker Public URL |
| :--- | :--- | :--- | :--- | :--- |
| **App Icon** | 1200 x 1200 px | PNG / SVG | `assets/app_icon_1200x1200.png` | `https://safemedia-shield-worker.safemedia.workers.dev/assets/app_icon_1200x1200.svg` |
| **Promo Banner 1: Dual-Feed** | 1600 x 900 px | PNG / SVG | `assets/banner_dual_feed_1600x900.png` | `https://safemedia-shield-worker.safemedia.workers.dev/assets/banner_dual_feed_1600x900.svg` |
| **Promo Banner 2: Always-On** | 1600 x 900 px | PNG / SVG | `assets/banner_always_on_1600x900.png` | `https://safemedia-shield-worker.safemedia.workers.dev/assets/banner_always_on_1600x900.svg` |
| **Promo Banner 3: 1-Click Rollback** | 1600 x 900 px | PNG / SVG | `assets/banner_one_click_rollback_1600x900.png` | `https://safemedia-shield-worker.safemedia.workers.dev/assets/banner_one_click_rollback_1600x900.svg` |

---

## 5. Pricing Plan Setup in Shopify Partner Dashboard

* **Plan Type**: Hybrid Recurring + Usage Application Charge
* **Plan Name**: `AdFeed Clean Pro`
* **Price**: `$65.00 USD` (Includes 500 images/month)
* **Billing Interval**: Every 30 days
* **Trial Days**: `14` (Up to 50 live catalog images during trial + 5 free canary previews before billing)
* **Capped Amount / Usage Charges**: `$0.05/image` over 500 images/month, hard-capped at `$100.00 USD/month` safety cap
* **Terms of Service Liability Cap**: Capped at 1 month fee ($65.00 USD / ¥9,800 JPY).
* **Refund / Cancellation Policy**: Managed directly through Shopify App Billing. Uninstalling the app cancels future billing immediately.

---

## 6. URLs & Technical Endpoints

* **App URL**: `https://safemedia-shield-worker.safemedia.workers.dev`
* **Allowed Redirection URL (OAuth Callback)**: `https://safemedia-shield-worker.safemedia.workers.dev/api/auth/callback`
* **Privacy Policy URL**: `https://safemedia-shield-worker.safemedia.workers.dev/privacy`
* **Terms of Service URL**: `https://safemedia-shield-worker.safemedia.workers.dev/terms`
* **Support Email**: `studio.nexus.ops@gmail.com` *(or your verified developer support email)*
* **Emergency Contact**: `studio.nexus.ops@gmail.com`

### Mandatory Compliance Webhook Endpoints
All webhook endpoints verify Shopify HMAC-SHA256 signatures:
* **Customers Data Request**: `https://safemedia-shield-worker.safemedia.workers.dev/webhooks/privacy/customers/data_request`
* **Customers Redact**: `https://safemedia-shield-worker.safemedia.workers.dev/webhooks/privacy/customers/redact`
* **Shop Redact**: `https://safemedia-shield-worker.safemedia.workers.dev/webhooks/privacy/shop/redact`
* **App Uninstalled**: `https://safemedia-shield-worker.safemedia.workers.dev/webhooks/app/uninstalled`

---

## 7. Instructions for the Shopify App Review Team

When submitting your app in the Shopify Partner Dashboard, paste the following into the **"Testing Instructions"** field:

```
### App Review Testing Instructions for AdFeed Clean: Google Shopping

Thank you for reviewing AdFeed Clean: Google Shopping!

1. Purpose & Scope of API Permissions:
   - read_products & write_products: Required to read merchant product images, detect promotional overlays/badges, and write the generated policy-compliant clean image URLs into the product's private metafield (safemedia.clean_ad_image_url).
   - Zero Customer PII: Our app does not read or store any customer orders, customer names, emails, or personal data.

2. Step-by-Step Review Verification:
   Step 1: Install the app on a test development store. The OAuth consent screen will request read_products and write_products scopes.
   Step 2: Upon installation, you will see the 14-day free trial subscription confirmation screen ($65/mo with 14-day trial). Approve the test charge.
   Step 3: In the embedded dashboard:
     - Zone 1: Verify the "Auto-Protection: Active" status toggle.
     - Zone 2, Step 1: Click "Test on 1 Sample Product (Canary Preview)". The app will simulate AI badge removal on a sample product and verify variant preservation without modifying the storefront photo.
     - Zone 2, Step 2: Click "Start Full Catalog Batch Sync" to generate clean ad images into metafields.
     - Zone 2, Step 3: Click "Revert to Previous Snapshot" to verify 1-click snapshot restore.
   Step 4: Check footer links to verify /privacy and /terms load with full bilingual (EN/JA) support.

3. Mandatory Privacy Webhook Verification:
   All GDPR webhooks (/webhooks/privacy/customers/data_request, /webhooks/privacy/customers/redact, /webhooks/privacy/shop/redact, /webhooks/app/uninstalled) are fully implemented and verified via automated test suites.
```

---

## 8. Partner Dashboard Submission Checklist

- [x] **OAuth 2.0 Flow**: Implemented and tested (`/api/auth`, `/api/auth/callback`).
- [x] **Mandatory GDPR Webhooks**: Implemented with HMAC-SHA256 signature verification.
- [x] **Hosted Privacy Policy**: Publicly accessible at `/privacy` with EN/JA toggle.
- [x] **Hosted Terms of Service**: Publicly accessible at `/terms` with $65 / ¥9,800 liability cap and EN/JA toggle.
- [x] **App Icon (1200x1200px PNG)**: Generated and verified in `assets/app_icon_1200x1200.png`.
- [x] **Promotional Banners (1600x900px PNG)**: 3 high-res feature cards generated in `assets/`.
- [x] **Billing Integration**: Shopify App Billing API ($65/mo, 14-day trial, 5 sample canary quota).
- [x] **Storefront Safety**: Dual-feed metafield isolation (`safemedia.clean_ad_image_url`) + 1-Click Rollback.
- [x] **Security**: SSRF protection, tenant path isolation, timingSafeEqual constant-time HMAC comparison.
- [x] **Zero Regressions**: All automated tests passing.
