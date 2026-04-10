"""
n8nワークフロー合成エンジン（心臓部）

処理:
  1. templates/search.py でターゲットに最適な3本を取得
  2. Grok x_search で最新差分情報を1回取得（スパイス）
  3. Grok reasoning モデルで3本 + 差分 → 新しい workflow.json を合成
  4. output/<target>/workflow.json に保存
  5. workflows テーブルに記録

Usage:
    python synthesize/combiner.py --target A1
    python synthesize/combiner.py --all
    python synthesize/combiner.py --all --skip-research  # 差分リサーチなし（高速）
"""
from __future__ import annotations
import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

import psycopg2
from psycopg2.extras import Json
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
XAI_API_KEY = os.environ["XAI_API_KEY"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
GROK_MODEL_FAST = os.environ.get("GROK_MODEL", "grok-4-fast-non-reasoning")
GROK_MODEL_REASON = os.environ.get("GROK_MODEL_REASONING", "grok-4.20-0309-reasoning")
EMBED_MODEL = os.environ.get("OPENAI_EMBED_MODEL", "text-embedding-3-small")

grok = OpenAI(api_key=XAI_API_KEY, base_url="https://api.x.ai/v1")
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# ターゲット定義
TARGETS = {
    "A1": {
        "name": "SNS統合投稿 トレンド追従型",
        "dir": "output/01-sns-autoposting/A1-trend-driven",
        "query": "Instagram Reels TikTok YouTube Shorts multi-platform social media auto posting scheduler trending",
        "research_query": "n8n Instagram Reels TikTok YouTube Shorts 自動投稿 最新",
        "brief_ja": "Xの急上昇トピックを検出→動画生成→Instagram Reels/TikTok/YouTube Shortsの3媒体に同時投稿するワークフロー。日本語対応。",
    },
    "A2": {
        "name": "SNS統合投稿 シリーズ連載型",
        "dir": "output/01-sns-autoposting/A2-series-driven",
        "query": "social media scheduled posting series content calendar Notion database Instagram TikTok YouTube",
        "research_query": "n8n Notion content calendar scheduled social media posting 最新",
        "brief_ja": "Notion DBのエピソード一覧から毎日1本ずつ消化し、IG/TikTok/YTに時差投稿するシリーズ運用ワークフロー。日本語対応。",
    },
    "B1": {
        "name": "ショート動画量産 台本駆動型",
        "dir": "output/02-short-video-factory/B1-narration",
        "query": "AI video generation script narration text-to-speech TTS subtitle short video automation",
        "research_query": "n8n AI video generation TTS subtitle ffmpeg 自動動画生成 最新",
        "brief_ja": "AIで日本語台本生成→TTS音声合成(VOICEVOX/ElevenLabs)→AI画像生成→ffmpegで縦9:16動画+字幕焼付。量産エンジン。",
    },
    "B2": {
        "name": "ショート動画量産 素材リミックス型",
        "dir": "output/02-short-video-factory/B2-remix",
        "query": "stock video remix Pexels Pixabay video editing ffmpeg BGM background music short video",
        "research_query": "n8n Pexels stock video ffmpeg remix 自動編集 最新",
        "brief_ja": "Pexels/Pixabayストック動画をAIがシーン選定→カット編集→テキストオーバーレイ→BGM自動合成。映像主体の量産エンジン。",
    },
    "C1": {
        "name": "メール→Notion起票bot",
        "dir": "output/03-ops-automation/C1-mail-to-notion",
        "query": "Gmail email to Notion automatic ticket creation classification summarize Slack notification",
        "research_query": "n8n Gmail Notion 自動起票 分類 Slack通知 最新",
        "brief_ja": "Gmail受信→AI要約・分類・優先度判定→Notion DB自動起票→Slack通知→返信ドラフト生成。全て日本語。",
    },
    "C2": {
        "name": "議事録自動化",
        "dir": "output/03-ops-automation/C2-meeting-minutes",
        "query": "meeting minutes transcription Whisper speech-to-text Zoom Google Meet summary todo extraction",
        "research_query": "n8n Whisper 議事録 Zoom 文字起こし 要約 最新",
        "brief_ja": "Zoom/Meet録画→Whisper日本語文字起こし→AI要約・ToDo抽出→Notion保存→Google Calendar登録→Slack通知。",
    },
    "D1": {
        "name": "AIプロジェクトマネージャ",
        "dir": "output/04-task-management/D1-ai-pm",
        "query": "GitHub Issues Notion project management task tracking dependency DAG progress report Slack",
        "research_query": "n8n GitHub Issues Notion タスク管理 進捗レポート 最新",
        "brief_ja": "GitHub Issues/Notion双方向同期→依存関係解析→遅延予測→Slack催促→週次レポート自動生成。日本語。",
    },
    "D2": {
        "name": "日次スタンドアップ自動化",
        "dir": "output/04-task-management/D2-standup",
        "query": "daily standup automation Git commit Slack activity summary morning report team status",
        "research_query": "n8n daily standup Git Slack 日報 自動化 最新",
        "brief_ja": "毎朝9時にGit/Slack/カレンダーの活動を自動収集→「昨日/今日/ブロッカー」生成→Slack投稿。日本語。",
    },
    "E1": {
        "name": "価格監視・裁定ボット",
        "dir": "output/05-price-monitor/E1-ec-fx",
        "query": "price monitoring Amazon Rakuten e-commerce FX forex arbitrage alert scraping comparison",
        "research_query": "n8n price monitoring Amazon 価格監視 アラート スクレイピング 最新",
        "brief_ja": "Amazon/楽天/FXの価格を定期巡回→裁定チャンス検出→Slack/LINEアラート→条件付き発注指示。日本語。",
    },
    "F1": {
        "name": "Agentic RAG チャットbot",
        "dir": "output/06-chatbot/F1-agentic-rag",
        "query": "RAG retrieval augmented generation vector search pgvector chatbot agent multi-source PDF Notion",
        "research_query": "n8n RAG vector search agent chatbot 最新 2026",
        "brief_ja": "質問を自律分解→複数ソース(DB/Web/PDF)横断検索→根拠引用付き日本語回答。Agentic RAG最新型。",
    },
    "F2": {
        "name": "音声対話リアルタイムbot",
        "dir": "output/06-chatbot/F2-voice-realtime",
        "query": "voice conversation real-time Whisper TTS streaming phone call Twilio WebRTC low latency chatbot",
        "research_query": "n8n voice chatbot Whisper TTS realtime 音声対話 最新",
        "brief_ja": "電話/マイク入力→Whisperリアルタイム文字起こし→AI応答→VOICEVOX日本語TTS。低遅延<800ms。予約受付対応。",
    },
    "F3": {
        "name": "マルチモーダル画像読取bot",
        "dir": "output/06-chatbot/F3-multimodal-vision",
        "query": "image recognition OCR invoice receipt vision multimodal LINE Slack photo analysis Gemini",
        "research_query": "n8n OCR 画像認識 Vision LINE Gemini マルチモーダル 最新",
        "brief_ja": "LINE/Slackに画像投稿→Gemini Vision読取→請求書OCR/商品判定/故障診断→日本語で結果返信＋DB記録。",
    },
    "G1": {
        "name": "AI秘書 LINE統合アシスタント",
        "dir": "output/07-ai-secretary/G1-line-assistant",
        "query": "personal assistant calendar task Google Calendar Notion Gmail scheduling LINE Slack AI secretary",
        "research_query": "n8n AI秘書 LINE Google Calendar Notion パーソナルアシスタント 最新",
        "brief_ja": "LINE/Slackから自然言語指示→意図分類→予定登録/タスク追加/リサーチ/連絡代行。朝夜ブリーフ配信。日本語。",
    },
}


def get_top3_templates(cur, query: str) -> list[dict]:
    """pgvector類似検索でTop3テンプレを取得"""
    vec = openai_client.embeddings.create(model=EMBED_MODEL, input=query).data[0].embedding
    vs = "[" + ",".join(f"{v:.6f}" for v in vec) + "]"
    cur.execute("""
        SELECT id, name, category, node_count, source_repo, raw_json
        FROM templates
        ORDER BY embedding <=> %s::vector
        LIMIT 3
    """, (vs,))
    rows = cur.fetchall()
    return [
        {"id": r[0], "name": r[1], "category": r[2],
         "node_count": r[3], "source_repo": r[4], "raw_json": r[5]}
        for r in rows
    ]


def research_latest(query: str) -> str:
    """Grok x_search で最新差分情報を取得（スパイス）"""
    try:
        resp = grok.responses.create(
            model=GROK_MODEL_FAST,
            input=f"以下に関する最新の実装テクニックやTips、新しいAPIの使い方を日本語で簡潔に教えてください（200文字以内）: {query}",
            tools=[{"type": "x_search"}],
        )
        for item in resp.output:
            if getattr(item, "type", None) == "message":
                for c in item.content:
                    return getattr(c, "text", "") or ""
    except Exception as e:
        print(f"  [research warn] {e}")
    return ""


def synthesize_workflow(target_id: str, tinfo: dict, templates: list[dict], research: str) -> dict:
    """Grok reasoning モデルで3テンプレ + 差分 → 新 workflow.json を合成"""

    # テンプレJSONを圧縮（巨大なので nodes と connections のみ抽出）
    template_summaries = []
    for i, t in enumerate(templates, 1):
        rj = t["raw_json"]
        nodes_brief = []
        for n in rj.get("nodes", [])[:30]:
            nodes_brief.append({
                "name": n.get("name", ""),
                "type": n.get("type", ""),
                "parameters": {k: str(v)[:100] for k, v in list(n.get("parameters", {}).items())[:5]},
            })
        template_summaries.append({
            "index": i,
            "template_name": t["name"],
            "node_count": t["node_count"],
            "nodes_sample": nodes_brief,
            "connections_keys": list(rj.get("connections", {}).keys())[:20],
        })

    system_prompt = """あなたはn8nワークフロー合成のエキスパートです。
与えられた3つの既存n8nテンプレートを土台にして、1つの新しいn8nワークフローJSONを生成してください。

ルール:
1. 出力はn8nがインポート可能な有効なJSONのみ。解説文・マークダウン・コードブロック記号は一切含めない。
2. nodes[] と connections{} は必ず含める。
3. 各ノードには name, type, typeVersion, position, parameters を含める。
4. 日本語のプロンプト・ラベル・コメントを使用する。
5. 「最新差分情報」があれば、それを反映した最先端の構成にする。
6. credential情報は含めない（ユーザーが後で設定する前提）。
7. JSONのみを返す。```json 等のラッパーは不要。"""

    user_prompt = f"""## ターゲット: {target_id} — {tinfo['name']}

## 要件（日本語）:
{tinfo['brief_ja']}

## 土台テンプレート3本:
{json.dumps(template_summaries, ensure_ascii=False, indent=2)}

## 最新差分情報（スパイス）:
{research if research else '（なし — 3本の土台のみで構成）'}

## 指示:
上記3本のテンプレートの構造・ノード・接続パターンを参考にしつつ、要件を満たす新しいn8nワークフローJSONを1つ生成してください。
3本をそのまま結合するのではなく、各テンプレートの最良の部分を取り入れて最適化した新しい構成にしてください。"""

    print(f"  Grok合成中 (model={GROK_MODEL_REASON})...")
    resp = grok.chat.completions.create(
        model=GROK_MODEL_REASON,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )

    content = resp.choices[0].message.content or ""
    # JSON抽出
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
    if content.endswith("```"):
        content = content.rsplit("```", 1)[0]
    content = content.strip()

    # usage logging
    u = resp.usage
    cost_in = getattr(u, "prompt_tokens", 0) * 3 / 1e6
    cost_out = getattr(u, "completion_tokens", 0) * 15 / 1e6
    print(f"  tokens: in={u.prompt_tokens} out={u.completion_tokens} cost=${cost_in + cost_out:.3f}")

    try:
        workflow = json.loads(content)
    except json.JSONDecodeError as e:
        # 部分修復試行: 最初の { から最後の } までを抽出
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                workflow = json.loads(content[start:end])
            except json.JSONDecodeError:
                print(f"  [error] JSON parse failed: {e}")
                return {"error": str(e), "raw": content[:500]}
        else:
            print(f"  [error] JSON parse failed: {e}")
            return {"error": str(e), "raw": content[:500]}

    return workflow


def save_workflow(target_id: str, tinfo: dict, workflow: dict, templates_meta: list[dict]):
    """workflow.json を保存し、DBに記録"""
    out_dir = ROOT / tinfo["dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "workflow.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(workflow, f, ensure_ascii=False, indent=2)
    print(f"  → {out_path}")

    # DB保存
    conn = psycopg2.connect(SUPABASE_URL)
    cur = conn.cursor()
    source_meta = [
        {"id": t["id"], "name": t["name"], "repo": t["source_repo"]}
        for t in templates_meta
    ]
    has_error = "error" in workflow
    cur.execute("""
        INSERT INTO workflows (target_id, category, title_ja, description_ja,
                               source_templates, n8n_json, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """, (
        target_id,
        tinfo["dir"].split("/")[1],
        tinfo["name"],
        tinfo["brief_ja"],
        Json(source_meta),
        Json(workflow),
        "failed" if has_error else "draft",
    ))
    conn.commit()
    cur.close()
    conn.close()


def process_target(target_id: str, tinfo: dict, skip_research: bool = False):
    print(f"\n{'='*60}")
    print(f"  {target_id}: {tinfo['name']}")
    print(f"{'='*60}")

    conn = psycopg2.connect(SUPABASE_URL)
    cur = conn.cursor()

    # 1. テンプレ3本取得
    print("  [1/3] テンプレ検索...")
    templates = get_top3_templates(cur, tinfo["query"])
    for i, t in enumerate(templates, 1):
        print(f"    [{i}] {t['name'][:60]} ({t['node_count']}nodes)")
    cur.close()
    conn.close()

    # 2. 差分リサーチ
    research = ""
    if not skip_research:
        print("  [2/3] 差分リサーチ (x_search)...")
        research = research_latest(tinfo["research_query"])
        if research:
            print(f"    スパイス: {research[:100]}...")
    else:
        print("  [2/3] リサーチスキップ")

    # 3. 合成
    print("  [3/3] Grok合成...")
    workflow = synthesize_workflow(target_id, tinfo, templates, research)

    # 4. 保存
    save_workflow(target_id, tinfo, workflow, templates)

    if "error" in workflow:
        print(f"  ❌ 合成失敗: {workflow['error']}")
    else:
        node_count = len(workflow.get("nodes", []))
        print(f"  ✅ 完了: {node_count} nodes")

    return workflow


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", help="単体ターゲット (A1, B1, F1...)")
    parser.add_argument("--all", action="store_true", help="全13本実行")
    parser.add_argument("--skip-research", action="store_true", help="差分リサーチなし")
    args = parser.parse_args()

    if not args.target and not args.all:
        print("--target <ID> または --all を指定してください")
        print(f"  targets: {', '.join(TARGETS.keys())}")
        sys.exit(1)

    targets = TARGETS if args.all else {args.target: TARGETS[args.target]}
    results = {}

    for tid, tinfo in targets.items():
        wf = process_target(tid, tinfo, skip_research=args.skip_research)
        results[tid] = "error" in wf

    print(f"\n{'='*60}")
    print("  合成結果サマリ")
    print(f"{'='*60}")
    ok = sum(1 for v in results.values() if not v)
    ng = sum(1 for v in results.values() if v)
    for tid, failed in results.items():
        mark = "❌" if failed else "✅"
        print(f"  {mark} {tid}: {TARGETS[tid]['name']}")
    print(f"\n  成功: {ok} / 失敗: {ng} / 合計: {len(results)}")


if __name__ == "__main__":
    main()
