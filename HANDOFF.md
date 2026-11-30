# HANDOFF.md - SafeMedia Shield (Micro-SaaS) 復旧・環境構築ガイド

本ドキュメントは、MacBook 故障時等に別環境（Windows WSL2 Ubuntu 等）の Antigravity がこのリポジトリをクローンして即座に開発・テストを再開するための復旧手順書です。

---

## 1. プロジェクト概要 & 技術スタック

- **概要**: SafeMedia Shield for Shopify（Cloudflare Workers ゲートウェイ + RunPod Serverless AIクリーンアップ + Cloudflare R2 スナップショット）
- **システム設計書**: 詳細仕様は `docs/SYSTEM_DESIGN.md` を参照
- **必須ランタイム（MacBook 実環境基準）**:
  - **Node.js**: `v22.22.2`（Cloudflare Worker 用）
  - **Wrangler**: `^3.50.0`（`cloudflare_worker/package.json` の devDependencies）
  - **TypeScript**: `^5.4.5`
  - **Python**: `3.9.6`（`runpod_worker` / ルート `.venv`。WSL2 では `uv` 等で Python 3.9〜3.11 仮想環境を作成）
  - **Shopify CLI**: `5.1.0`（グローバル `@shopify/cli`）

---

## 2. 必須のシステム依存パッケージ

### Windows (WSL2 Ubuntu)
```bash
sudo apt update && sudo apt install -y git curl build-essential gh jq
# fnm で Node.js v22.22.2 を導入
curl -fsSL https://fnm.vercel.app/install | bash
fnm install 22.22.2 && fnm default 22.22.2
npm install -g @shopify/cli

# Python 仮想環境ツール (uv)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## 3. 機密情報・設定ファイル・大容量アセットの配置手順

### 3.1 MEGA 同期フォルダからの設定配置
`cloudflare_worker/wrangler.toml`（および利用時の `.dev.vars`）の実体は MEGA（`BCP_Secrets/Micro-SaaS/cloudflare_worker/`）に保存されています。

- **MacBook（シンボリックリンク）**:
  ```bash
  ln -s ~/MEGA/BCP_Secrets/Micro-SaaS/cloudflare_worker/wrangler.toml cloudflare_worker/wrangler.toml
  ```
- **Windows WSL2（Ubuntu）**:
  ```bash
  cp /mnt/c/Users/<Windowsユーザー名>/MEGA/BCP_Secrets/Micro-SaaS/cloudflare_worker/wrangler.toml cloudflare_worker/wrangler.toml
  chmod 600 cloudflare_worker/wrangler.toml
  ```
  ※または `~/scripts/sync_secrets.sh Micro-SaaS` を実行してください。

### 3.2 Googleドライブからの大容量アセット参照
審査用動画や `models/big-lama.pt` は Googleドライブ `MyDrive/Dev_Assets/Micro-SaaS/` に退避しています（詳細は `assets/README.md`）。必要に応じて `models/big-lama.pt` を `models/` へコピーしてください。

---

## 4. 依存インストール・ローカル起動コマンド

### Cloudflare Worker (`cloudflare_worker/`)
```bash
cd cloudflare_worker
npm ci
npm run dev           # ローカル起動 (wrangler dev)
npm run dev:staging   # ステージング設定で起動
```

### RunPod Worker (`runpod_worker/` / `.venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 5. 動作確認用スモークテスト手順

環境復旧後、以下がすべて PASS すれば正常です：

```bash
# 1. Cloudflare Worker 型チェック & 単体テスト
cd cloudflare_worker
npm run typecheck
npm test

# 2. RunPod Worker 単体テスト
cd ..
.venv/bin/python -m unittest discover -s runpod_worker -p "test_*.py"
```
