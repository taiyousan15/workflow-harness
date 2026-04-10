"""
templates テーブルの全レコードを OpenAI text-embedding-3-small で embedding 化。
未embedding(NULL)のものだけ処理。

Usage:
    python templates/embed.py
    python templates/embed.py --batch 100 --limit 1000
"""
from __future__ import annotations
import os
import argparse
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
EMBED_MODEL = os.environ.get("OPENAI_EMBED_MODEL", "text-embedding-3-small")

client = OpenAI(api_key=OPENAI_API_KEY)


def build_text(row: dict) -> str:
    """embedding 入力文字列を組み立てる"""
    parts = []
    if row.get("name"):
        parts.append(f"Name: {row['name']}")
    if row.get("category"):
        parts.append(f"Category: {row['category']}")
    if row.get("node_types"):
        nt = ", ".join(str(t) for t in row["node_types"][:20] if t)
        if nt:
            parts.append(f"Nodes: {nt}")
    if row.get("tags"):
        tg = ", ".join(str(t) for t in row["tags"][:10] if t)
        if tg:
            parts.append(f"Tags: {tg}")
    parts.append(f"NodeCount: {row.get('node_count') or 0}")
    return "\n".join(parts)[:8000]  # 安全長さ


def embed_batch(texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, default=100)
    parser.add_argument("--limit", type=int, default=0, help="0=無制限")
    args = parser.parse_args()

    conn = psycopg2.connect(SUPABASE_URL)
    conn.autocommit = False
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM templates WHERE embedding IS NULL")
    pending = cur.fetchone()[0]
    print(f"未embedding: {pending}件")

    if pending == 0:
        print("全件embedding済み。終了。")
        return

    total_done = 0
    while True:
        sql = """SELECT id, name, category, node_types, tags, node_count
                 FROM templates WHERE embedding IS NULL
                 ORDER BY id LIMIT %s"""
        cur.execute(sql, (args.batch,))
        rows = cur.fetchall()
        if not rows:
            break
        dicts = [
            {"id": r[0], "name": r[1], "category": r[2],
             "node_types": r[3] or [], "tags": r[4] or [], "node_count": r[5]}
            for r in rows
        ]
        texts = [build_text(d) for d in dicts]
        try:
            vectors = embed_batch(texts)
        except Exception as e:
            print(f"[error] batch embed: {e}")
            break

        # 更新
        update_cur = conn.cursor()
        for d, vec in zip(dicts, vectors):
            vec_str = "[" + ",".join(f"{v:.6f}" for v in vec) + "]"
            update_cur.execute(
                "UPDATE templates SET embedding = %s::vector WHERE id = %s",
                (vec_str, d["id"]),
            )
        conn.commit()
        update_cur.close()
        total_done += len(rows)
        print(f"  +{len(rows)}  total {total_done}/{pending}")

        if args.limit and total_done >= args.limit:
            break

    cur.close()
    conn.close()
    print(f"\n✅ 完了: {total_done}件 embedding化")


if __name__ == "__main__":
    main()
