"""
各ターゲット (A1〜G1) に最適な n8n テンプレ3本を pgvector 類似検索で取得。

Usage:
    python templates/search.py              # 全13ターゲットプレビュー
    python templates/search.py --target A1  # 単体
"""
from __future__ import annotations
import os
import argparse
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
EMBED_MODEL = os.environ.get("OPENAI_EMBED_MODEL", "text-embedding-3-small")

# 各ターゲットの検索クエリ（日本語+英語ハイブリッドで精度UP）
TARGETS = {
    "A1": {
        "name": "SNS統合投稿 トレンド追従型",
        "query": "Instagram Reels TikTok YouTube Shorts multi-platform social media auto posting scheduler trending",
    },
    "A2": {
        "name": "SNS統合投稿 シリーズ連載型",
        "query": "social media scheduled posting series content calendar Notion database Instagram TikTok YouTube",
    },
    "B1": {
        "name": "ショート動画量産 台本駆動型",
        "query": "AI video generation script narration text-to-speech TTS subtitle short video automation",
    },
    "B2": {
        "name": "ショート動画量産 素材リミックス型",
        "query": "stock video remix Pexels Pixabay video editing ffmpeg BGM background music short video",
    },
    "C1": {
        "name": "メール→Notion起票bot",
        "query": "Gmail email to Notion automatic ticket creation classification summarize Slack notification",
    },
    "C2": {
        "name": "議事録自動化",
        "query": "meeting minutes transcription Whisper speech-to-text Zoom Google Meet summary todo extraction",
    },
    "D1": {
        "name": "AIプロジェクトマネージャ",
        "query": "GitHub Issues Notion project management task tracking dependency DAG progress report Slack",
    },
    "D2": {
        "name": "日次スタンドアップ自動化",
        "query": "daily standup automation Git commit Slack activity summary morning report team status",
    },
    "E1": {
        "name": "価格監視・裁定ボット",
        "query": "price monitoring Amazon Rakuten e-commerce FX forex arbitrage alert scraping comparison",
    },
    "F1": {
        "name": "Agentic RAG チャットbot",
        "query": "RAG retrieval augmented generation vector search pgvector chatbot agent multi-source PDF Notion",
    },
    "F2": {
        "name": "音声対話リアルタイムbot",
        "query": "voice conversation real-time Whisper TTS streaming phone call Twilio WebRTC low latency chatbot",
    },
    "F3": {
        "name": "マルチモーダル画像読取bot",
        "query": "image recognition OCR invoice receipt vision multimodal LINE Slack photo analysis Gemini",
    },
    "G1": {
        "name": "AI秘書 LINE統合アシスタント",
        "query": "personal assistant calendar task Google Calendar Notion Gmail scheduling LINE Slack AI secretary",
    },
}


def get_embedding(text: str) -> list[float]:
    return client.embeddings.create(model=EMBED_MODEL, input=text).data[0].embedding


def search_top3(cur, query: str, top_n: int = 3):
    vec = get_embedding(query)
    vs = "[" + ",".join(f"{v:.6f}" for v in vec) + "]"
    cur.execute("""
        SELECT id, name, category, node_count, source_repo,
               array_to_string(node_types[1:5], ', ') as top_nodes,
               1 - (embedding <=> %s::vector) as sim
        FROM templates
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """, (vs, vs, top_n))
    return cur.fetchall()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", help="単体ターゲット (A1, B2, F1...)")
    parser.add_argument("--top", type=int, default=3)
    args = parser.parse_args()

    targets = {args.target: TARGETS[args.target]} if args.target else TARGETS

    conn = psycopg2.connect(SUPABASE_URL)
    cur = conn.cursor()

    for tid, tinfo in targets.items():
        print(f"\n{'='*70}")
        print(f"  {tid}: {tinfo['name']}")
        print(f"  query: {tinfo['query'][:80]}...")
        print(f"{'='*70}")
        results = search_top3(cur, tinfo["query"], args.top)
        for i, r in enumerate(results, 1):
            print(f"  [{i}] sim={r[6]:.3f}  {r[2]:8s}  {r[3]:3d}nodes  [{r[4]}]")
            print(f"      name: {(r[1] or '???')[:80]}")
            print(f"      nodes: {r[5]}")
            print()

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
