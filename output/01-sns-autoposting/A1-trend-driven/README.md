# A1. SNS統合投稿 — トレンド追従型

X日本語圏の急上昇トピックを起点に、Instagram Reels / TikTok / YouTube Shorts の3媒体へ同時投稿する完全自動化ワークフロー。

## フロー
1. Grok Live Search (`lang:ja`) で直近2時間のバズ投稿収集
2. TrendScore でTop1トピック抽出
3. Grokで日本語台本（30秒）生成
4. 動画生成（B1/B2エンジン呼び出し）
5. 各媒体向けに縦9:16最適化・キャプション＆ハッシュタグ生成
6. Instagram Graph API / TikTok Content Posting API / YouTube Data API で同時投稿
7. 6時間後にエンゲージ数回収 → 翌日の企画へフィードバック

## 合成元n8nテンプレ（想定3本）
- Trigger: `awesome-n8n/scheduled-trigger`
- Transform: `zengfr/x-to-video-script`
- Output: `zie619/multi-sns-publisher`

## 出力物
- `workflow.json` — n8nワークフロー
- `render.py` — 動画生成トリガー
- `harness-pipeline.yaml` — Harness統合

## 言語
全プロンプト・字幕・キャプション・ハッシュタグは日本語固定。
