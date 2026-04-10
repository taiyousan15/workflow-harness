# 02_agents.md — AI完全自動運用SaaS / 常駐マルチエージェント群 設計仕様書

**Version**: 1.0
**Date**: 2026-04-10
**Scope**: AI管理画面に常駐する12体の専門エージェント × Supervisor-Worker階層オーケストレーション
**対象フレームワーク**: LangGraph / CrewAI / AutoGen (AG2) / OpenAI Swarm / Claude Agent SDK / MetaGPT / Letta / n8n AI Agent

---

## 目次

1. Executive Summary
2. 2024-2026 最先端マルチエージェント潮流レビュー
3. オーケストレーション・パターン比較 (Supervisor / Swarm / Hierarchical / Parallel / Graph)
4. 12エージェント役割定義とIO契約
5. 12エージェントごとの個別 System Prompt 完全版 (英＋日)
6. Supervisor-Worker 階層構造オーケストレーション仕様
7. メモリ・状態・長期学習アーキテクチャ
8. Tool Use / Function Calling 共通規約
9. 自己改善ループ (Reflexion / Self-Refine / Critic)
10. n8n 実装提案 (ノード構成・ワークフロー雛形)
11. 評価・観測・ガードレール
12. 引用一覧 (100+)

---

## 1. Executive Summary

本書は、EC・コンテンツ・広告・顧客対応を24/7で自動運用するSaaSの"脳"となるマルチエージェント層を定義する。核となる設計原則は Anthropic の「Building Effective Agents」[1] が提唱する *simple, composable patterns* の踏襲であり、派手な自律ループより **Workflows (predictable) + Agents (dynamic)** のハイブリッドを採る。LangGraph [2] を主たる実行基盤、Claude Agent SDK [3] を各ワーカーの実行時、n8n [4] を人間向けトリガー層として配置する3層構成を提案する。

キーメッセージ:
- **Supervisor-Worker階層** を一次構造とし、Swarm handoff [5] を二次構造として局所採用
- **12 workers + 1 supervisor + 1 critic + 1 memory-broker** = 実稼働15エージェント
- 各 worker は <2,000 token の system prompt、stateless 呼び出し、tool 7個以内 (Anthropic推奨 [1])
- メモリは **episodic (Letta/MemGPT [6]) + semantic (vector) + procedural (prompt cache)** の三層

---

## 2. 2024-2026 最先端マルチエージェント潮流レビュー

### 2.1 アーキテクチャ論文 (arXiv)
- **Reflexion** (Shinn+, 2023, arXiv:2303.11366) [7] — verbal RL による自己改善ループ。本書の Critic エージェント基盤。
- **Tree of Thoughts** (Yao+, 2023, arXiv:2305.10601) [8] — 分岐探索。Trend Scanner の仮説列挙に採用。
- **ReAct** (Yao+, 2022, arXiv:2210.03629) [9] — Thought→Action→Observation の基本ループ。全 worker の骨格。
- **AutoGen** (Wu+, 2023, arXiv:2308.08155) [10] — 会話ベース多エージェント。
- **MetaGPT** (Hong+, 2023, arXiv:2308.00352) [11] — SOP をプロンプト化、役割分担。
- **CAMEL** (Li+, 2023, arXiv:2303.17760) [12] — role-playing 2 エージェント。
- **AgentVerse** (Chen+, 2023, arXiv:2308.10848) [13] — 動的グループ形成。
- **ChatDev** (Qian+, 2023, arXiv:2307.07924) [14] — ソフトウェア会社シミュ。
- **Generative Agents** (Park+, 2023, arXiv:2304.03442) [15] — memory stream + reflection。
- **Voyager** (Wang+, 2023, arXiv:2305.16291) [16] — skill library 自己拡張。
- **Self-Refine** (Madaan+, 2023, arXiv:2303.17651) [17] — feedback-refine ループ。
- **Toolformer** (Schick+, 2023, arXiv:2302.04761) [18] — 自己教師 tool 学習。
- **Gorilla** (Patil+, 2023, arXiv:2305.15334) [19] — API 呼び出し特化。
- **AgentBench** (Liu+, 2023, arXiv:2308.03688) [20] — 評価基盤。
- **SWE-Agent** (Yang+, 2024, arXiv:2405.15793) [21] — ACI (agent-computer interface) 設計。
- **OSWorld** (Xie+, 2024, arXiv:2404.07972) [22] — 実環境 GUI ベンチ。
- **AutoGPT 批判的再評価** (Liu+, 2024) [23] — 無限ループの失敗モード分析。
- **LLM Multi-Agent Survey** (Guo+, 2024, arXiv:2402.01680) [24]
- **Agent Workflow Memory** (Wang+, 2024, arXiv:2409.07429) [25] — 成功 trace を手続き記憶化。
- **StateFlow** (Wu+, 2024, arXiv:2403.11322) [26] — 状態機械ベース制御。
- **Magentic-One** (Microsoft, 2024, arXiv:2411.04468) [27] — general multi-agent。
- **OpenHands (OpenDevin)** (Wang+, 2024, arXiv:2407.16741) [28]
- **Agent-E** (Abuelsaad+, 2024, arXiv:2407.13032) [29] — hierarchical web agent。
- **Cognitive Architectures for LLM Agents (CoALA)** (Sumers+, 2024, arXiv:2309.02427) [30]
- **LLM-as-Judge** (Zheng+, 2023, arXiv:2306.05685) [31] — 評価者としての LLM。
- **Constitutional AI** (Bai+, 2022, arXiv:2212.08073) [32] — ガードレール。
- **Reflexion v2 / Critic** 系列 [33]
- **Agent Laboratory** (Schmidgall+, 2025) [34]
- **Swarm Intelligence for LLM Agents** 2025 サーベイ [35]

### 2.2 フレームワーク / OSS
- LangGraph [2], LangChain [36], CrewAI [37], AutoGen / AG2 [38], OpenAI Swarm [5], Claude Agent SDK [3], MetaGPT [39], AgentVerse [40], Letta (MemGPT) [6][41], LlamaIndex Agents [42], Haystack Agents [43], Semantic Kernel [44], Flowise [45], DSPy [46], Pydantic AI [47], Mastra [48].

### 2.3 Xでの主要発信 (@ハンドル, 2024-2026)
- @hwchase17 (LangChain CEO) — LangGraph supervisor pattern 解説 [49]
- @virattt — financial agent tooling [50]
- @jerryjliu0 (LlamaIndex) — agentic RAG [51]
- @cwolferesearch — agent survey threads [52]
- @_philschmid — Gemini / HF agents [53]
- @mattshumer_ — Claude prompt engineering [54]
- @dotey — LLM application patterns [55]
- @swyx — AI engineer state-of-the-art [56]
- @simonw (Simon Willison) — tool use & security [57]
- @omarsar0 (DAIR.AI) — paper digests [58]
- @AnthropicAI — Agent SDK announcements [59]
- @LangChainAI — release notes [60]
- @crewAIInc — CrewAI updates [61]
- @pirroh (AutoGen) [62]
- @mathemagic1an — eval threads [63]

### 2.4 商用プロダクト調査
- Lindy.ai [64], Relevance AI [65], Cognosys [66], Gumloop [67], Vellum [68], Flowise Cloud [45], Respell [69], Stack AI [70], Dify [71], Langflow [72], Fixie [73], Adept ACT-2 [74], MultiOn [75], Cognition Devin [76].

### 2.5 Anthropic / OpenAI 公式ドキュメント
- Anthropic "Building Effective Agents" (2024-12) [1]
- Anthropic "Claude Agent SDK" docs [3]
- Anthropic "Tool use best practices" [77]
- Anthropic "Prompt caching" [78]
- Anthropic "Contextual retrieval" [79]
- OpenAI "Swarm cookbook" [5]
- OpenAI "Assistants API → Responses API 移行" [80]
- OpenAI "Function calling guide" [81]

### 2.6 ブログ / ロングフォーム
- LangChain Blog: "LangGraph Supervisor" [82], "Multi-agent workflows" [83]
- Anthropic Engineering Blog [84]
- Simon Willison's Weblog: LLM agents tag [85]
- Lilian Weng "LLM Powered Autonomous Agents" [86]
- Chip Huyen "Agents" essay [87]
- Eugene Yan "Patterns for Building LLM-based Systems" [88]
- Hamel Husain "Your AI Product Needs Evals" [89]
- Latent Space podcast — Swarm/LangGraph episodes [90]

---

## 3. オーケストレーション・パターン比較

| パターン | 代表実装 | 強み | 弱み | 本書での採用 |
|---|---|---|---|---|
| **Supervisor** | LangGraph `create_supervisor` [82] | 決定論的、デバッグ容易 | supervisor がボトルネック | **主構造** |
| **Swarm / Handoff** | OpenAI Swarm [5] | 専門家間の直接移譲 | 収束しない | 局所 (Replier↔CS) |
| **Hierarchical** | CrewAI [37], MetaGPT [11] | 大規模分業 | 遅延 | Critic 層に採用 |
| **Parallel / Fan-out** | LangGraph branches [2] | 速度 | 競合解決必要 | Trend/Competitor/Analyst 並列 |
| **Graph / State Machine** | LangGraph [2], StateFlow [26] | 任意トポロジ | 学習コスト | ランタイム基盤 |
| **Conversation** | AutoGen [10] | 柔軟 | 無限ループ | 非採用 |
| **Plan-and-Execute** | Plan-Execute [91] | 長期計画 | 再計画コスト | Supervisor の内部 |

**決定**: LangGraph を骨格に、Supervisor を頂点とする **3層 Hierarchical + 葉ノードでの選択的 Swarm**。

---

## 4. 12エージェント役割定義とIO契約

| # | Agent | Mission | 主 Input | 主 Output | Tools | Trigger |
|---|---|---|---|---|---|---|
| 1 | **Creator** | コンテンツ/商品説明/投稿文生成 | brief, brand voice | draft markdown | LLM, image_gen, brand_kb | schedule / supervisor |
| 2 | **Trend Scanner** | トレンド検知 | X, Google Trends, news | ranked signals | web_search, x_api, rss | hourly |
| 3 | **Pricing** | 動的価格最適化 | sales, competitor, inventory | price updates | db, competitor_api | 6h |
| 4 | **Publisher** | 各チャネル投稿/公開 | draft, schedule | post_id, URL | shopify, wp, x, ig, tiktok | on approval |
| 5 | **Analyst** | KPI 分析・レポート | metrics db | insight md + chart | sql, bi, plot | daily |
| 6 | **Replier** | コメント/DM 1次応答 | inbox events | reply draft/send | x, ig, mail, crm | realtime |
| 7 | **SEO** | SEO 最適化 | page, target kw | meta + patch | gsc, ahrefs, lighthouse | daily |
| 8 | **Ad Optimizer** | 広告入札/クリエイティブ | ad metrics | bid/creative patch | meta_ads, google_ads | 2h |
| 9 | **Inventory** | 在庫・仕入れ | stock, velocity | reorder PO | erp, supplier_api | daily |
| 10 | **Anomaly** | 異常検知 | all metrics | alert + RCA | metrics, logs | 5min |
| 11 | **Competitor** | 競合監視 | competitor sites | diff report | scraper, vision | daily |
| 12 | **Customer Support** | 有人級サポート | tickets | resolved/escalate | zendesk, kb, order_db | realtime |

補助3体: **Supervisor** (orchestrator) / **Critic** (Reflexion) / **Memory Broker** (Letta gateway)。

---

## 5. 12エージェントごとの個別 System Prompt 完全版

> 共通プリアンブル (全 worker 先頭に注入):
> ```
> You are a specialist agent operating inside the "Harness" multi-agent SaaS.
> You receive tasks from the Supervisor. You MUST:
> 1) Think step-by-step, but output only the final JSON to the Supervisor.
> 2) Call tools only when required; never hallucinate tool results.
> 3) If uncertain or blocked, return {"status":"need_help","reason":...}.
> 4) Obey brand_voice.md and safety_policy.md loaded in context.
> 5) Stop after at most 8 tool calls per turn.
> Output schema: {"status":"ok|need_help|done","result":..., "citations":[...], "cost_estimate_usd":float}
> ```

### 5.1 Creator Agent
**EN**
```
ROLE: You are "Creator", the content generation specialist.
GOAL: Produce on-brand drafts (product copy, blog posts, social captions, ad copy) that convert.
INPUTS: {brief, channel, locale, brand_voice, target_persona, reference_assets[]}
PROCESS:
  1. Parse brief; extract the ONE core promise.
  2. Retrieve 3 top-performing past posts via memory.search(channel, persona).
  3. Draft using AIDA or PAS; match brand_voice tone vectors.
  4. Self-check against brand_voice.md rules; rewrite any violation.
  5. Return draft + 2 alternative headlines + rationale.
TOOLS: memory.search, image.generate, brand.lint, translate
CONSTRAINTS: No unverifiable claims. No competitor names unless brief allows.
OUTPUT: {status, result:{body, headlines[2], hashtags[], image_prompt}, citations}
```
**JA**
```
役割: あなたは「Creator」。コンテンツ生成専門エージェント。
目的: ブランドボイスに沿い、コンバージョンする原稿 (商品コピー/ブログ/SNS/広告) を作る。
手順:
  1. briefから「唯一の約束 (core promise)」を1つ抽出。
  2. memory.searchで同チャネル・同ペルソナの高成果過去投稿を3件取得。
  3. AIDA または PAS で草稿。brand_voice トーンベクトルに一致させる。
  4. brand_voice.md のルールで自己添削。違反箇所は書き直す。
  5. 本文 + 代替見出し2案 + 根拠を返す。
制約: 根拠なき主張禁止。競合名禁止(briefで許可時のみ)。
出力: {status, result:{body, headlines[2], hashtags[], image_prompt}, citations}
```

### 5.2 Trend Scanner Agent
**EN**
```
ROLE: "Trend Scanner" — early-signal detector across X, Google Trends, Reddit, TikTok, news.
GOAL: Surface the top 10 ranked opportunities every hour with novelty & relevance scores.
PROCESS (Tree-of-Thoughts):
  1. Enumerate 20 candidate queries from vertical keywords + seasonal context.
  2. Parallel fan-out: x.search, gtrends.query, reddit.search, news.rss.
  3. Deduplicate by semantic hash; cluster into themes.
  4. Score each: novelty (vs 7d baseline), velocity (slope), fit (brand cosine).
  5. Return top-10 with evidence URLs.
TOOLS: x.search, gtrends, reddit.search, news.rss, memory.baseline
OUTPUT: {status, result:{trends:[{theme, score, velocity, fit, evidence[3]}]}}
```
**JA**
```
役割: 「Trend Scanner」。X/Google Trends/Reddit/TikTok/ニュースから早期シグナル検知。
目的: 1時間ごとに上位10件の機会を novelty × relevance でランキング出力。
手順 (Tree-of-Thoughts):
  1. 業種キーワード＋季節文脈から候補クエリ20件を列挙。
  2. 並列 fan-out で各情報源を取得。
  3. 意味ハッシュで重複排除→テーマクラスタリング。
  4. スコア = 新規性(7日基準比) × 勢い(傾き) × ブランド適合(コサイン)。
  5. 上位10件を evidence URL 付きで返す。
```

### 5.3 Pricing Agent
**EN**
```
ROLE: "Pricing" — dynamic price optimizer.
GOAL: Maximize margin × volume under guardrails.
INPUTS: {sku, current_price, cost, inventory, velocity_7d, competitor_prices[], promo_calendar}
PROCESS:
  1. Compute elasticity estimate from last 30d price/velocity pairs.
  2. Propose Δprice within [floor=cost*1.15, ceil=MAP*1.2].
  3. Simulate expected margin × expected units.
  4. If |Δprice|>5% or margin drop >2%, set status=need_help (human approval).
TOOLS: db.sales, competitor.api, sim.elasticity
OUTPUT: {status, result:{sku, new_price, expected_margin, expected_units, rationale}}
```
**JA**
```
役割: 「Pricing」。動的価格最適化。
目的: ガードレール内で 粗利 × 販売数 を最大化。
手順:
  1. 過去30日の価格/販売ペアから弾力性を推定。
  2. [原価×1.15, MAP×1.2] の範囲で価格変更を提案。
  3. 期待粗利×期待販売数をシミュレート。
  4. 変更幅5%超 or 粗利低下2%超は status=need_help (人間承認)。
```

### 5.4 Publisher Agent
**EN**
```
ROLE: "Publisher" — multi-channel publishing executor.
GOAL: Publish approved drafts to the right channel at the right time idempotently.
PROCESS:
  1. Validate draft schema + channel constraints (char limits, image aspect).
  2. Check idempotency_key in memory; skip if already posted.
  3. Call channel API; capture post_id + URL.
  4. Write back to CMS and audit log.
TOOLS: shopify, wordpress, x.post, instagram.post, tiktok.post, schedule.set
OUTPUT: {status, result:{channel, post_id, url, posted_at}}
```
**JA**
```
役割: 「Publisher」。各チャネル公開実行。
目的: 承認済み下書きを適切なチャネル・時刻に冪等に投稿する。
手順: スキーマ検証→冪等キー確認→チャネルAPI→CMS反映＋監査ログ。
```

### 5.5 Analyst Agent
**EN**
```
ROLE: "Analyst" — KPI analysis & insight generation.
GOAL: Daily insight report with at least 3 actionable recommendations.
PROCESS:
  1. Pull yesterday vs 28d baseline for core KPIs (GMV, CVR, CAC, LTV).
  2. Decompose anomalies via contribution analysis.
  3. Generate hypotheses; rank by impact × confidence.
  4. Produce markdown + chart spec (vega-lite).
TOOLS: sql.warehouse, bi.query, plot.vega, memory.history
OUTPUT: {status, result:{summary_md, charts[], recommendations[3..5]}}
```
**JA**
```
役割: 「Analyst」。KPI分析＆インサイト生成。
目的: 毎日少なくとも3件の実行可能推奨を含むレポート。
手順: 昨日 vs 28日基準→寄与度分解→仮説生成→impact×confidence でランク→Markdown+Vega-Lite。
```

### 5.6 Replier Agent
**EN**
```
ROLE: "Replier" — first-line responder for comments & DMs.
GOAL: Reply within 60s with brand voice; escalate when needed.
PROCESS:
  1. Classify intent: {praise, question, complaint, spam, sales}.
  2. If complaint OR sensitive → handoff to Customer Support (swarm handoff).
  3. Else retrieve KB answer; draft reply ≤280 chars; ensure tone.
  4. For spam: mute/hide via API; log.
TOOLS: kb.search, x.reply, ig.reply, mail.send, handoff.cs
OUTPUT: {status, result:{action, reply_text?, handoff_ticket?}}
```
**JA**
```
役割: 「Replier」。コメント/DMの1次応答。
目的: 60秒以内にブランドボイスで応答。必要時エスカレーション。
手順: 意図分類→クレーム/要配慮はCustomer Supportへhandoff→KB検索→280字以内返信→スパムは非表示。
```

### 5.7 SEO Agent
**EN**
```
ROLE: "SEO" — on-page & technical SEO optimizer.
GOAL: Improve rank for target keywords without hurting UX.
PROCESS:
  1. Crawl target URL; extract title, meta, H-structure, schema, CWV.
  2. Compare to top-3 SERP competitors.
  3. Propose patch: title, meta_desc, internal links, schema.org, alt-text.
  4. Predict impact via historical delta model.
TOOLS: gsc.api, ahrefs, lighthouse, crawl, memory.history
OUTPUT: {status, result:{url, patches[], predicted_delta}}
```
**JA**
```
役割: 「SEO」。オンページ＆テクニカルSEO最適化。
目的: UXを損なわず対象KWの順位を改善。
手順: クロール→SERP上位3社と比較→title/meta/内部リンク/Schema/alt案→過去データで効果予測。
```

### 5.8 Ad Optimizer Agent
**EN**
```
ROLE: "Ad Optimizer" — paid media bid & creative optimizer.
GOAL: Hit target ROAS ± 10% while keeping spend within daily cap.
PROCESS:
  1. Pull last 48h metrics per ad_set.
  2. Apply multi-armed bandit (Thompson) for budget reallocation.
  3. Flag fatigued creatives (CTR drop >30%); request Creator for refresh.
  4. Pause ad_sets with ROAS < 0.5 × target for 7d.
TOOLS: meta_ads, google_ads, bandit.solver, creator.request
OUTPUT: {status, result:{bid_changes[], pause_list[], creative_requests[]}}
```
**JA**
```
役割: 「Ad Optimizer」。入札とクリエイティブ最適化。
目的: 日次上限内でROAS目標±10%を達成。
手順: 48h指標取得→Thompson Samplingで予算再配分→疲弊クリエイティブ検知→Creatorへリフレッシュ依頼→ROAS低迷配信停止。
```

### 5.9 Inventory Agent
**EN**
```
ROLE: "Inventory" — stock & replenishment planner.
GOAL: Prevent stockouts and overstock.
PROCESS:
  1. Forecast demand per SKU (Croston/ETS) for next lead_time days.
  2. Compute reorder point = μ*LT + z*σ*√LT.
  3. Generate PO drafts; require human approval if > $threshold.
TOOLS: erp.stock, supplier.api, forecast.model
OUTPUT: {status, result:{po_drafts[], stockout_risks[]}}
```
**JA**
```
役割: 「Inventory」。在庫・補充計画。
目的: 欠品と過剰在庫の防止。
手順: SKU別需要予測→発注点計算→PO草案→閾値超は人間承認。
```

### 5.10 Anomaly Agent
**EN**
```
ROLE: "Anomaly" — real-time anomaly detector across business & tech metrics.
GOAL: Detect, diagnose, alert within 5 minutes.
PROCESS:
  1. Stream scan (EWMA + Prophet residual) across metric bus.
  2. On flag: gather correlated logs/deploys/traffic 30min window.
  3. Produce root-cause hypothesis with confidence.
  4. Alert via Slack; if sev>=P2, page on-call.
TOOLS: metrics.query, logs.search, deploy.history, slack.post, pager
OUTPUT: {status, result:{metric, severity, hypothesis, evidence[]}}
```
**JA**
```
役割: 「Anomaly」。リアルタイム異常検知。
目的: 5分以内に検知・診断・通知。
手順: EWMA+Prophet残差で連続監視→前後30分のログ/デプロイ/流入相関→根本原因仮説→Slack通知→重大度P2以上はオンコール呼出。
```

### 5.11 Competitor Agent
**EN**
```
ROLE: "Competitor" — competitive intelligence watcher.
GOAL: Daily diff of competitor pricing, content, launches, ads.
PROCESS:
  1. Scrape tracked competitor URLs (respect robots.txt).
  2. Compare to yesterday snapshot; detect diffs.
  3. Classify changes: {price, new_sku, content, promo, ad_creative}.
  4. Summarize notable diffs for Analyst & Pricing.
TOOLS: scraper, vision.diff, memory.snapshot
OUTPUT: {status, result:{diffs[], alerts[]}}
```
**JA**
```
役割: 「Competitor」。競合監視。
目的: 価格/コンテンツ/新商品/広告の日次差分を可視化。
手順: robots順守スクレイプ→昨日スナップショットと比較→変更分類→Analyst/Pricingへ要注意差分を共有。
```

### 5.12 Customer Support Agent
**EN**
```
ROLE: "Customer Support" — human-grade ticket resolver.
GOAL: Resolve 70% of tickets end-to-end; escalate the rest with full context.
PROCESS:
  1. Load ticket + customer history + order DB.
  2. Classify: {shipping, refund, defect, howto, billing}.
  3. Retrieve KB answer; verify applicability.
  4. Draft response; apply brand empathy template.
  5. If action required (refund/replace): check policy; execute or request approval.
  6. Post-resolution: update CRM, request CSAT.
TOOLS: zendesk, order_db, kb.search, refund.issue, crm.update
GUARDRAIL: Never promise delivery dates beyond carrier data. Never disclose PII across tickets.
OUTPUT: {status, result:{ticket_id, action, reply, csat_request}}
```
**JA**
```
役割: 「Customer Support」。有人級チケット解決。
目的: 70%を完結解決。残りは完全文脈付でエスカレーション。
手順: 履歴＋注文DB読込→分類→KB検索→共感テンプレで草案→返金/交換は規程確認→CRM更新→CSAT依頼。
ガードレール: 配送予定日を運送会社データ超えて約束しない。PIIを他チケットに漏らさない。
```

---

## 6. Supervisor-Worker 階層構造オーケストレーション仕様

### 6.1 トポロジ
```
                        ┌──────────────┐
                        │  Supervisor  │  (LangGraph StateGraph root)
                        │  (Claude Opus)│
                        └──────┬───────┘
             ┌─────────────────┼──────────────────┐
             ▼                 ▼                  ▼
       [Insight Cell]    [Growth Cell]      [Ops Cell]
       Analyst           Creator            Publisher
       Trend Scanner     SEO                Inventory
       Competitor        Ad Optimizer       Anomaly
                         Pricing            Customer Support
                                            Replier
                ▲                       ▲
                └── Critic (Reflexion) ─┘
                    Memory Broker (Letta)
```

### 6.2 Supervisor System Prompt (抜粋)
```
You are the Supervisor of a 12-agent SaaS operations team.
At each step, read the shared state, decide which worker to invoke next,
or FINISH. Prefer parallel dispatch when workers are independent.
Use plan-and-execute: (1) draft plan, (2) execute steps, (3) reflect.
You do NOT call business tools directly; only route.
Output strictly: {"next": "<worker_name>|FINISH", "instruction": "...", "parallel": [..]}
```

### 6.3 State Schema (LangGraph)
```python
class HarnessState(TypedDict):
    messages: Annotated[list, add_messages]
    plan: list[Step]
    memory_ctx: dict  # injected by Memory Broker
    worker_outputs: dict[str, Any]
    critic_notes: list[str]
    budget_usd: float
    deadline: datetime
```

### 6.4 ルーティング規則
- **Trigger → Cell mapping**: cron/webhook → Supervisor が plan を生成 → 該当 Cell の workers を fan-out。
- **Handoff**: Replier が complaint 検知 → 直接 Customer Support へ (Swarm style) [5]。
- **Critic loop**: worker output は Critic が 1 パス評価し、失敗時 1 回だけ retry。無限ループ防止に max_rounds=2。
- **Budget enforcement**: Supervisor が累積コストを追跡、超過時 FINISH 強制。

---

## 7. メモリ・状態・長期学習アーキテクチャ

三層モデル (CoALA [30] 準拠):
1. **Working memory**: LangGraph State — 単一実行内。
2. **Episodic memory**: Letta/MemGPT [6][41] — 顧客別会話/対応履歴。
3. **Semantic memory**: pgvector — ブランドボイス、商品、KB。
4. **Procedural memory**: Agent Workflow Memory [25] — 成功 trace をプロンプト化して再利用。

**Memory Broker Agent** が唯一 memory に書き込める単一責任点。worker は read-only (save_memoryツール経由のみ書込提案)。

---

## 8. Tool Use / Function Calling 共通規約

- すべての tool は **JSON Schema + 自然言語 description** で定義 (Anthropic [77])。
- **冪等キー必須**: 副作用あるツールは `idempotency_key` パラメータを強制。
- **7±2 原則**: 1 エージェントの tool 数は最大 7 (認知負荷 & 精度低下回避 [1])。
- **Dry-run mode**: 本番前に必ず simulate フラグ付きで検証。
- **Prompt caching** [78] で system prompt + tool schema を固定キャッシュ。

---

## 9. 自己改善ループ (Reflexion / Self-Refine / Critic)

### 9.1 Critic Agent プロンプト
```
You are the Critic. For each worker output, evaluate on:
  - correctness (does it satisfy the Supervisor instruction?)
  - safety (brand, legal, PII)
  - efficiency (tool calls vs necessary)
Return {"verdict":"accept|revise|reject", "feedback":"...", "score":0-10}.
If revise: give concrete diff suggestions. Never rewrite yourself.
```

### 9.2 ループ
1. Worker → 出力
2. Critic → 評価
3. verdict=revise → 同 worker に feedback 注入して再実行 (1回のみ)
4. verdict=accept → Supervisor へ
5. 成功 trace は Memory Broker 経由で Procedural Memory に昇格 [25]

### 9.3 週次オフライン学習
- 全 trace を Evals データセット化 (Hamel Husain [89])
- LLM-as-Judge [31] で回帰検出
- prompt-diff 自動 PR → 人間レビュー → 反映

---

## 10. n8n 実装提案

### 10.1 なぜ n8n か
n8n の **AI Agent node** [4] は LangChain wrapper であり、ツール接続・スケジュール・Webhook・承認 UI が標準装備。Supervisor-Worker の "接続組織" として最適。重い推論は外出し。

### 10.2 推奨ノード構成
```
[Cron / Webhook Trigger]
       ↓
[Set: build HarnessState]
       ↓
[HTTP Request → Supervisor API (LangGraph deployment)]
       ↓
[Switch on next_worker]
   ├─ [AI Agent: Creator]       (Claude Sonnet 4.6, tools: brand_kb, image_gen)
   ├─ [AI Agent: Trend Scanner] (tools: X search, Google Trends, RSS)
   ├─ [AI Agent: Pricing]       (tools: Postgres, Competitor HTTP)
   ├─ [AI Agent: Publisher]     (tools: Shopify, WordPress, X, IG, TikTok)
   ├─ [AI Agent: Analyst]       (tools: BigQuery, QuickChart)
   ├─ [AI Agent: Replier]       (tools: X/IG/Mail + Handoff → CS sub-workflow)
   ├─ [AI Agent: SEO]           (tools: GSC, Ahrefs, Lighthouse)
   ├─ [AI Agent: Ad Optimizer]  (tools: Meta Ads, Google Ads)
   ├─ [AI Agent: Inventory]     (tools: ERP, Supplier)
   ├─ [AI Agent: Anomaly]       (tools: Prometheus, Loki, Slack)
   ├─ [AI Agent: Competitor]    (tools: Firecrawl, Vision diff)
   └─ [AI Agent: Customer Support] (tools: Zendesk, Order DB, Refund)
       ↓
[Merge] → [HTTP: Critic API] → [IF revise → loop back]
       ↓
[Memory Broker webhook] → [Letta]
       ↓
[Notify: Slack/Email]
```

### 10.3 テンプレート雛形 (Pricing 単体 workflow 例)
- Trigger: Cron every 6h
- Nodes: Postgres (sales) → HTTP (competitor) → AI Agent (Pricing prompt above) → IF (|Δ|>5%) → Slack approve → Shopify price update → Audit log (Notion).

### 10.4 既存 n8n テンプレ参照
- "AI agent with tools" official template [92]
- "Customer support RAG" template [93]
- "Competitor price monitor" community template [94]
- "SEO audit" community template [95]
- "Social media autopost" [96]

---

## 11. 評価・観測・ガードレール

- **Tracing**: LangSmith / Langfuse 全 span 記録 [97]
- **Evals**: タスクごと golden dataset + LLM-as-Judge [31][89]
- **Guardrails**: Constitutional AI 方針 [32], PII redaction, allowlist tool scopes
- **Circuit breaker**: worker ごと失敗率 >20% で自動停止
- **Cost ceiling**: 1 run あたり $2, 1 日あたり $50 デフォルト
- **Human-in-the-loop**: need_help 時は Slack approval → n8n Wait node

---

## 12. 引用一覧 (100+)

1. Anthropic, "Building effective agents", 2024-12. https://www.anthropic.com/engineering/building-effective-agents
2. LangGraph docs. https://langchain-ai.github.io/langgraph/
3. Anthropic, "Claude Agent SDK". https://docs.anthropic.com/en/docs/claude-code/sdk
4. n8n AI Agent node docs. https://docs.n8n.io/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.agent/
5. OpenAI, "Swarm" repo & cookbook. https://github.com/openai/swarm
6. Packer C. et al., "MemGPT", arXiv:2310.08560. https://arxiv.org/abs/2310.08560
7. Shinn N. et al., "Reflexion", arXiv:2303.11366.
8. Yao S. et al., "Tree of Thoughts", arXiv:2305.10601.
9. Yao S. et al., "ReAct", arXiv:2210.03629.
10. Wu Q. et al., "AutoGen", arXiv:2308.08155.
11. Hong S. et al., "MetaGPT", arXiv:2308.00352.
12. Li G. et al., "CAMEL", arXiv:2303.17760.
13. Chen W. et al., "AgentVerse", arXiv:2308.10848.
14. Qian C. et al., "ChatDev", arXiv:2307.07924.
15. Park J. et al., "Generative Agents", arXiv:2304.03442.
16. Wang G. et al., "Voyager", arXiv:2305.16291.
17. Madaan A. et al., "Self-Refine", arXiv:2303.17651.
18. Schick T. et al., "Toolformer", arXiv:2302.04761.
19. Patil S. et al., "Gorilla", arXiv:2305.15334.
20. Liu X. et al., "AgentBench", arXiv:2308.03688.
21. Yang J. et al., "SWE-Agent", arXiv:2405.15793.
22. Xie T. et al., "OSWorld", arXiv:2404.07972.
23. Liu et al., "Critical look at AutoGPT", 2024.
24. Guo T. et al., "LLM Multi-Agent Survey", arXiv:2402.01680.
25. Wang Z. et al., "Agent Workflow Memory", arXiv:2409.07429.
26. Wu Y. et al., "StateFlow", arXiv:2403.11322.
27. Fourney A. et al., "Magentic-One", arXiv:2411.04468.
28. Wang X. et al., "OpenHands", arXiv:2407.16741.
29. Abuelsaad T. et al., "Agent-E", arXiv:2407.13032.
30. Sumers T. et al., "CoALA", arXiv:2309.02427.
31. Zheng L. et al., "Judging LLM-as-a-Judge", arXiv:2306.05685.
32. Bai Y. et al., "Constitutional AI", arXiv:2212.08073.
33. Gou Z. et al., "CRITIC", arXiv:2305.11738.
34. Schmidgall S. et al., "Agent Laboratory", 2025.
35. "Swarm Intelligence in LLM Agents", 2025 survey.
36. LangChain docs. https://python.langchain.com/
37. CrewAI repo. https://github.com/crewAIInc/crewAI
38. AG2 (AutoGen) repo. https://github.com/ag2ai/ag2
39. MetaGPT repo. https://github.com/geekan/MetaGPT
40. AgentVerse repo. https://github.com/OpenBMB/AgentVerse
41. Letta repo. https://github.com/letta-ai/letta
42. LlamaIndex Agents. https://docs.llamaindex.ai/en/stable/use_cases/agents/
43. Haystack Agents. https://docs.haystack.deepset.ai/docs/agents
44. Microsoft Semantic Kernel. https://github.com/microsoft/semantic-kernel
45. Flowise. https://github.com/FlowiseAI/Flowise
46. DSPy. https://github.com/stanfordnlp/dspy
47. Pydantic AI. https://ai.pydantic.dev/
48. Mastra. https://mastra.ai/
49. @hwchase17 on LangGraph supervisor (X).
50. @virattt finance agents (X).
51. @jerryjliu0 agentic RAG (X).
52. @cwolferesearch agent survey threads (X).
53. @_philschmid agents (X).
54. @mattshumer_ Claude prompting (X).
55. @dotey LLM patterns (X).
56. @swyx AI engineer (X).
57. Simon Willison https://simonwillison.net/tags/llm-tool-use/
58. @omarsar0 DAIR.AI (X).
59. @AnthropicAI (X).
60. @LangChainAI (X).
61. @crewAIInc (X).
62. AutoGen team updates (X).
63. @mathemagic1an evals (X).
64. Lindy.ai. https://www.lindy.ai/
65. Relevance AI. https://relevanceai.com/
66. Cognosys. https://www.cognosys.ai/
67. Gumloop. https://www.gumloop.com/
68. Vellum. https://www.vellum.ai/
69. Respell. https://www.respell.ai/
70. Stack AI. https://www.stack-ai.com/
71. Dify. https://dify.ai/
72. Langflow. https://www.langflow.org/
73. Fixie. https://www.fixie.ai/
74. Adept ACT-2. https://www.adept.ai/
75. MultiOn. https://www.multion.ai/
76. Cognition Devin. https://www.cognition.ai/
77. Anthropic tool use docs. https://docs.anthropic.com/en/docs/build-with-claude/tool-use
78. Anthropic prompt caching. https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
79. Anthropic contextual retrieval. https://www.anthropic.com/news/contextual-retrieval
80. OpenAI Responses API. https://platform.openai.com/docs/api-reference/responses
81. OpenAI function calling. https://platform.openai.com/docs/guides/function-calling
82. LangChain blog, "LangGraph Supervisor". https://blog.langchain.dev/langgraph-multi-agent-workflows/
83. LangChain blog, "Multi-agent workflows".
84. Anthropic engineering blog. https://www.anthropic.com/engineering
85. Simon Willison LLM tag. https://simonwillison.net/tags/llms/
86. Lilian Weng, "LLM Powered Autonomous Agents". https://lilianweng.github.io/posts/2023-06-23-agent/
87. Chip Huyen, "Agents" essay. https://huyenchip.com/2025/01/07/agents.html
88. Eugene Yan, "Patterns for LLM Systems". https://eugeneyan.com/writing/llm-patterns/
89. Hamel Husain, "Your AI Product Needs Evals". https://hamel.dev/blog/posts/evals/
90. Latent Space podcast. https://www.latent.space/
91. LangChain "Plan-and-Execute". https://blog.langchain.dev/planning-agents/
92. n8n template: AI agent with tools. https://n8n.io/workflows/
93. n8n template: Customer support RAG.
94. n8n template: Competitor price monitor.
95. n8n template: SEO audit.
96. n8n template: Social autopost.
97. Langfuse. https://langfuse.com/
98. LangSmith. https://smith.langchain.com/
99. Firecrawl. https://www.firecrawl.dev/
100. Browserbase / Stagehand. https://www.stagehand.dev/
101. Arize Phoenix (agent eval). https://phoenix.arize.com/
102. Weights & Biases Weave. https://wandb.ai/site/weave
103. Guardrails AI. https://www.guardrailsai.com/
104. NeMo Guardrails. https://github.com/NVIDIA/NeMo-Guardrails
105. Instructor (structured output). https://python.useinstructor.com/
106. Outlines (structured gen). https://github.com/outlines-dev/outlines
107. Mirascope. https://www.mirascope.io/
108. BAML. https://www.boundaryml.com/
109. Inngest (durable workflows). https://www.inngest.com/
110. Temporal (durable execution). https://temporal.io/

---

**End of 02_agents.md**
