# Staging Environment Setup & Operations Guide

本番環境（`safemedia-shield-worker` / [shopify.app.toml](file:///Users/yusuke/antigravity/Micro-SaaS/shopify.app.toml)）を審査中・運用中に触れずに安全に開発・検証を行うためのステージング環境手順書です。

## 構成概要

| コンポーネント | 本番 (Production) | ステージング (Staging) |
| :--- | :--- | :--- |
| **Shopify App 設定** | `shopify.app.toml` | `shopify.app.staging.toml` |
| **Cloudflare Worker** | `safemedia-shield-worker` | `safemedia-shield-worker-staging` |
| **Cloudflare R2** | `safemedia-snapshots` | `safemedia-snapshots-staging` |
| **RunPod Serverless** | 共有 (`RUNPOD_ENDPOINT_ID`) | 共有 (`RUNPOD_ENDPOINT_ID`) |
| **課金モード** | `BILLING_TEST_MODE = "false"` | `BILLING_TEST_MODE = "true"` |
| **セキュリティ厳格さ** | `ENVIRONMENT = "production"` | `ENVIRONMENT = "production"` (本番同等) |

> [!NOTE]
> `src/` のコードは本番・ステージングで完全に共通です。`[env.staging]` に `ENVIRONMENT = "production"` と `BILLING_TEST_MODE = "true"` を設定することで、OAuth / HMAC / BOLA 検証を本番と同等に厳格に保ったまま、課金のみテストモードで動作します。

---

## 初回セットアップ手順（ユーザー作業）

### 1. Shopify Partner Dashboard でステージング用アプリを作成
1. [Shopify Partner Dashboard](https://partners.shopify.com/) にログインし、**Apps > Create app > Create app manually** を選択。
2. アプリ名: `AdFeed Clean (Staging)` などで作成。
3. 発行された **Client ID** と **Client secret** を控える。
4. 以下の 2 ファイルのプレースホルダーを差し替える：
   - `shopify.app.staging.toml` の `client_id = "<STAGING_SHOPIFY_CLIENT_ID>"`
   - `cloudflare_worker/wrangler.toml` の `[env.staging.vars]` 内 `SHOPIFY_API_KEY = "<STAGING_SHOPIFY_API_KEY>"`

### 2. Cloudflare R2 バケット作成とシークレット登録
`cloudflare_worker/` ディレクトリで以下を実行します：

```bash
# 1. ステージング用 R2 バケットを作成
npx wrangler r2 bucket create safemedia-snapshots-staging

# 2. ステージング用 Worker にシークレットを登録
npx wrangler secret put SHOPIFY_API_SECRET --env staging
npx wrangler secret put SHOPIFY_WEBHOOK_SECRET --env staging
npx wrangler secret put RUNPOD_API_KEY --env staging
npx wrangler secret put ADMIN_API_SECRET --env staging
```
> ※ `SHOPIFY_API_SECRET` と `SHOPIFY_WEBHOOK_SECRET` には、手順 1 で作成したステージングアプリの **Client secret** を入力してください（`RUNPOD_API_KEY` と `ADMIN_API_SECRET` は本番と同じ値または任意の検証用シークレットを設定）。

### 3. ステージング環境へ初回デプロイ
```bash
# Worker のデプロイ
cd cloudflare_worker
npm run deploy:staging

# Shopify アプリ設定（URL・Webhook）の反映
cd ..
shopify app deploy --config staging
```

### 4. 開発ストアへのインストール
Partner Dashboard の `AdFeed Clean (Staging)` アプリ画面から **Select store** で開発ストア（審査用ストアと分離したい場合は新規作成した開発ストア）にインストールして動作確認を行います。

---

## 日常の開発・リリースフロー

1. **ステージングで検証**:
   ```bash
   cd cloudflare_worker
   npm run typecheck && npm test
   npm run deploy:staging
   ```
2. **本番へ昇格（審査通過後・メンテナンス時）**:
   `git diff` で `src/` 以外の本番設定が意図せず変わっていないことを確認したうえで実行：
   ```bash
   cd cloudflare_worker
   npm run deploy
   ```
