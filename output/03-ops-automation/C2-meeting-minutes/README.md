# C2. 業務効率化 — 議事録自動化

Zoom/Google Meet の録画ファイルから、文字起こし→要約→ToDo抽出→配信までを完全自動化する日本語議事録ワークフロー。

## フロー
1. Zoom/Meet録画完了Webhook
2. 音声ファイル取得
3. Whisper large-v3 で日本語文字起こし（話者分離付き）
4. Grokで以下を日本語生成:
   - 議事録本文（セクション分け）
   - 決定事項リスト
   - ToDoリスト（担当者・期限付き）
   - 次回アジェンダ案
5. Notion議事録DBへ保存
6. Google Calendarへ次回予定＆ToDo登録
7. Slack #meeting に議事録リンク＋ToDoサマリ投稿
8. 担当者にDM通知

## 精度向上
参加者名簿を事前入力で話者認識精度UP。専門用語辞書を `config/glossary_ja.json` に登録可能。
