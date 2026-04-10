# F2. チャットbot — 音声対話リアルタイム

電話 or ブラウザマイクから入力された音声を低遅延（<800ms）でストリーミング処理し、日本語で自然に会話する最新型音声bot。予約受付・一次対応コールセンター用。

## フロー
1. 音声入力: Twilio電話 / ブラウザWebRTC
2. Whisper streaming で日本語リアルタイム文字起こし
3. VAD（無音検知）で発話終了判定
4. Grok でレスポンス生成（会話履歴保持、日本語指示）
5. VOICEVOX or ElevenLabs で日本語TTSストリーミング返却
6. 会話ログをSupabaseへ保存

## 低遅延のコツ
- Whisper は `whisper.cpp` ストリーミング版
- Grok は `stream=true` で逐次返却
- TTS は音素単位で先行合成
- 目標: 発話終了→応答開始 800ms以内

## 予約受付モード
意図抽出（日付/時間/人数）→ Google Calendar空き確認 → 予約確定 → SMSで日本語確認メッセージ送信
