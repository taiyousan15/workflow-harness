# B1. ショート動画量産 — 台本駆動型（ナレーション主体）

Grokで日本語台本を生成し、TTSナレーション + AI画像で縦型ショート動画を量産するエンジン。A1/A2/G1などから呼ばれる共通部品。

## フロー
1. 入力: トピックタイトル + 要約 (日本語)
2. Grokで30秒〜60秒の台本生成（ブロック構造: hook→main×3→CTA）
3. TTS (VOICEVOX / ElevenLabs 切替可) で音声合成
4. nanobanana-pro で各ブロックに対応する画像生成
5. ffmpeg で動画合成 + 日本語字幕焼付（ゴシック体、縁取り、絵文字対応）
6. 縦9:16・1080x1920・mp4出力

## TTS切替
`.env` の `TTS_PROVIDER=voicevox | elevenlabs` で切替。`render/tts/tts_router.py` が吸収。

## 字幕
1ブロック1〜2行、1行12文字程度で自動改行。ファイル: `render/video/subtitle_ja.py`
