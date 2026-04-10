"""
TTS切替ルーター: VOICEVOX / ElevenLabs を .env の TTS_PROVIDER で切替可能

Usage:
    from render.tts.tts_router import synthesize
    audio_bytes = synthesize("こんにちは、今日のニュースです。")
"""
import os
import requests

PROVIDER = os.environ.get("TTS_PROVIDER", "voicevox").lower()


def _voicevox(text: str) -> bytes:
    url = os.environ.get("VOICEVOX_URL", "http://localhost:50021")
    speaker = int(os.environ.get("VOICEVOX_SPEAKER_ID", "3"))
    q = requests.post(f"{url}/audio_query",
                      params={"text": text, "speaker": speaker}, timeout=30)
    q.raise_for_status()
    s = requests.post(f"{url}/synthesis",
                      params={"speaker": speaker}, json=q.json(), timeout=60)
    s.raise_for_status()
    return s.content


def _elevenlabs(text: str) -> bytes:
    api_key = os.environ["ELEVENLABS_API_KEY"]
    voice_id = os.environ["ELEVENLABS_VOICE_ID"]
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.content


def synthesize(text: str, provider: str | None = None) -> bytes:
    """日本語テキストをwavまたはmp3バイト列に変換"""
    p = (provider or PROVIDER).lower()
    if p == "voicevox":
        return _voicevox(text)
    if p == "elevenlabs":
        return _elevenlabs(text)
    raise ValueError(f"unknown TTS provider: {p}")
