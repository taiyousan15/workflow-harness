# A2. SNS統合投稿 — シリーズ連載型

固定テーマのエピソードDBから毎日1本ずつ消化し、IG Reels / TikTok / YouTube Shorts へ時差投稿するシリーズ運用型ワークフロー。

## フロー
1. Notion or Supabase の `episodes` テーブルから次回分を取得
2. Grokで台本・サムネコピー・キャプション生成（全て日本語）
3. 動画生成（B1台本駆動型を優先使用）
4. 媒体別スケジュール：IG朝8時 / TikTok昼12時 / YT Shorts夜19時 に分散
5. 完了済みエピソードは`status=published`へ更新
6. 週次でシリーズ全体のKPIをGrok要約 → Slack通知

## 差別化ポイント（A1との違い）
| | A1 トレンド追従 | A2 シリーズ連載 |
|---|---|---|
| ネタ源 | X急上昇 | 事前DB |
| 投稿タイミング | 即応 | 固定スケジュール |
| 向いている用途 | バズ狙い | ブランディング・学習系 |

## 合成元n8nテンプレ（想定3本）
- Trigger: `zengfr/notion-database-trigger`
- Transform: `awesome-n8n/script-generator`
- Output: `zie619/multi-sns-scheduler`
