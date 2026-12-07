# BCP Workflow Rules (Git Sync & Secret Management)

本リポジトリは MacBook ⇔ Windows (WSL2 Ubuntu) 間の事業継続（BCP）に対応するため、`GEMINI.md` セクション8 に加えて以下の運用ルールを厳守すること。

## 1. タスク完了時の Git Commit & Push 必須化（staging標準運用）
- 本番コードは `main` 専用とし、通常の機能改修・バグ修正は `staging` ブランチへ直接コミット＆プッシュすること（本番リリース指示や緊急Hotfix時を除き `main` を直接変更しない）。
- タスク完了時は `.agents/hooks/check_git_sync.py`（Stop hook）および `GEMINI.md` セクション8 に従い、テスト・型チェックを通したうえで `staging`（または作業ブランチ）へコミット＆プッシュすること。
- ステージング環境で動作確認後に `staging` → `main` へマージする。緊急Hotfixで `main` を直接修正した場合は、即座に `main` → `staging` へバックマージすること。

## 2. 機密情報・ローカル限定設定の管理ルール
- `cloudflare_worker/wrangler.toml`（実設定）および `cloudflare_worker/.dev.vars`（利用時）は Git 管理せず、`~/MEGA/BCP_Secrets/Micro-SaaS/cloudflare_worker/`（Windows WSL2 では `/mnt/c/Users/<WinUser>/MEGA/BCP_Secrets/Micro-SaaS/cloudflare_worker/`）に実体を配置する。
- `cloudflare_worker/wrangler.toml` 等に新しい環境変数やバインディングを追加した場合は、**必ず** `cloudflare_worker/wrangler.toml.example` へダミー値付きで反映し、実値は MEGA 側へ保存すること。

## 3. 大容量アセットの管理ルール
- 10MB を超える動画・モデル重み・テストデータは Git に含めず、Googleドライブ（`Dev_Assets/Micro-SaaS/`）へ退避し、取得手順を `assets/README.md` または `HANDOFF.md` に記録する。

## 4. Windows (WSL2) 環境でのコマンド実行ルール
- Windows 版 Antigravity（PowerShell シェル）から本リポジトリ（`\\wsl.localhost\Ubuntu\home\temha\workspace\Micro-SaaS`）のコマンドを実行する場合は、必ず以下の WSL2 経由形式を使用すること（サンドボックス外実行が必要）：
  `wsl -d Ubuntu -- bash -lc "cd ~/workspace/Micro-SaaS && <コマンド>"`
- プロジェクト内のスクリプトやスキル参照には `~/.gemini/config/...` 等のマシン固有絶対パスを使用せず、必ずリポジトリルートからの相対パスを使用すること。
