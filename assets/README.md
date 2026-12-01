# Large Assets & Media Storage (BCP)

Git リポジトリ肥大化を防ぐため、10MB を超える動画・AIモデル重み・ドキュメント PDF は Googleドライブへ退避しています。

## Googleドライブ上の配置先
- **MacBook マウントパス**: `~/Library/CloudStorage/GoogleDrive-temhan.bass@gmail.com/マイドライブ/Dev_Assets/Micro-SaaS/`
- **Windows パス**: Google Drive for Desktop の `マイドライブ\Dev_Assets\Micro-SaaS\`

### 格納ディレクトリ
- `media/` : Shopify 審査用動画（`.mp4`, `.mov`）、スクリーンショット、参考 PDF
- `models/` : `big-lama.pt`（ローカル検証用 LaMa モデル重み）
