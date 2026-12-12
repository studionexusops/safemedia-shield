# AdFeed Clean: Google Shopping — Go-To-Market (GTM) & Merchant Acquisition Playbook

> **最終更新日**: 2026-12-11 (v2.0 — GMC XML補助フィード・ハイブリッド課金・オンボーディングシーケンス完全準拠版)  
> **対象アプリ**: AdFeed Clean: Google Shopping (Shopify App Store 審査通過済)

本ドキュメントは、**AdFeed Clean: Google Shopping** のShopify App Store公開直後から、**「待っているだけでは増えない（レビュー0件の壁）」** を打破し、キルスイッチ基準（リリース後60日で20社インストール・有料課金転換）を突破するための実践的営業・マーケティング・オンボーディング行動計画です。

---

## 1. 現実認識：なぜ初期アプリは「待ち」では0インストールなのか？

1. **レビューゼロの壁（Cold Start問題）**:
   - Shopify App Storeでは、レビューが0件の新規アプリは検索順位が下位に置かれ、マーチャントも月額 \$65 の有料アプリを警戒して自発的にはインストールしません。
   - **「最初の5件の★5レビュー」** を獲得した瞬間から、Shopifyの推薦アルゴリズムと検索CVRが劇的に改善し、オーガニック流入とApp Store広告が機能し始めます。
2. **勝負は「ピンポイントのアウトバウンド（今困っている人を直接助ける）」**:
   - 不特定多数への広告ではなく、「今まさにGoogle Merchant Centerで *Promotional overlay on image* の不承認を食らっているマーチャント」および「クライアントのGMC審査落ちに悩む代理店」を狙い撃ちにして直接解決策を提示します。

---

## 2. 最新プロダクト訴求ポイント（営業・案内の正確な仕様）

営業トークやコミュニティ返信で**必ず正確に伝えるべき最新仕様**は以下の通りです：

* **GMC連携の決定打（3分完了・公式アプリ制約を突破）**:
  * Shopify標準の「Google & YouTube」アプリはカスタムメタフィールドの画像マッピングに対応していません。
  * AdFeed Clean は、各商品の親＋全バリアントのクリーン画像を生成してメタフィールド（`safemedia.clean_ad_image_url`）に保存すると同時に、**Google Merchant Center 準拠の RSS 2.0 XML 補助フィードURL（`/api/feed-preview.xml?token=...`）** を自動生成・常時更新します。
  * マーチャントは **GMCの「補助データソース（Supplemental Source）」にXML URLを1回貼るだけ（3分）** で、自社ストアのセール帯画像を1ピクセルも変えずに、Google Shoppingの `g:image_link` だけをクリーン画像に自動差し替えできます。
* **透明で安心なハイブリッド料金体系**:
  * **5件の無料カナリアプレビュー枠**（課金前・リスクゼロでAI品質とバリアント保護を確認）
  * **14日間無料トライアル**（最大50枚まで本番カタログ同期を検証可能）
  * **有料プラン**: 月額 **\$65 USD（約9,800円）** / 月間 **500枚** まで追加費用なし（501枚目以降は \$0.05/枚、想定外の請求を防ぐ **月間請求上限 \$100** セーフティキャップ付き）
* **絶対にストアを壊さないフェイルセーフ設計**:
  * 非破壊（元画像不変）、全バリアント紐付け100%保護、1クリック・タイムマシン復元、緊急サーキットブレーカー完備。

---

## 3. 3大獲得チャネルと行動計画

### チャネル 1: コミュニティ支援 ＆ 合法プロモーション（Reddit対策済）
* **Reddit (`r/shopify`, `r/googleads`, `r/PPC`) — 【宣伝・URL貼付は規約違反のため厳禁】**:
  * これらのSubredditは自己宣伝（Self-Promotion）にZero Tolerance（即BAN）ポリシーを採用しています。
  * **安全な立ち回り（プロフィール誘導型）**: コメント欄には **アプリ名・URL・無料トライアル案内を一切書かず、100%純粋な技術解決策（GMC補助フィードの仕組み等）のみ** を回答します。自分のRedditプロフィール欄（Bio）にのみアプリURLを記載し、興味を持った人がプロフィール経由で訪れるのを待ちます（相手から「どのツールを使えばいい？」と質問された場合のみ回答）。
* **プロモーション許可コミュニティ & X (Twitter)**:
  * **`r/ShopifyApps`**: Shopifyアプリ開発者向けの紹介投稿が許可されているコミュニティ（ルールに沿って紹介）。
  * **X (Twitter)**: 検索から困っている投稿を見つけて誠実な解決策＋アプリ案内を返信可能。
* **SEO記事 / YouTube（検索からの受け皿）**:
  * *"How to fix GMC promotional overlay without removing Shopify sale badges"* 等の検索意図に対し、解説記事・3分デモ動画を公開してGoogle検索経由の自然流入を獲得します。
※シチュエーション別の最新ドラフト集は [COMMUNITY_OUTREACH_DRAFTS.md](file:///Users/yusuke/antigravity/Micro-SaaS/docs/COMMUNITY_OUTREACH_DRAFTS.md) を参照してください。

### チャネル 2: Shopify制作会社・Google広告代理店パートナーシップ（レバレッジ ★★★★★）
マーチャント1社ずつではなく、**「Eコマース顧客を10〜50社抱えるShopify専門制作会社・広告代理店」** にアプローチします（ターゲット一覧は [OUTREACH_TARGETS.md](file:///Users/yusuke/antigravity/Micro-SaaS/docs/OUTREACH_TARGETS.md)）。
* **代理店のペイン**: クライアントは「売上を伸ばすためにSALE帯や送料無料バナーを画像に入れたい」と要求するが、そのまま流すとGoogle広告が止まる。デザイナーに2パターン作らせる工数・コストも限界。
* **提案価値**: 「クライアントの装飾画像を維持したまま、GMCの補助フィードURLを1回登録するだけで画像審査落ちをゼロにする自動化ツール（エージェンシー向けテスト枠あり）」。

### チャネル 3: 実店舗「Before/After見本付き」ピンポイント営業（返信率 ★★★★★）
セール帯・割引バッジを商品メイン画像に入れているShopifyストアを特定し、文章だけの営業ではなく **「御社の商品画像1枚をAIで白抜きしたBefore/After比較画像」** を添えてDM/メールを送ります。

---

## 4. 実践用メッセージ・アプローチテンプレート集

> **公開URL（確定済）**: `https://apps.shopify.com/adfeed-clean-google-shopping`（すべてのテンプレートに反映済み）

### テンプレート A-1: Reddit (`r/shopify`, `r/googleads`, `r/PPC`) 用（宣伝・URL一切なし / 規約完全準拠）
**目的**: BANリスクをゼロにし、純粋な専門家としてカルマと信頼を獲得する（アプリURLはRedditプロフィールBioにのみ記載）。

```text
This is one of the most frustrating catch-22s on Shopify + Google Shopping. Google's crawler strictly forbids any promo text, discount ribbons, or "Free Shipping" badges on the primary `image_link`, while removing them from your storefront usually hurts conversion rate.

Here are the 3 practical ways to fix this without ruining your storefront UX:
1. **Quick free check**: In GMC, go to *Products > Automations* and turn on **Automatic image improvements**. Google tries to auto-crop/erase small overlays, though it often misses larger badges.
2. **Theme CSS instead of baked-in images**: Keep your raw Shopify product image completely clean, and render sale badges dynamically via theme HTML/CSS overlays.
3. **GMC Supplemental Feed (if you have many SKUs & want to keep images as-is)**: Keep your promo photos untouched on Shopify, host clean versions separately, and plug a **Supplemental Source (XML/TSV)** into GMC (*Settings -> Data sources -> Supplemental sources*) mapped to `shopify_US_{productId}_{variantId}` so Google overrides *only* `g:image_link` for Shopping ads.

Once the clean URLs sync in GMC (usually 24-48h), hit *Request Review* under Diagnostics and they should clear right up.
```

---

### テンプレート A-2: X (Twitter) 等・宣伝が許可された場での返信（英語）
**目的**: 売り込み感を消し、専門家としての解決策と誠実な開示（Full disclosure）を添えてアプリを案内する。

```text
Hey there! I saw you're dealing with the Google Merchant Center "Promotional overlay on image" disapproval.

This is super common when sale badges ("20% OFF", "Free Shipping"), supplier watermarks, or text overlays are baked into your main Shopify product photos. Stripping them from your storefront hurts conversion rate, and Shopify's native Google & YouTube app doesn't let you map a separate image metafield directly.

The cleanest workaround without redesigning your whole catalog is a "Dual-Feed" setup using a GMC Supplemental Feed:
1. Keep your high-converting promotional images untouched on your Shopify storefront.
2. Generate clean, policy-compliant versions of those images in the background (matching every variant ID).
3. Plug a supplemental RSS/XML feed URL into Google Merchant Center (Data Sources -> Supplemental Sources) so Google overrides ONLY `g:image_link` for Shopping ads.

We actually just launched a Shopify app called "AdFeed Clean: Google Shopping" built specifically to automate this end-to-end:
- AI automatically erases promo badges/text/watermarks in ~5 seconds via webhook whenever you add/update products.
- Generates a ready-to-paste GMC Supplemental XML feed URL (covering all variants) + stores clean URLs in a private metafield (`safemedia.clean_ad_image_url`).
- 100% non-destructive (never touches storefront images or variant links, with 1-click snapshot rollback).

It includes 5 free preview tests + a 14-day free trial (up to 50 images) if you want to test it on your disapproved items risk-free: https://apps.shopify.com/adfeed-clean-google-shopping

Happy to help walk you through connecting the supplemental feed in GMC if needed!
```

---

### テンプレート B: 日本のShopifyマーチャント向けコールドメール / 問い合わせフォーム
**目的**: 自社ストアのセール画像を活かしながら、GMC補助フィード連携でGoogle広告の審査落ちをゼロにする価値を端的に伝える。

```text
件名: 【貴社ストアのGoogle広告画像審査について】セール帯を残したまま広告ポリシー違反を自動回避する新手法のご案内

〇〇ストア 運営ご担当者様
（または ご代表者様）

突然のご連絡にて失礼いたします。
Shopifyマーチャント向けにGoogle広告画像最適化アプリを開発・提供しております、AdFeed Clean開発チームの〇〇と申します。

貴社ストア（ [ストアURL] ）の魅力的な商品展開とセールバナー画像を拝見し、ご連絡差し上げました。

現在、Googleショッピング広告（PMax / Google Merchant Center）では、「20%OFF」「送料無料」「SALE」などの文字や帯がついた商品画像をメイン画像に設定していると、【プロモーション用のオーバーレイ（ポリシー違反）】として広告が不承認・配信停止になるケースが急増しております。

しかし、自社ストアの商品画像からセール帯を外してしまうとサイト上の購入率（CVR）が低下してしまい、かといって自社用・広告用の2種類を毎回手作業で作り分けるのも大きな負担となります。

Shopify公認アプリ『AdFeed Clean: Google Shopping』は、このジレンマを「手作業ゼロ」で解決いたします：

1. 【自社ストアは装飾付きのまま】: 高い購入率を生むセール帯やバッジは1ピクセルも変更せず維持。
2. 【広告用にはAIが自動白抜き】: Shopifyに商品を登録・更新するだけで、AIが約5秒で文字・帯・透かしを自動消去（全バリアント対応）。
3. 【GMCへ3分で自動連携】: アプリが自動発行する「Google Merchant Center用 補助フィードURL（XML）」をGMCに1回登録するだけで、広告画像だけが常にクリーンな状態へ自動上書きされます。
4. 【完全非破壊＆1クリック復元】: 元画像やバリアント紐付けを一切壊さず、万一の際も1クリックで即座に元へ戻せます。

現在、Shopify App Storeにて「5商品の無料テスト枠」および「14日間の無料トライアル（最大50枚）」をご提供しております（本契約も月額$65・月500枚内包で安心してご利用いただけます）。

▼ Shopify App Store アプリ詳細ページ
https://apps.shopify.com/adfeed-clean-google-shopping

もしよろしければ、Google Merchant Centerの補助フィード設定まで無料（オンライン15分程度）で並走サポートさせていただきます。
貴社の広告配信の安定化と売上拡大にお役立ていただければ幸いです。

--------------------------------------------------
AdFeed Clean サポートチーム
[署名・連絡先]
--------------------------------------------------
```

---

### テンプレート C: Shopify構築会社・Google広告代理店向けパートナー提案（日本語）
**目的**: 代理店の制作・運用負担を減らし、クライアント満足度を上げる協業提案。

```text
件名: 【制作・広告運用工数を削減】ShopifyクライアントのGoogle広告画像審査落ちをゼロにする自動化ツールの協業のご提案

〇〇株式会社
パートナーアライアンス / 広告運用ご担当者様

突然のご連絡にて失礼いたします。
Shopify公認アプリ『AdFeed Clean: Google Shopping』を開発・運営しております、〇〇と申します。

貴社が手掛けられているShopify構築実績および広告運用サービスを拝見し、貴社のクライアントワークにおける「画像二重管理の手間」と「Google Merchant Centerの画像ポリシー違反（Promotional Overlay）による審査落ちリスク」を劇的に解消できるツールとしてご案内したくご連絡いたしました。

■ 多くの代理店様・制作会社様が直面する課題：
・クライアントは「ECサイト上のメイン画像にSALE帯やバッジを入れたい」と要望する。
・しかし、そのままGoogleショッピング（PMax）に流すとポリシー違反で広告停止になり、成果が悪化する。
・Shopify標準の「Google & YouTube」チャネルでは別画像のメタフィールド指定ができず、デザイナーが2種類の画像を手動管理する膨大な工数が発生している。

■ 『AdFeed Clean』が提供する解決策：
・クライアントがShopifyに装飾入り画像を通常通りアップロードするだけで、裏側のAIが約5秒で文字・帯・透かしを自動消去（全バリアント対応）。
・アプリが **GMC準拠のXML補助フィードURL** を自動生成するため、GMCの補助データソースに1回登録するだけで、自社ストアの画像を1ピクセルも変えずに広告用画像のみをクリーン画像へ自動差し替え。
・バリアント紐付けの完全保護、1クリック復元、緊急停止スイッチを完備し、クライアントのストアを壊すリスクはゼロ。

貴社のクライアントストアに導入いただくことで、クリエイティブ制作工数を削減しながら、セール時期の突発的な広告停止リスクを完全に遮断できます。

もしご興味をお持ちいただけましたら、代理店様向けの検証用テスト枠や、実際の挙動デモ（15分程度）のご案内をさせていただければ幸いです。

▼ Shopify App Store アプリ詳細ページ
https://apps.shopify.com/adfeed-clean-google-shopping

--------------------------------------------------
AdFeed Clean アライアンス担当
[署名・連絡先]
--------------------------------------------------
```

---

### テンプレート D: 海外（米国・英国）Shopify/PPCエージェンシー向けパートナー提案（英語）
**目的**: 英語圏のAgency OwnerやHead of Paid Searchに30秒で刺さる、超短文・Benefit-Firstのコールドメール。

```text
Subject: Automating Google Merchant Center "promotional overlay" fixes for your Shopify clients

Hi [Name or "Team"],

Quick question: Do your Shopify eCommerce clients ever insist on putting sale badges, discount ribbons, or "30% OFF" overlays on their product images—only to get flagged by Google Merchant Center for "Promotional overlay on image"?

Stripping those badges from their store hurts on-site CVR, and Shopify's native Google & YouTube app doesn't let you swap out image URLs cleanly.

We just launched a Shopify-approved app built specifically for this:
👉 AdFeed Clean: Google Shopping

How it saves your team hours every week:
1. Zero manual editing: Merchants upload promo images as normal. Our background AI removes badges/text/watermarks across all variants in ~5s.
2. Ready-to-paste GMC Supplemental XML Feed: Paste one auto-updating XML URL into Merchant Center's Supplemental Sources—clean images go to Google Shopping while high-converting badges stay untouched on the storefront.
3. 100% Non-destructive: Never mutates master images or breaks variant IDs; includes 1-click snapshot rollback.

Pricing is a flat $65/mo (includes 500 images/mo) with a 14-day free trial. We're also offering complimentary agency sandbox access and direct onboarding support for media buyers.

Open to a quick 3-minute walkthrough video or a test sandbox for one of your clients?

Best regards,

[Your Name]
Founder, AdFeed Clean
https://apps.shopify.com/adfeed-clean-google-shopping
```

---

## 5. 初期顧客オンボーディング＆「最初の★5レビュー5件」獲得シーケンス

インストール検知（Phase 0の通知機能）を受けたら、以下の4通シーケンスで手動コンシェルジュ対応を徹底します。

| タイミング | 目的 | アクション（日英対応） |
| :--- | :--- | :--- |
| **Day 0**<br>*(インストール24h以内)* | **初回感動（Aha!体験）の創出** | ウェルカムメール送付。「まずは1商品で無料カナリアテストを試し、GMC補助フィード設定が必要なら15分無料でサポートします」と案内。 |
| **Day 3**<br>*(未同期の場合)* | **離脱防止・詰まり解消** | 「カナリアテストやGMCへのXML URL登録でつまずいている点はありませんか？」と1行フォロー。 |
| **Day 7〜10**<br>*(審査通過・同期完了後)* | **★5レビュー獲得（黄金タイミング）** | クリーン画像生成＆GMC承認が完了した瞬間に、レビュー依頼リンクを送付。 |
| **Day 12**<br>*(トライアル終了2日前)* | **有料転換の安心感担保** | 14日間の実績（処理枚数・保護されたバリアント数）を報告し、質問があれば即対応する旨を伝える。 |

### レビュー依頼テンプレート（英語 / 日本語）

**English:**
```text
Subject: Quick favor? (Glad your Google Shopping images are clean!)

Hi [Name],

So glad to hear AdFeed Clean got your promotional overlay issues sorted out smoothly!

Since we just launched on the Shopify App Store, early reviews make a huge difference in helping other merchants find us. If you have 30 seconds, would you mind leaving a quick honest review about your experience?

👉 Leave a review here: https://apps.shopify.com/adfeed-clean-google-shopping#modal-show=WriteReviewModal

Even 1-2 sentences about how it helped with Google Merchant Center or saved your team time would mean the world to us.

Thanks again for being one of our founding merchants!
[Your Name]
```

**日本語:**
```text
件名: 【お礼とお願い】Googleショッピングの画像連携が無事完了しましたでしょうか？

〇〇様

AdFeed Cleanをご利用いただきありがとうございます！
クリーン画像の生成およびGoogle Merchant Centerとの連携がお役に立てておりましたら大変嬉しく思います。

公開したばかりのアプリのため、もしよろしければ30秒ほどお時間をいただき、Shopify App Storeに率直なご感想（1〜2行でも構いません）をレビューとしてご投稿いただけないでしょうか？

▼ レビュー投稿ページ
https://apps.shopify.com/adfeed-clean-google-shopping#modal-show=WriteReviewModal

初期ユーザー様からの温かいお声が、今後の機能改善および開発チームの最大の励みになります。
引き続き何かお困りのことがあればいつでもお気軽にご返信ください！
```

---

## 6. Google Merchant Center 連携マニュアル（マーチャント配布用・最新XML補助フィード方式）

マーチャントがアプリをインストールした後に3分で連携を完了できるよう、以下の最新ガイドを案内します。

### ステップ1: AdFeed Clean でクリーン画像を生成
1. Shopify管理画面から **AdFeed Clean: Google Shopping** を開きます。
2. まず **Step 2: Canary Test（無料サンプルテスト）** で1商品を試し、自社ストア画像が変わっていないことと、AIクリーン画像の品質を確認します。
3. 問題なければ **14日間無料トライアル** を開始し、**Full Catalog Batch Sync** で既存商品のクリーン画像を一括生成します（以降は商品登録・更新のたびにWebhookで自動処理されます）。

### ステップ2: Google Merchant Center（GMC）へ XML補助フィードを登録（所要3分）
1. AdFeed Clean ダッシュボードの **「Channel Distribution Status」** パネルから、**`RSS XML Feed`** のURL（`https://.../api/feed-preview.xml?shop=...&token=...`）をコピーします。
2. **Google Merchant Center（Merchant Center Next）** を開き、左メニューから **「設定（歯車アイコン）」➔「データソース（Data sources）」** を開きます。
3. **「補助ソース（Supplemental sources）」** タブをクリックし、**「補助商品データを追加（Add supplemental product data）」** を選択します。
4. 入力方法で **「ファイルから商品を追加（Add products from a file）」➔「ファイルへのリンクを入力（Enter a link to your file）」** を選び、ステップ1でコピーした XML URL を貼り付けます。
5. 取得スケジュールを **「毎日（Daily）」** に設定し、既存のメイン商品データソース（ShopifyのGoogle & YouTubeチャネル）に紐づけて保存します。
6. 初回取得（Fetch now）を実行すると、全バリアントの `g:id` に一致する商品の **`g:image_link` のみがクリーン画像へ自動上書き** されます。

### ステップ3: 審査リクエスト（既に不承認の商品がある場合）
1. GMC の **「商品（Products）」➔「要対応（Needs attention）」** を開きます。
2. 対象商品の画像がクリーン画像に更新されていることを確認し、**「審査をリクエスト（Request review）」** をクリックします（通常24〜72時間以内に承認されます）。

*(※Simprosys、DataFeedWatch、Feedonomics、Meta Catalog（Facebook & Instagram）等をお使いの場合は、XML/JSONフィードURLまたはカスタムメタフィールド `safemedia.clean_ad_image_url` を指定することで同様に即座に連携可能です。)*
