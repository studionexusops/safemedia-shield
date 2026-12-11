# AdFeed Clean: コミュニティ・スナイピング実戦ドラフト集 (Reddit / Shopify Community / X)

> **作成日**: 2026-12-11  
> **目的**: Google Merchant Center（GMC）の「Promotional overlay on image」不承認で今まさに困っているマーチャントに対し、売り込み感を消しながら専門家として解決策とアプリを案内するための即戦力ドラフト集。

---

## 1. 今すぐ最新スレッドを拾う「直リンク検索ハブ」（最新順ソート済）

毎日（または隔日）10分で以下のリンクを開き、直近1週間〜1ヶ月の未解決スレッドに返信します。

| プラットフォーム | 検索クエリ（最新順） | 狙い目ペイン |
| :--- | :--- | :--- |
| **Reddit `r/shopify`** | [promotional overlay (New)](https://www.reddit.com/r/shopify/search/?q=promotional+overlay&restrict_sr=1&sort=new) | セール帯・バッジ付き画像での不承認 |
| **Reddit `r/shopify`** | [merchant center image disapproval (New)](https://www.reddit.com/r/shopify/search/?q=merchant+center+image&restrict_sr=1&sort=new) | GMC画像審査落ち全般・別画像配信の相談 |
| **Reddit `r/googleads`** | [promotional overlay on image (New)](https://www.reddit.com/r/googleads/search/?q=%22promotional+overlay%22&restrict_sr=1&sort=new) | PMax / Google Shopping 運用者の切実な相談 |
| **Reddit `r/PPC`** | [merchant center overlay shopify (New)](https://www.reddit.com/r/PPC/search/?q=promotional+overlay+shopify&restrict_sr=1&sort=new) | 代理店・PPC担当者（1件で複数クライアント獲得のチャンス） |
| **Shopify Community** | ["promotional overlay on image"](https://community.shopify.com/c/forums/searchpage/tab/message?q=%22promotional+overlay+on+image%22&sort_by=-topicPostDate) | Shopify公式フォーラムの最新質問 |
| **X (Twitter)** | [`"promotional overlay" ("merchant center" OR "google shopping")`](https://x.com/search?q=%22promotional%20overlay%22%20(%22merchant%20center%22%20OR%20%22google%20shopping%22)&f=live) | リアルタイムで嘆いているストアオーナー |
| **X (Twitter) 日本語** | [`"プロモーション用のオーバーレイ" OR ("Merchant Center" "画像" "不承認")`](https://x.com/search?q=%22%E3%83%97%E3%83%AD%E3%83%A2%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E7%94%A8%E3%81%AE%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%AC%E3%82%A4%22%20OR%20(%22Merchant%20Center%22%20%22%E7%94%BB%E5%83%8F%22%20%22%E4%B8%8D%E6%89%BF%E8%AA%8D%22)&f=live) | 国内Shopify / EC運用者 |

---

## 2. スパム認定・BANを防ぐ「黄金ルール」

1. **9割は純粋な解決策、1割だけアプリ紹介（Disclosure必須）**:
   - 必ず「まず無料・手動でできる対処法（GMC Automatic Image Improvements や追加画像スロットへの移動、補助フィードの仕組み）」を丁寧に説明し、最後に *「Full disclosure: I built a Shopify app for this...」* と正直に添える。Redditでは開発者本人の誠実な開示が最も好感を持たれます。
2. **1日2〜3件・文面を必ず少しカスタマイズ**:
   - 相手の商品名・状況（ドロップシッピングなのか、セール帯なのか、カスタム名入れ商品なのか）に冒頭1行で触れる。
3. **リンクは確定済みの公開URL（`https://apps.shopify.com/adfeed-clean-google-shopping`）をそのまま使用**。

---

## 3. シチュエーション別・実戦返信ドラフト（Web調査で判明した5大ペイン対応）

### パターン1：セール帯・割引バッジ（SALE / 20% OFF / Free Shipping）で不承認
*最も多い王道ケース。「自社ストアのCVRは落としたくないがGoogleで落ちる」ジレンマに刺さる返信。*

```text
This is one of the most frustrating catch-22s on Shopify + Google Shopping. Google's crawler strictly forbids any promo text, discount ribbons, or "Free Shipping" badges on the primary `image_link`, while removing them from your storefront usually hurts conversion rate.

Here are the 3 practical ways people fix this:
1. **Quick free check**: In GMC, go to *Products > Automations* and turn on **Automatic image improvements**. Google tries to auto-crop/erase small overlays, though it often misses larger badges or crops awkwardly.
2. **Manual split**: Upload a clean photo as your 1st Shopify image and move the badge/lifestyle photo to slot #2 (`additional_image_link`), or render sale badges via theme CSS instead of baking them into the JPEG/PNG.
3. **Supplemental Feed (Best if you have many SKUs & want to keep storefront images as-is)**: Keep your promo photos untouched on Shopify, host clean versions separately, and plug a **Supplemental Source (XML/TSV)** into GMC that overrides *only* `g:image_link` per variant ID.

Full disclosure: I actually built a Shopify app (**AdFeed Clean: Google Shopping**) to automate option #3 because doing it manually in Photoshop was a nightmare. Whenever you upload/update a product, AI strips only the promo badges/text in ~5s (keeping your storefront 100% untouched) and generates a ready-to-paste GMC Supplemental XML feed URL covering all variants.

There are 5 free preview tests + a 14-day trial if you want to see how it handles your flagged SKUs: https://apps.shopify.com/adfeed-clean-google-shopping

Once the clean URLs sync in GMC (usually 24-48h), hit *Request Review* under Diagnostics and they should clear right up!
```

---

### パターン2：サプライヤー画像・ドロップシッピングの透かし／ロゴ／テキストが大量にある
*「数百商品にサプライヤーのロゴや中国語・英語テキストが入っていて手作業で直せない」ケース。*

```text
Supplier photos are notorious for triggering the "Promotional overlay on image" / watermark disapproval—especially when you have hundreds of SKUs and editing each one in Photoshop isn't realistic.

Two things to keep in mind for Shopify:
- Google checks **both** your main product image and **variant-specific images**, so even one variant pointing to a watermarked supplier photo will keep the item disapproved.
- Shopify's built-in Google & YouTube app doesn't let you map a different image metafield directly, so the cleanest way to override images at scale is via a **Google Merchant Center Supplemental Feed** (Data Sources -> Supplemental Sources) mapped to your `shopify_US_{productId}_{variantId}` IDs.

Full disclosure: I built a Shopify app called **AdFeed Clean: Google Shopping** specifically for this workflow. Instead of overwriting your Shopify store media (or breaking variant image links), it runs AI inpainting in the background across all variants to remove watermarks/badges/text and outputs an auto-updating GMC Supplemental XML feed URL you just paste into Merchant Center once. It also keeps 1-click snapshots so nothing can ever break your store.

You can test it on 5 products for free (plus a 14-day trial) to see if it cleans your supplier watermarks cleanly: https://apps.shopify.com/adfeed-clean-google-shopping
```

---

### パターン3：Googleの「Automatic Image Improvements」をONにしても直らない
*「Googleの自動画像改善を試したが消えない／不承認のまま」という相談。*

```text
Yeah, Google's "Automatic image improvements" is pretty hit-or-miss—it handles tiny corner watermarks occasionally, but it almost always fails on full-width sale banners, bold discount badges, or multi-variant images.

To reliably clear the disapproval without gutting your storefront photos, you'll need to feed GMC a clean `g:image_link` via a **Supplemental Feed** (since Shopify's native Google & YouTube app only pushes the primary media slot).

Full disclosure: I'm the developer of **AdFeed Clean: Google Shopping** on the Shopify App Store. We built an AI pipeline (Florence-2 + LaMa inpainting) that specifically targets promotional overlays, ribbons, and text badges while preserving the product itself—then serves those clean images through a ready-to-use GMC Supplemental XML feed URL (100% non-destructive to your storefront and variant links).

Happy to let you test 5 of your stubborn SKUs for free right inside the app (no credit card needed for the canary test): https://apps.shopify.com/adfeed-clean-google-shopping. After connecting the supplemental XML feed in GMC, trigger a manual Fetch and click *Request Review*.
```

---

### パターン4：ShopifyとGoogle Merchant Centerで「別々の画像」を配信したい
*「ストアでは装飾画像・文字入り画像を見せたいが、Google Shoppingだけ白抜きにしたい」という明確なニーズ。*

```text
You're right that Shopify's official Google & YouTube channel doesn't give you a native toggle to send a different image to Google vs. your storefront.

The standard way agencies handle this without paying for heavy enterprise feed tools like Feedonomics is:
1. Keep your high-converting images as the main images on Shopify.
2. Add a **Supplemental Source** in Google Merchant Center (under *Settings -> Data sources -> Supplemental sources*) that maps each `g:id` (`shopify_US_{productId}_{variantId}`) to a clean `g:image_link`. GMC will automatically override only the image for Shopping ads while leaving your storefront alone.

Full disclosure: I built **AdFeed Clean: Google Shopping** to automate both halves of this—AI automatically generates the clean ad-only image for every variant whenever you update a product, stores it in a metafield, and hosts the live GMC Supplemental XML feed URL for you to paste into Merchant Center in ~3 minutes.

It has 5 free preview tests + a 14-day free trial if you want to give it a spin: https://apps.shopify.com/adfeed-clean-google-shopping
```

---

### パターン5：日本語圏（X / Shopifyコミュニティ日本版）向け返信ドラフト

```text
Google Merchant Centerの「プロモーション用のオーバーレイ（画像上のテキスト・セール帯）」不承認、本当に厄介ですよね…。
Shopify標準の「Google & YouTube」チャネルだと自社ストア用とGoogle広告用で別の画像を指定できないため、次の手順（補助フィード方式）で解決するのが一番確実です：

1. 自社ストアのメイン画像（セール帯・送料無料バッジ付き）はそのまま維持
2. 広告用の白抜きクリーン画像を別URLで用意
3. GMCの「データソース ＞ 補助ソース（Supplemental sources）」にXML/TSVフィードURLを1回登録し、広告用の `g:image_link` だけを上書き

（※宣伝恐縮ですが）この作業を手作業ゼロで自動化するShopify公認アプリ「AdFeed Clean: Google Shopping」を開発・公開しました。商品を登録すると裏側のAIが約5秒でセール帯・文字だけを消去し、GMCに貼るだけのXML補助フィードを自動生成します（自社ストア画像・バリアント紐付けは一切変更しません）。

5商品の無料プレビュー枠＋14日間無料トライアルがありますので、審査落ち商品でお試しいただければ幸いです！
https://apps.shopify.com/adfeed-clean-google-shopping
```

---

## 4. リモート自動巡回＆Discord通知セットアップ（GitHub Actions）

PCを閉じていても、毎朝 **09:00 JST** に GitHub Actions（[community_sniping.yml](file:///Users/yusuke/antigravity/Micro-SaaS/.github/workflows/community_sniping.yml) + [snipe_community.py](file:///Users/yusuke/antigravity/Micro-SaaS/scripts/snipe_community.py)）が新着スレッドを自動収集し、個別カスタム返信ドラフトをDiscordへ通知します。

### 設定手順（所要5分）

1. **Google Alerts の RSS URL を作成（推奨・ブロック回避）**:
   * [Google Alerts](https://www.google.com/alerts) を開き、以下のクエリでアラートを作成（オプションを表示 ➔ 配信先を **「RSSフィード」** に変更）：
     * `"promotional overlay" "merchant center"`
     * `"promotional overlay on image" shopify`
     * `"プロモーション用のオーバーレイ" "Merchant Center"`
   * 作成後、RSSアイコンを右クリックしてリンクURLをコピー。
2. **GitHub リポジトリの Secrets に登録**（GitHub ➔ `Settings` ➔ `Secrets and variables` ➔ `Actions`）：
   * `DISCORD_ALERT_WEBHOOK_URL` *(必須)*: Discord の Webhook URL
   * `GOOGLE_ALERTS_RSS_URLS` *(推奨)*: コピーした Google Alerts RSS URL（複数ある場合は改行またはカンマ区切り）
   * `GEMINI_API_KEY` *(任意・推奨)*: Google AI Studio の Gemini API キー（未設定時は組み込みテンプレートに自動フォールバック）
3. **手動テスト実行**:
   * GitHub の **Actions** タブ ➔ **Remote Community Sniping** ➔ **Run workflow** で即時テスト可能（`dry_run: true` で通知なしテストも可）。
