"""
Grok Agent Tools API (x_search) による X 日本語投稿の収集
- keywords.json / accounts.json を巡回
- Supabase Postgres の tweets テーブルへ保存
- lang:ja 固定

旧 grok_live_search.py は Live Search API 廃止 (410) のため本ファイルに置換。

Usage:
    python ingest/grok_x_search.py
    python ingest/grok_x_search.py --category ai_automation --limit 10
"""
from __future__ import annotations
import os
import re
import json
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CONFIG = ROOT / "config"
XAI_API_KEY = os.environ["XAI_API_KEY"]
GROK_MODEL = os.environ.get("GROK_MODEL", "grok-4-fast-non-reasoning")
SUPABASE_URL = os.environ["SUPABASE_URL"]

client = OpenAI(api_key=XAI_API_KEY, base_url="https://api.x.ai/v1")


def load_config():
    with open(CONFIG / "keywords.json", encoding="utf-8") as f:
        kw = json.load(f)
    with open(CONFIG / "accounts.json", encoding="utf-8") as f:
        ac = json.load(f)
    return kw, ac


def search_x(keyword: str, handles: list[str] | None = None, limit: int = 10) -> list[dict]:
    """Grok Agent Tools (x_search) で日本語X投稿を取得し、構造化listで返す"""
    handle_hint = ""
    if handles:
        handle_hint = f"優先的に以下のアカウントの投稿を対象にしてください: {', '.join('@'+h for h in handles)}。"

    prompt = (
        f"X (Twitter) で「{keyword}」を含む**日本語の**最新投稿を {limit} 件収集してください。"
        f"{handle_hint}"
        "各投稿について id (数値), author_handle, text, like_count, retweet_count, url, created_at "
        "をフィールドに持つJSONオブジェクトの配列のみを出力してください。"
        "マークダウン装飾・解説文・```等のコードブロック記号は一切含めないでください。"
        "JSON配列のみ。"
    )

    resp = client.responses.create(
        model=GROK_MODEL,
        input=prompt,
        tools=[{"type": "x_search"}],
    )

    # output末尾のmessageから本文抽出
    text = ""
    for item in resp.output:
        if getattr(item, "type", None) == "message":
            for c in item.content:
                text += getattr(c, "text", "") or ""

    # JSON配列抽出（```json ...``` 形式にも対応）
    text = re.sub(r"```(?:json)?", "", text).strip("` \n")
    start = text.find("[")
    end = text.rfind("]") + 1
    if start == -1 or end <= start:
        print(f"  [warn] no JSON array found: {text[:200]}")
        return []
    try:
        rows = json.loads(text[start:end])
    except json.JSONDecodeError as e:
        print(f"  [warn] json decode failed: {e}")
        return []

    # usage logging
    u = resp.usage
    cost = getattr(u, "cost_in_usd_ticks", 0) / 1e9
    print(f"  [{keyword}] fetched={len(rows)} tokens={u.total_tokens} cost=${cost:.4f}")
    return rows


def _to_timestamp(value):
    """'Thu, 09 Apr 2026 17:02:32 GMT' や ISO8601 を TIMESTAMPTZ に変換"""
    if not value:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError):
        pass
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def save_tweets(rows: list[dict], matched_keyword: str) -> int:
    if not rows:
        return 0
    conn = psycopg2.connect(SUPABASE_URL)
    cur = conn.cursor()
    values = []
    for r in rows:
        try:
            created = _to_timestamp(r.get("created_at"))
            values.append((
                int(r["id"]),
                str(r.get("author_handle", "")).lstrip("@"),
                r.get("author_name"),
                r.get("text", ""),
                "ja",
                int(r.get("like_count") or 0),
                int(r.get("retweet_count") or 0),
                int(r.get("reply_count") or 0),
                int(r.get("view_count") or 0),
                r.get("url"),
                created,
                matched_keyword,
            ))
        except (KeyError, ValueError, TypeError) as e:
            print(f"  [skip] {e}: {r}")
            continue

    if not values:
        cur.close(); conn.close()
        return 0

    execute_values(
        cur,
        """INSERT INTO tweets
           (id, author_handle, author_name, text, lang, like_count, retweet_count,
            reply_count, view_count, url, created_at, matched_keyword)
           VALUES %s
           ON CONFLICT (id) DO UPDATE SET
             like_count    = EXCLUDED.like_count,
             retweet_count = EXCLUDED.retweet_count,
             reply_count   = EXCLUDED.reply_count,
             view_count    = EXCLUDED.view_count,
             fetched_at    = NOW()""",
        values,
    )
    conn.commit()
    cur.close()
    conn.close()
    return len(values)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--category", help="keywords.json内の特定カテゴリのみ実行")
    parser.add_argument("--limit", type=int, default=10, help="キーワード毎の取得件数")
    args = parser.parse_args()

    kw, ac = load_config()
    categories = [args.category] if args.category else list(kw["categories"].keys())
    total = 0

    for cat in categories:
        keywords = kw["categories"].get(cat, [])
        handles = ac["handles"].get(cat, [])
        print(f"\n[{cat}] keywords={len(keywords)} handles={len(handles)}")
        for k in keywords:
            try:
                rows = search_x(k, handles=handles or None, limit=args.limit)
            except Exception as e:
                print(f"  [error] {k}: {e}")
                continue
            n = save_tweets(rows, matched_keyword=k)
            total += n

    print(f"\n✅ 完了: 合計 {total} 件を tweets テーブルに保存")


if __name__ == "__main__":
    main()
