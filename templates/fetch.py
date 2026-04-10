"""
n8nワークフローテンプレ3リポを取り込む。

対象リポ:
  1. zengfr/n8n-workflow-all-templates  (8,615+本)
  2. Zie619/n8n-workflows                (全件+UI)
  3. enescingoz/awesome-n8n-templates    (280+本)

処理:
  - templates-cache/ に shallow clone (depth=1)
  - *.json を走査
  - n8nワークフロー判定: nodes[] と connections が存在
  - メタ抽出 (name, node_count, node_types, tags)
  - templates テーブルへ INSERT ON CONFLICT (content_hash) DO NOTHING

Usage:
    python templates/fetch.py              # 全リポ取込
    python templates/fetch.py --repo zengfr
    python templates/fetch.py --dry-run    # DBに書かずカウントのみ
"""
from __future__ import annotations
import os
import sys
import json
import hashlib
import argparse
import subprocess
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values, Json
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
CACHE = ROOT / "templates-cache"
CACHE.mkdir(exist_ok=True)

SUPABASE_URL = os.environ["SUPABASE_URL"]

REPOS = {
    "zengfr":  "https://github.com/zengfr/n8n-workflow-all-templates.git",
    "zie619":  "https://github.com/Zie619/n8n-workflows.git",
    "awesome": "https://github.com/enescingoz/awesome-n8n-templates.git",
}


def clone_or_update(key: str, url: str):
    dest = CACHE / key
    if dest.exists():
        print(f"[{key}] already cloned, pulling...")
        try:
            subprocess.run(["git", "-C", str(dest), "pull", "--quiet"], check=False)
        except Exception:
            pass
    else:
        print(f"[{key}] shallow cloning...")
        subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet", url, str(dest)],
            check=True,
        )


def is_n8n_workflow(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    nodes = obj.get("nodes")
    if not isinstance(nodes, list) or len(nodes) == 0:
        return False
    # connections は dict または None
    return "connections" in obj or any(
        isinstance(n, dict) and "type" in n for n in nodes
    )


def classify_category(node_types: list[str]) -> str:
    """nodes[].type から大まかなカテゴリを推定"""
    joined = " ".join(node_types).lower()
    if any(k in joined for k in ["instagram", "tiktok", "youtube", "twitter", "x ", "facebook", "linkedin"]):
        return "social"
    if any(k in joined for k in ["openai", "anthropic", "grok", "gemini", "langchain", "agent", "embedding", "vectorstore"]):
        return "ai"
    if any(k in joined for k in ["gmail", "slack", "notion", "google sheets", "airtable", "trello"]):
        return "ops"
    if any(k in joined for k in ["webhook", "cron", "schedule", "trigger"]):
        return "trigger"
    if any(k in joined for k in ["http", "function", "code", "set", "merge"]):
        return "transform"
    return "other"


def extract_meta(obj: dict, file_path: Path, repo_key: str, repo_root: Path) -> dict | None:
    nodes = obj.get("nodes", [])
    node_types = sorted({n.get("type", "") for n in nodes if isinstance(n, dict)})
    node_types = [t for t in node_types if t]
    name = obj.get("name") or file_path.stem
    tags_raw = obj.get("tags") or []
    if isinstance(tags_raw, list):
        tags = [t.get("name") if isinstance(t, dict) else str(t) for t in tags_raw]
    else:
        tags = []

    raw_bytes = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    content_hash = hashlib.sha256(raw_bytes).hexdigest()[:32]

    return {
        "source_repo": repo_key,
        "file_path": str(file_path.relative_to(repo_root)),
        "name": name[:500] if name else None,
        "node_count": len(nodes),
        "node_types": node_types,
        "category": classify_category(node_types),
        "tags": tags,
        "raw_json": obj,
        "content_hash": content_hash,
    }


def walk_repo(repo_key: str):
    repo_root = CACHE / repo_key
    total_json = 0
    valid = 0
    for p in repo_root.rglob("*.json"):
        # .git や node_modules を除外
        if ".git" in p.parts or "node_modules" in p.parts:
            continue
        total_json += 1
        try:
            with open(p, encoding="utf-8") as f:
                obj = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError, OSError):
            continue
        if not is_n8n_workflow(obj):
            continue
        meta = extract_meta(obj, p, repo_key, repo_root)
        if meta:
            valid += 1
            yield meta
    print(f"[{repo_key}] scanned json={total_json} valid_workflows={valid}")


def save_batch(rows: list[dict]) -> int:
    if not rows:
        return 0
    conn = psycopg2.connect(SUPABASE_URL)
    cur = conn.cursor()
    values = [
        (
            r["source_repo"], r["file_path"], r["name"], r["node_count"],
            r["node_types"], r["category"], r["tags"],
            Json(r["raw_json"]), r["content_hash"],
        )
        for r in rows
    ]
    execute_values(
        cur,
        """INSERT INTO templates
           (source_repo, file_path, name, node_count, node_types, category, tags, raw_json, content_hash)
           VALUES %s
           ON CONFLICT (content_hash) DO NOTHING""",
        values,
    )
    inserted = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return inserted


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", choices=list(REPOS.keys()), help="単一リポのみ実行")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--batch", type=int, default=500)
    args = parser.parse_args()

    targets = [args.repo] if args.repo else list(REPOS.keys())

    for key in targets:
        try:
            clone_or_update(key, REPOS[key])
        except subprocess.CalledProcessError as e:
            print(f"[{key}] clone failed: {e}")
            continue

        buf: list[dict] = []
        total_inserted = 0
        for meta in walk_repo(key):
            buf.append(meta)
            if len(buf) >= args.batch:
                if not args.dry_run:
                    total_inserted += save_batch(buf)
                buf.clear()
        if buf and not args.dry_run:
            total_inserted += save_batch(buf)

        if args.dry_run:
            print(f"[{key}] DRY-RUN: would process workflows")
        else:
            print(f"[{key}] ✅ inserted {total_inserted} new templates")

    # 最終カウント
    if not args.dry_run:
        conn = psycopg2.connect(SUPABASE_URL)
        cur = conn.cursor()
        cur.execute("SELECT source_repo, COUNT(*) FROM templates GROUP BY source_repo ORDER BY 1;")
        print("\n=== templates テーブル現況 ===")
        for row in cur.fetchall():
            print(f"  {row[0]}: {row[1]}")
        cur.execute("SELECT COUNT(*) FROM templates;")
        print(f"  total: {cur.fetchone()[0]}")
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
