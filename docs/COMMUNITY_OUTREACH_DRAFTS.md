# AdFeed Clean: コミュニティ支援＆アウトリーチ実戦ドラフト集（Reddit規約完全準拠版）

> **更新日**: 2026-12-12  
> **重要ルール**: Reddit（`r/shopify`, `r/googleads`, `r/PPC`）は自己宣伝（Self-Promotion）および開発者によるアプリリンク貼付を厳格に禁止（即BAN）しています。そのため本ドキュメントでは **Reddit用（宣伝・URL一切なし）** と **X / `r/ShopifyApps` 用（許可済みチャネル）** を完全に分離しています。

---

## 1. 検索ハブ（最新順ソート済）

| プラットフォーム | 検索クエリ（最新順） | 運用ルール |
| :--- | :--- | :--- |
| **Reddit `r/shopify`** | [promotional overlay (New)](https://www.reddit.com/r/shopify/search/?q=promotional+overlay&restrict_sr=1&sort=new) | **URL・アプリ名禁止**（純粋アドバイスのみ / Bio誘導） |
| **Reddit `r/shopify`** | [merchant center image disapproval (New)](https://www.reddit.com/r/shopify/search/?q=merchant+center+image&restrict_sr=1&sort=new) | **URL・アプリ名禁止**（純粋アドバイスのみ / Bio誘導） |
| **Reddit `r/googleads`** | [promotional overlay on image (New)](https://www.reddit.com/r/googleads/search/?q=%22promotional+overlay%22&restrict_sr=1&sort=new) | **URL・アプリ名禁止**（純粋アドバイスのみ / Bio誘導） |
| **Reddit `r/PPC`** | [merchant center overlay shopify (New)](https://www.reddit.com/r/PPC/search/?q=promotional+overlay+shopify&restrict_sr=1&sort=new) | **URL・アプリ名禁止**（純粋アドバイスのみ / Bio誘導） |
| **Reddit `r/ShopifyApps`** | [r/ShopifyApps](https://www.reddit.com/r/ShopifyApps/) | アプリ開発者の紹介投稿が許可（ルール順守で投稿） |
| **Shopify Community** | ["promotional overlay on image"](https://community.shopify.com/c/forums/searchpage/tab/message?q=%22promotional+overlay+on+image%22&sort_by=-topicPostDate) | 解決策の解説を中心に丁寧な回答を投稿 |
| **X (Twitter)** | [`"promotional overlay" ("merchant center" OR "google shopping")`](https://x.com/search?q=%22promotional%20overlay%22%20(%22merchant%20center%22%20OR%20%22google%20shopping%22)&f=live) | 誠実開示付きでURL案内OK |
| **X (Twitter) 日本語** | [`"プロモーション用のオーバーレイ" OR ("Merchant Center" "画像" "不承認")`](https://x.com/search?q=%22%E3%83%97%E3%83%AD%E3%83%A2%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E7%94%A8%E3%81%AE%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%AC%E3%82%A4%22%20OR%20(%22Merchant%20Center%22%20%22%E7%94%BB%E5%83%8F%22%20%22%E4%B8%8D%E6%89%BF%E8%AA%8D%22)&f=live) | 誠実開示付きでURL案内OK |

---

## 2. Reddit BAN回避・プロフィール誘導の黄金ルール

1. **Reddit プロフィール欄（Bio）の事前設定**:
   - Reddit の Profile Bio にのみ、開発者としての肩書きとURLを記載しておく：
     > *Building AdFeed Clean: Google Shopping — AI dual-feed image cleaner for Shopify & GMC (https://apps.shopify.com/adfeed-clean-google-shopping)*
2. **コメント欄では絶対に宣伝しない（100%純粋な技術支援）**:
   - リンク・アプリ名・「無料トライアル」等の文言は一切書かない。
   - 相手から「具体的にどのツールを使えばいいですか？」と返信で聞かれた場合のみ、正直に自分のアプリ（または選択肢の1つ）として答える。
3. **1日2件まで・冒頭に相手の状況への共感を1文足す**。

---

## 3. Reddit専用ドラフト（【宣伝・URL一切なし】純粋アドバイス版）

### パターンR1：セール帯・割引バッジ（SALE / 20% OFF / Free Shipping）で不承認
```text
This is one of the most frustrating catch-22s on Shopify + Google Shopping. Google's crawler strictly forbids any promo text, discount ribbons, or "Free Shipping" badges on the primary `image_link`, while removing them from your storefront usually hurts conversion rate.

Here are the 3 practical ways to fix this:
1. **Quick free check**: In GMC, go to *Products > Automations* and turn on **Automatic image improvements**. Google tries to auto-crop/erase small overlays, though it often misses larger badges.
2. **Theme CSS instead of baked-in badges**: Keep your raw Shopify product image completely clean, and render sale badges dynamically via theme HTML/CSS overlays so Google's crawler only sees the clean source photo.
3. **GMC Supplemental Feed (if you have many SKUs & want to keep images as-is)**: Keep your promo photos untouched on Shopify, host clean versions separately, and plug a **Supplemental Source (XML/TSV)** into GMC (*Settings -> Data sources -> Supplemental sources*) mapped to `shopify_US_{productId}_{variantId}` so Google overrides *only* `g:image_link` for Shopping ads.

Once the clean URLs sync in GMC (usually 24-48h), hit *Request Review* under Diagnostics and they should clear right up.
```

### パターンR2：サプライヤー画像・透かし／ロゴ／テキストが大量にある
```text
Supplier photos are notorious for triggering the "Promotional overlay on image" / watermark disapproval—especially when you have hundreds of SKUs and editing each one manually isn't realistic.

Two important Shopify details to check:
1. Google checks **both** your main product image and **variant-specific images**, so even a single variant pointing to a watermarked supplier photo will keep the item disapproved.
2. Shopify's built-in Google & YouTube app only pushes your primary Shopify media slot (it doesn't let you map a separate clean image metafield directly).

To fix this at scale without breaking your storefront or variant links, the standard approach is using a **GMC Supplemental Feed** (*Settings -> Data sources -> Supplemental sources*) mapped to your `shopify_US_{productId}_{variantId}` IDs so Google overrides only `g:image_link` with clean, watermark-free versions. Once synced, trigger a manual Fetch and click *Request Review* under Diagnostics.
```

### パターンR3：ShopifyとGMCで「別々の画像」を配信したい
```text
You can definitely keep your overlay images on your Shopify storefront while sending clean images to Google Merchant Center, though Shopify's native Google & YouTube app doesn't give you a built-in toggle for it.

The two cleanest ways to do this:
1. **Theme CSS/Metafields**: Keep the raw Shopify image clean and render badges or callouts via theme HTML/CSS instead of baking them into the JPEG/PNG.
2. **GMC Supplemental Feed**: Leave your current Shopify images as-is, generate clean versions, and plug a **Supplemental Source (XML/TSV)** into Merchant Center (*Settings -> Data sources -> Supplemental sources*) mapped to `shopify_US_{productId}_{variantId}` to override only `g:image_link`.

Wait 24-48h for the supplemental feed fetch to process, then request a review under Diagnostics.
```

---

## 4. 許可済みチャネル用ドラフト（X / `r/ShopifyApps` / 日本語X）

### パターンX1：X (Twitter) 英語向け（誠実開示あり）
```text
Dealing with GMC "Promotional overlay on image" disapprovals on Shopify? You don't have to strip sale badges from your storefront—use a GMC Supplemental XML feed to override only `g:image_link` with clean photos.

Full disclosure: I built AdFeed Clean: Google Shopping to automate this (~5s AI badge removal across all variants + auto-updating GMC XML feed, 100% non-destructive). 5 free preview tests + 14-day trial: https://apps.shopify.com/adfeed-clean-google-shopping
```

### パターンX2：X (Twitter) 日本語向け（誠実開示あり）
```text
Google Merchant Centerの「プロモーション用のオーバーレイ（画像上のテキスト・セール帯）」不承認は、GMCの「補助ソース（Supplemental sources）」にクリーン画像のXMLフィードURLを1回登録して `g:image_link` だけを上書きするのが一番確実です。

（※開発者開示）この作業を全自動化するShopify公認アプリ「AdFeed Clean: Google Shopping」を公開しました。AIが約5秒でセール帯・文字だけを消去し、GMC用XML補助フィードを自動生成します（ストア画像は100%不変）。5商品無料テスト＋14日トライアル付き: https://apps.shopify.com/adfeed-clean-google-shopping
```

### パターンX3：X (Twitter) 固定ツイート用（Before/After画像 `assets/x_pinned_before_after.png` 添付用）

**英語（グローバル向け・推奨）:**
```text
Stop choosing between storefront conversion & Google Shopping compliance. 🛑

We built AdFeed Clean: Google Shopping to keep your high-converting sale badges untouched on Shopify while AI automatically generates clean, policy-safe images for your Google Merchant Center XML Supplemental Feed in ~5s.

✅ 100% Non-destructive (1-click rollback)
✅ All variants preserved
✅ 5 free preview tests + 14-day trial

👉 https://apps.shopify.com/adfeed-clean-google-shopping
#Shopify #GoogleShopping #MerchantCenter #eCommerce
```

**日本語:**
```text
「自社ストアのSALE帯を残すとGoogle広告が落ちる」問題を、手作業ゼロで解決しました。

『AdFeed Clean: Google Shopping』は、ストア画像は1ピクセルも変えず、AIが約5秒で裏側の広告用クリーン画像＆GMC補助XMLフィードを自動生成します。

✅ 非破壊・バリアント100%保護
✅ 1クリック復元機能
✅ 5商品無料テスト＋14日間トライアル

👉 https://apps.shopify.com/adfeed-clean-google-shopping
#Shopify #Googleショッピング #EC運営
```

---

### パターンS1：`r/ShopifyApps` 向け紹介投稿（公式テンプレート完全準拠）
```text
Title: Built a Dual-Feed Shopify app to fix Google Merchant Center "Promotional overlay" disapprovals without touching storefront sale badges

Body:
Hey r/ShopifyApps! I just launched **AdFeed Clean: Google Shopping** on the Shopify App Store.

**The problem it solves:**
Merchants want "20% OFF", "Free Shipping", or seasonal sale badges on their storefront images to boost CVR, but Google Merchant Center automatically disapproves them under "Promotional overlay on image." Since Shopify's native Google & YouTube app doesn't support mapping a separate clean image metafield, stores end up manually editing hundreds of photos or losing ad traffic.

**How AdFeed Clean works:**
- Keeps storefront images & variant mappings 100% untouched (non-destructive + 1-click snapshot rollback).
- Runs background AI (Florence-2 + LaMa) via webhooks in ~5s/image to erase promo badges/text/watermarks across all variants.
- Generates an auto-updating **GMC Supplemental XML Feed URL** (`g:image_link`) you paste into Merchant Center in ~3 minutes.

There are 5 free preview tests + a 14-day free trial ($65/mo after, 500 images included). Would love any feedback from fellow Shopify builders!
Link: https://apps.shopify.com/adfeed-clean-google-shopping
```

---

## 5. リモート自動巡回＆Discord通知セットアップ（GitHub Actions）

毎日 **09:17 JST** に GitHub Actions（[community_sniping.yml](file:///Users/yusuke/antigravity/Micro-SaaS/.github/workflows/community_sniping.yml) + [snipe_community.py](file:///Users/yusuke/antigravity/Micro-SaaS/scripts/snipe_community.py)）が新着スレッドを自動収集し、Discordへ通知します。

* **自動安全ガード**: Reddit（`reddit.com`）のスレッドを検知した場合、`snipe_community.py` は自動的に **「URL・アプリ名なしの純粋技術アドバイス（Reddit規約完全準拠）」** のドラフトを生成します。X / Web 等のスレッドのみアプリURLを含むドラフトを生成します。
