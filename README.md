# ワークフローシステムハーネス

n8nテンプレート合成 × Grok API × 自動動画生成 × マルチSNS投稿を統合した、1日10本ペースでオリジナル業務システムを量産する完全自動化基盤。

## 全13本ラインナップ

| ID | カテゴリ | 名称 | ディレクトリ |
|---|---|---|---|
| A1 | SNS統合投稿 | トレンド追従型 | `output/01-sns-autoposting/A1-trend-driven` |
| A2 | SNS統合投稿 | シリーズ連載型 | `output/01-sns-autoposting/A2-series-driven` |
| B1 | ショート動画量産 | 台本駆動型（ナレーション） | `output/02-short-video-factory/B1-narration` |
| B2 | ショート動画量産 | 素材リミックス型 | `output/02-short-video-factory/B2-remix` |
| C1 | 業務効率化 | メール→Notion起票bot | `output/03-ops-automation/C1-mail-to-notion` |
| C2 | 業務効率化 | 議事録自動化 | `output/03-ops-automation/C2-meeting-minutes` |
| D1 | タスク管理 | AIプロジェクトマネージャ | `output/04-task-management/D1-ai-pm` |
| D2 | タスク管理 | 日次スタンドアップ自動化 | `output/04-task-management/D2-standup` |
| E1 | 価格監視 | EC/為替 裁定アラート | `output/05-price-monitor/E1-ec-fx` |
| F1 | チャットbot | Agentic RAG | `output/06-chatbot/F1-agentic-rag` |
| F2 | チャットbot | 音声対話リアルタイム | `output/06-chatbot/F2-voice-realtime` |
| F3 | チャットbot | マルチモーダル画像読取 | `output/06-chatbot/F3-multimodal-vision` |
| G1 | AI秘書 | LINE統合パーソナルアシスタント | `output/07-ai-secretary/G1-line-assistant` |

## アーキテクチャ

```
[1 Ingest]   Grok API Live Search (sources:[x], lang:ja)
      ↓
[2 Store]    Supabase Postgres + pgvector
      ↓
[3 Score]    TrendScore = engage × recency × keyword_fit
      ↓
[4 Brief]    Grok で日本語企画ブリーフ生成
      ↓
[5 Synthesize]
      ├─ n8nテンプレ合成 (zengfr / Zie619 / awesome-n8n)
      └─ GitHub Code Search で関連実装取得
      ↓
[6 Validate] n8n CLI dry-run + pytest
      ↓
[7 Render]   動画生成
               ├─ 台本: Grok (日本語)
               ├─ 画像: nanobanana-pro
               ├─ 音声: VOICEVOX / ElevenLabs (切替可能)
               └─ 合成: ffmpeg
      ↓
[8 Publish]  GitHub push + Harness Pipeline + SNS投稿
```

## ディレクトリ構成

```
.
├── output/             # 13本の成果物（各ワークフロー）
├── ingest/             # Grok Live Search でX日本語投稿収集
├── research/           # TrendScore計算・企画ブリーフ生成
├── synthesize/         # n8nテンプレ合成エンジン
├── validate/           # n8n CLI dry-run
├── render/             # 動画生成パイプライン
│   ├── tts/            # VOICEVOX/ElevenLabs切替
│   └── video/          # ffmpeg合成
├── templates-cache/    # n8nテンプレ3リポ (submodule)
├── db/migrations/      # Supabase スキーマ
├── config/             # keywords.json / accounts.json
└── .harness/           # Harness Pipeline YAML
```

## 言語方針

**全コンポーネントを日本語で実装**：プロンプト、台本、TTS、字幕、OCR、UI通知、ドキュメント、ログまで全て日本語。X収集は `lang:ja` フィルタ固定。

## セットアップ（MVP）

```bash
# 1. 環境変数
cp .env.example .env
# XAI_API_KEY, SUPABASE_URL, SUPABASE_KEY, GITHUB_TOKEN を設定

# 2. Supabaseスキーマ適用
psql $SUPABASE_URL -f db/migrations/001_init.sql

# 3. n8nテンプレリポ取得
cd templates-cache
git submodule add https://github.com/zengfr/n8n-workflow-all-templates.git zengfr
git submodule add https://github.com/Zie619/n8n-workflows.git zie619
git submodule add https://github.com/enescingoz/awesome-n8n-templates.git awesome

# 4. 初回Ingest
python ingest/grok_live_search.py

# 5. 1本生成してみる
python synthesize/combine.py --target A1
```

## 運用

Harness Pipeline の cron `0 */2 * * *` で2時間毎に並列3本を合成→検証→レンダー→投稿。1日10本ペース。
