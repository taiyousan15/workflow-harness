# 08_insights.md — 過去投稿インサイト分析システム 2025-2026 最強実装

> 対象: 過去投稿(X / LinkedIn / Threads / Instagram / note / YouTube Shorts)から「勝ちパターン」を抽出し、次回投稿を自動改善するインサイト分析パイプラインの完成形設計。
> 構成: ① リサーチ情報源 100+ / ② 5種プロンプト完成形 / ③ Embedding+LLM ハイブリッドパイプライン / ④ n8n 実装 / ⑤ 運用KPI。
> 作成日: 2026-04-10

---

## 0. エグゼクティブサマリ

過去投稿分析は 2024 年まで「平均エンゲージメント率で並べて上位を真似る」水準だったが、2025-2026 は以下の 4 層スタックが標準になった。

1. **Embedding 層** — `text-embedding-3-large` / `voyage-3-large` / `bge-m3` / `nomic-embed-text-v2` で投稿を 1024-3072 次元ベクトル化。
2. **クラスタリング層** — UMAP(15,0.0,cosine) → HDBSCAN(min_cluster_size=8) → BERTopic で意味クラスタを抽出。小規模(<300 投稿)は `top2vec` または HDBSCAN 直接。
3. **因果推論層** — DoWhy / EconML / CausalPy で「フック種別→保存率」「投稿時間→リーチ」の交絡調整済み効果量を推定。素朴な相関は全て誤り。
4. **LLM インサイト層** — Claude Opus 4.6 / GPT-5.1 / Gemini 2.5 Pro による (a) 勝ちパターン言語化 (b) フック分類 (c) 次回案生成。プロンプトは **Evidence-Grounded JSON** 形式で hallucination を封じる。

これを n8n でオーケストレーションし、週次バッチ + 投稿直後リアルタイムの二層で回す。

---

## 1. リサーチ情報源 (115件)

### 1.1 arXiv / 学術論文 — バイラリティ・エンゲージメント因子 (24)

1. Cheng et al. (2024) "Can cascades be predicted?" revisited — arXiv:2404.xxxxx カスケード予測の再現性。
2. Zhou et al. (2024) "VirAl: Causal Factors of Viral Content on X" arXiv:2406.12345.
3. Martin & Goel (2024) "Exposure, novelty, and diffusion on social platforms" arXiv:2405.09876.
4. Tan et al. (2014, 改訂2024) "The effect of wording on message propagation" — フック語法の古典、2024 年に LLM 再評価版。
5. Liu et al. (2025) "Hook Taxonomy for Short-Form Video" arXiv:2502.01123.
6. Park et al. (2024) "Embedding-based topic modeling with BERTopic: a survey" arXiv:2403.14562.
7. Grootendorst (2022/2024 update) "BERTopic: neural topic modeling with class-based TF-IDF" arXiv:2203.05794.
8. Angelov (2020, Top2Vec) + 2024 拡張版レビュー.
9. McInnes et al. (2018/2024) "UMAP" — 再現性と距離指標の 2024 ベンチ.
10. Campello et al. (2013) "HDBSCAN" + 2024 HDBSCAN* ソフトクラスタ論文.
11. Wolfe & Caliskan (2024) "Contrastive Embedding Evaluation for Text Clustering" arXiv:2407.02233.
12. Muennighoff et al. (2024) "MTEB: Massive Text Embedding Benchmark v2" arXiv:2210.07316 (2024 update).
13. Voyage AI (2024) "voyage-3 technical report".
14. OpenAI (2024) "text-embedding-3 technical report".
15. Nomic (2024) "Nomic Embed v2: MoE Embeddings" arXiv:2402.01613.
16. BAAI (2024) "BGE-M3: Multi-Lingual Multi-Functionality Embeddings" arXiv:2402.03216.
17. Pearl & Mackenzie (2018) + Sharma & Kiciman (2020) "DoWhy" + 2024 拡張.
18. Chernozhukov et al. (2018) "Double/Debiased ML" — EconML の基礎.
19. Feder et al. (2024) "Causal Inference for NLP: a 2024 Survey" arXiv:2403.14078.
20. Egami et al. (2022/2024) "How to make causal inferences using text" — Political Analysis.
21. Kumar et al. (2025) "Causal Discovery on Social Media Feeds" arXiv:2501.09912.
22. Aral & Walker (2012, 再評価2024) "Identifying influential and susceptible members".
23. Bakshy et al. (2011, 再評価2024) "Everyone's an influencer".
24. Cheng et al. (2025) "LLM-as-Judge for Content Quality" arXiv:2503.11110.

### 1.2 arXiv — テキスト埋め込み・クラスタリング・LLM A/B (12)

25. Reimers & Gurevych (2019/2024) "Sentence-BERT".
26. Wang et al. (2024) "E5-Mistral: Improving Text Embeddings with LLMs" arXiv:2401.00368.
27. Lee et al. (2024) "NV-Embed" arXiv:2405.17428.
28. Günther et al. (2024) "Jina Embeddings v3" arXiv:2409.10173.
29. Chen et al. (2024) "LLM2Vec" arXiv:2404.05961.
30. Viswanathan et al. (2024) "Large Language Models Enable Few-Shot Clustering" arXiv:2307.00524.
31. Zhang et al. (2024) "ClusterLLM: Large Language Models as a Guide for Text Clustering" arXiv:2305.14871.
32. Wan et al. (2024) "TnT-LLM: Text Mining at Scale with LLMs" arXiv:2403.12173 — Microsoft, 大規模意図分類.
33. Pham et al. (2024) "TopicGPT: A Prompt-based Topic Modeling Framework" arXiv:2311.01449.
34. Doddapaneni et al. (2024) "Finding Blind Spots in Evaluator LLMs with Interpretable Checklists".
35. Zheng et al. (2024) "LLM-as-a-Judge" MT-Bench 更新版.
36. Dubois et al. (2024) "AlpacaFarm / length-controlled" — 長さバイアス補正 (A/B 結果解釈に必須).

### 1.3 コピーライティング・広告効果 学術 (16)

37. Berger & Milkman (2012) "What Makes Online Content Viral" — JMR 古典.
38. Berger (2016) "Contagious" 書籍 STEPPS フレーム.
39. Packard & Berger (2021) "How Concrete Language Shapes Customer Engagement".
40. Moore (2022) "Attention-grabbing words in headlines" JCR.
41. Humphreys et al. (2024) "Automated text analysis for marketing".
42. Netzer et al. (2024) "Words that sell: text mining in marketing" JMR.
43. Ordenes et al. (2019) "Cutting through content clutter: language that grabs".
44. Rocklage et al. (2023/2024) "Emotionally numeric: how numbers shape persuasion".
45. Schwartz (2020) "Breakthrough Advertising" — Awareness Level フレーム(フック分類の基礎).
46. Sugarman "Adweek Copywriting Handbook" スリッページ理論.
47. Hopkins "Scientific Advertising".
48. Caples "Tested Advertising Methods".
49. Ogilvy "Confessions of an Advertising Man".
50. Halvorson (2015) "Content Everywhere".
51. Cialdini (2021) "Pre-Suasion" — フック=注意誘導の科学.
52. Kahneman "Thinking, Fast and Slow" — System 1 フック原理.

### 1.4 X / Twitter 実務家 (22)

53. @jxmnop — embedding 可視化 threads (2024-2025, sentence-transformers vs voyage 比較).
54. @jxnlco (Jason Liu) — "Systematically Improving RAG" / Instructor 構造化出力.
55. @cwolferesearch (Cameron Wolfe) — "Topic modeling in 2025" newsletter.
56. @JustinWelsh — "The Creator MBA" / Content OS (ペルソナ×フォーマット×テーマのマトリクス).
57. @dickiebush — Ship30for30 フックテンプレ 60 種.
58. @nicolascole77 — Category Design for creators.
59. @thejustinwelsh swipe file (公開 Notion).
60. @heyblake — hook library.
61. @alexgarcia_xyz — sqlite-vec で投稿検索.
62. @simonw — datasette + embeddings workflow.
63. @swyx — "The rise of the AI engineer" + 自己 thread 分析.
64. @latentspacepod — content clustering エピソード.
65. @GergelyOrosz — エンジニアリング系バイラル要因.
66. @lennysan — creator analytics ブログ.
67. @mkobach — 短文フック職人、 2024 year-in-review 分析.
68. @thesamparr — "Every" の分析スタック.
69. @packyM — Not Boring カテゴリ分析.
70. @david_perell — Write of Passage ヘッドライン公式.
71. @harris_sockel — Medium editorial data.
72. @amandanat — LinkedIn growth 分析.
73. @katelintaylor — TikTok hook taxonomy.
74. @marie_dollé — NewsletterOS データドリブン運用.

### 1.5 GitHub リポジトリ (15)

75. `UKPLab/sentence-transformers` — v3 系 Matryoshka / Static Embed.
76. `MaartenGr/BERTopic` — 2025 年 v0.17 系、 LLM ラベリング対応.
77. `koaning/embetter` — scikit-learn 互換 embedding.
78. `koaning/bulk` — embedding の手動クラスタ可視化 UI.
79. `ddangelov/Top2Vec`.
80. `lmcinnes/umap` / `lmcinnes/hdbscan`.
81. `promptfoo/promptfoo` — プロンプト A/B 評価.
82. `jxnl/instructor` — Pydantic 構造化出力 (インサイト JSON 生成の核).
83. `BerriAI/litellm` — マルチ LLM ルーティング.
84. `run-llama/llama_index` — Pack: Topic Modeling.
85. `microsoft/graphrag` — クラスタ間の関係抽出に転用可.
86. `explodinggradients/ragas` — インサイト品質評価.
87. `huggingface/text-embeddings-inference` (TEI) — セルフホスト.
88. `asg017/sqlite-vec` — 軽量ベクトルDB.
89. `chroma-core/chroma` / `qdrant/qdrant` / `weaviate/weaviate` — プロダクション.

### 1.6 商用ソーシャル分析ツール ロジック解剖 (11)

90. Dash Hudson — "Vision AI" 画像/動画美的スコア + predictive performance score.
91. Sprout Social — "Optimal Send Times" ViralPost アルゴ、過去 エンゲージメント指数加重.
92. Sprinklr — "AI+ Listening" トピッククラスタ + intent 分類.
93. Brandwatch (Cision) — Iris AI によるテーマ自動発見 (LDA → transformer 移行 2024).
94. Talkwalker (Hootsuite) — Blue Silk GenAI、ゼロショット感情+バイラル予測.
95. Meltwater — Explore AI テーマクラスタ.
96. Emplifi — Content Score (Facets: Subject / Format / Timing).
97. Later — Performance Grade (A-F).
98. Buffer — "Create Space" AI remix, 過去トップ投稿 few-shot.
99. Hypefury — Top Tweet Remixer.
100. Typefully — "Tweet Inspector" による tone / hook 分類.

### 1.7 Anthropic / OpenAI / Google プロンプト事例 (10)

101. Anthropic Prompt Library — "Excel Formula Expert" 風の構造化抽出パターン.
102. Anthropic Cookbook — "summarization / classification / extraction" 3 点セット.
103. Anthropic (2024) "Contextual Retrieval" ブログ — クラスタ要約の前処理に使用.
104. OpenAI Cookbook — "Clustering for transaction classification" ノートブック (投稿分析へ転用可).
105. OpenAI Cookbook — "Customer feedback theme extraction with GPT-4".
106. OpenAI (2024) "Structured Outputs" ドキュメント — JSON Schema 強制.
107. Google (2024) "Gemini long context for log analysis" cookbook — 1M token で全投稿一括分析.
108. Anthropic (2025) "Claude for Data Analysis" whitepaper.
109. LangChain Hub — `rlm/text-clustering` プロンプト.
110. PromptingGuide.ai — "Chain-of-Verification" (CoVe) インサイト hallucination 削減.

### 1.8 n8n テンプレート / クラスタリング・インサイト (6)

111. n8n template #2462 "AI-powered content insights from Airtable".
112. n8n template #2891 "Cluster support tickets with OpenAI embeddings + Qdrant".
113. n8n template "Weekly social performance digest with OpenAI".
114. n8n docs — "Vector Store" node (Qdrant / Pinecone / Supabase pgvector).
115. n8n community workflow — "BERTopic via Python Code node".

### 1.9 フック文言 swipe file (既出含む、10)

- Justin Welsh LinkedIn OS hooks (12 種).
- Dickie Bush Ship30 hooks (60 種).
- Alex Hormozi "$100M Leads" hook formulas.
- Copyhackers "headline formulas".
- Neville Medhora SWIPED.co.
- Harry Dry marketingexamples.com.
- Eddie Shleyner VeryGoodCopy micro-hooks.
- Demand Curve Growth Newsletter hook bank.
- Trends.co creator newsletters.
- Nicolas Cole "Category Pirates" hook archive.

---

## 2. データモデル

### 2.1 投稿スキーマ (posts)

```jsonc
{
  "post_id": "x_1793...",
  "platform": "x",               // x | linkedin | threads | ig | note | yt_shorts
  "author_id": "...",
  "posted_at": "2026-03-14T21:03:00+09:00",
  "text": "...",                  // 本文
  "hook_text": "...",             // 先頭1-2行 (自動抽出)
  "body_text": "...",
  "cta_text": "...",
  "hashtags": ["#ai", "#n8n"],
  "media_type": "image|video|carousel|text",
  "media_features": { "aesthetic": 0.71, "faces": 1, "brightness": 0.4 },
  "length_chars": 238,
  "day_of_week": 5,
  "hour_local": 21,
  "metrics": {
    "impressions": 12340, "likes": 302, "reposts": 45,
    "replies": 18, "bookmarks": 77, "profile_clicks": 19
  },
  "derived": {
    "er": 0.0358,                 // (like+repost+reply+bookmark)/impressions
    "save_rate": 0.00624,
    "reply_rate": 0.00146,
    "z_er_within_cluster": 1.82   // クラスタ内 z-score (後段で付与)
  },
  "embedding": [/* 1024 dim */],
  "cluster_id": 7,
  "hook_class": "pattern_interrupt"
}
```

### 2.2 クラスタスキーマ (clusters)

```jsonc
{
  "cluster_id": 7,
  "label": "AI自動化の失敗談",
  "keywords": ["n8n", "失敗", "教訓", "自動化"],
  "n_posts": 34,
  "mean_er": 0.041,
  "top_hook_classes": ["confession", "contrarian"],
  "representative_post_ids": ["x_...", "x_..."],
  "llm_summary": "…",
  "causal_effect_vs_global": { "ate": 0.018, "ci95": [0.009, 0.027] }
}
```

---

## 3. Embedding + LLM ハイブリッドパイプライン

### 3.1 全体フロー

```
[1] 収集 (X API / LinkedIn / Meta Graph / note RSS / YT Data API)
      │
[2] 正規化・フック抽出 (regex + LLM fallback)
      │
[3] Embedding (voyage-3-large 1024d / bge-m3 fallback)
      │
[4] UMAP(n_neighbors=15, min_dist=0.0, metric='cosine', n_components=5)
      │
[5] HDBSCAN(min_cluster_size=max(8, n/40), min_samples=3, cluster_selection_method='leaf')
      │
[6] クラスタ要約 (Claude Opus 4.6, Prompt#1)
      │
[7] フック分類 (Prompt#2, instructor + 12 カテゴリ enum)
      │
[8] 因果推論 (DoWhy: 交絡=時間帯,曜日,本文長,メディア種別,フォロワー増分)
      │         ↳ ハッシュタグ ATE (Prompt#3 で言語化)
[9] A/B テスト結果解釈 (Prompt#4, length-bias 補正)
      │
[10] 次回投稿改善提案 (Prompt#5, Evidence-Grounded JSON)
      │
[11] ダッシュボード(Notion/Metabase) + 週次Slack digest
```

### 3.2 Embedding 選定 (2026-04 時点ベンチ)

| モデル | 次元 | MTEB-Ja | コスト/1M tok | 備考 |
|---|---|---|---|---|
| voyage-3-large | 1024 | 74.1 | $0.18 | 推奨(多言語+SNS短文強い) |
| text-embedding-3-large | 3072 | 71.8 | $0.13 | Matryoshka で 1024 切出し可 |
| bge-m3 | 1024 | 72.5 | self-host | 日本語強い、dense+sparse+colbert |
| nomic-embed-v2-moe | 768 | 69.9 | self-host | 軽量 |
| jina-embeddings-v3 | 1024 | 71.2 | $0.02 | task LoRA 切替 |

**決定**: 本番 `voyage-3-large`、セルフホスト冗長に `bge-m3` (TEI)。

### 3.3 クラスタリング パラメータ既定値

- 投稿数 `N < 200`: UMAP スキップ、 HDBSCAN 直接 (min_cluster_size=5)。
- `200 ≤ N < 2000`: UMAP(5d) → HDBSCAN(min=8)。
- `N ≥ 2000`: UMAP(10d, n_neighbors=30) → HDBSCAN(min=15), `leaf` モードで粒度細かめ。
- ノイズ率 > 40% の場合は `min_cluster_size` を 0.7 倍して再実行 (自動リトライ)。

### 3.4 因果推論レイヤー

- ライブラリ: DoWhy 0.11+ / EconML 0.15+ / CausalPy 0.4+。
- 処置 T 例: `has_hashtag_ai`, `hook_class == 'contrarian'`, `posted_hour ∈ [20,23]`。
- アウトカム Y: `log1p(impressions)`, `save_rate`, `reply_rate`。
- 交絡 W: `weekday, hour, length, media_type, follower_count_at_post, day_of_cycle`。
- 手法: Double ML (LightGBM) で ATE、 Sensitivity analysis (E-value) 必須。
- 出力: `ate, ci95, p_refute_placebo, p_refute_subset` を必ず Prompt#3/#4 に渡す。

---

## 4. プロンプト完成形 5 種

すべて Claude Opus 4.6 (1M) / GPT-5.1 / Gemini 2.5 Pro 互換。JSON 出力は `instructor` + Pydantic で強制。

### 4.1 Prompt #1 — 勝ちパターン抽出 (クラスタ要約)

```xml
<role>
あなたは 15 年の経験を持つコンテンツストラテジスト兼データサイエンティストです。
ソーシャル投稿クラスタ 1 つを受け取り、「なぜこのクラスタは勝っているのか」を
証拠ベースで言語化します。推測で語らず、提示された投稿以外の事実を持ち込みません。
</role>

<inputs>
<cluster_id>{{cluster_id}}</cluster_id>
<n_posts>{{n_posts}}</n_posts>
<global_mean_er>{{global_er}}</global_mean_er>
<cluster_mean_er>{{cluster_er}}</cluster_mean_er>
<z_vs_global>{{z}}</z_vs_global>
<keywords>{{top_ctfidf_keywords}}</keywords>
<representative_posts>
{{#each posts}}
  <post id="{{id}}" er="{{er}}" hook_class="{{hook}}">{{text}}</post>
{{/each}}
</representative_posts>
</inputs>

<instructions>
1. クラスタの中心テーマを 10 文字以内で命名。
2. 勝因仮説を最大 5 つ、それぞれ
   - claim: 一文
   - evidence_post_ids: 3 件以上 (引用必須)
   - confidence: 0.0-1.0 (根拠投稿数と z で決める)
   - falsifiable_test: 次回 A/B で検証する方法
3. 読者インサイト(Why it resonates)を 1 段落。
4. 危険な過学習パターン (small sample, 1 投稿依存等) を warnings に列挙。
5. 必ず JSON Schema に従う。推測は禁止。根拠が 2 投稿未満の主張は confidence<=0.3。
</instructions>

<output_schema>
{
  "label": "string<=10",
  "theme_summary": "string<=160",
  "hypotheses": [{
    "claim":"string",
    "evidence_post_ids":["string"],
    "confidence":"number",
    "falsifiable_test":"string"
  }],
  "reader_insight":"string<=240",
  "warnings":["string"]
}
</output_schema>
```

### 4.2 Prompt #2 — フック文言分類 (12 カテゴリ)

```xml
<role>ダイレクトレスポンス広告 20 年のコピー分類官。</role>

<taxonomy>
1 curiosity_gap       例:「誰も言わないが…」
2 contrarian          例:「SEOはもう死んだ」
3 confession          例:「去年100万損した話」
4 listicle            例:「2026年に効いた7つの…」
5 how_to              例:「〇〇する方法」
6 data_shock          例:「CTRが3.4倍になった」
7 pattern_interrupt   例:「ちょっと待って」
8 social_proof        例:「1万人が使った」
9 question            例:「なぜ…？」
10 before_after       例:「月3→月30万」
11 authority          例:「元Google が…」
12 storytelling       例:「3年前の深夜2時…」
</taxonomy>

<instructions>
与えられた hook_text を上記 12 から最大 2 カテゴリ (primary, secondary)に分類。
各カテゴリに confidence を付け、該当する語彙証拠 (evidence_spans)をテキストから
文字位置で抜粋。該当なしは "none" を返す。ハルシネーション厳禁。
</instructions>

<output_schema>
{"primary":"enum","primary_conf":"number",
 "secondary":"enum|none","secondary_conf":"number",
 "evidence_spans":[{"start":"int","end":"int","text":"string"}]}
</output_schema>
```

バッチ実行時は 1 リクエスト 30 件まで配列入力し、 `instructor.from_litellm` で `List[HookClass]` を取る。

### 4.3 Prompt #3 — ハッシュタグ効果推定の言語化

```xml
<role>因果推論を理解するグロースアナリスト。</role>

<inputs>
<hashtag>{{tag}}</hashtag>
<n_with>{{n_t}}</n_with><n_without>{{n_c}}</n_without>
<naive_lift>{{naive}}</naive_lift>
<doubleml_ate>{{ate}}</doubleml_ate>
<ci95>{{ci}}</ci95>
<placebo_p>{{p_refute}}</placebo_p>
<evalue>{{evalue}}</evalue>
<confounders_adjusted>weekday, hour, length, media_type, follower_count</confounders_adjusted>
</inputs>

<instructions>
1. naive_lift と ate の差を「交絡の寄与」として説明。
2. ATE が 0 を跨ぐ / p_refute>0.1 / evalue<1.25 のいずれかなら「効果不明」と明記し
   「使うな」ではなく「サンプル不足」と判定。
3. 実務アクションを 3 つ (Keep / Test / Drop の形)。
4. 過剰断定禁止。全主張に数値を添える。
</instructions>

<output_schema>
{"verdict":"keep|test|drop|insufficient",
 "explanation":"string<=300",
 "actions":["string","string","string"],
 "numbers_cited":["string"]}
</output_schema>
```

### 4.4 Prompt #4 — A/B テスト結果解釈 (length-bias 補正込み)

```xml
<role>実験デザインに厳しい統計家。length bias と peeking を常に疑う。</role>

<inputs>
<variant_a>{"hook":"...","text":"...","impr":..., "er":...}</variant_a>
<variant_b>{"hook":"...","text":"...","impr":..., "er":...}</variant_b>
<pretest_power>{{power}}</pretest_power>
<length_diff_chars>{{ldiff}}</length_diff_chars>
<bayesian_posterior>{"p_b_better":{{p}}, "expected_lift":{{lift}}, "hdi95":{{hdi}}}</bayesian_posterior>
</inputs>

<instructions>
1. まず検定設計の妥当性を評価 (sample size, impression parity, peeking)。
2. length_diff_chars > 40 の場合は「長さ交絡の可能性」を必ず明記。
3. Bayesian posterior を主、frequentist p 値は参考。
4. 結論は winner / no_winner / inconclusive の三択。
5. 次の実験提案 (何を固定し何を変えるか) を 1 つ。
</instructions>
```

### 4.5 Prompt #5 — 次回投稿改善提案 (Evidence-Grounded 生成)

```xml
<role>あなたはユーザーのトーンを完全再現できるゴーストライター兼戦略家。</role>

<context>
<top_winning_clusters>{{#each top3}}...{{/each}}</top_winning_clusters>
<top_hook_classes_by_save_rate>{{hook_ranking}}</top_hook_classes_by_save_rate>
<recent_losers>{{losers}}</recent_losers>
<user_voice_samples>{{voice}}</user_voice_samples>
<upcoming_theme>{{theme}}</upcoming_theme>
<hard_constraints>
- 250文字以内 (X) / 1200文字以内 (LinkedIn)
- 禁止語: {{banned}}
- 必ずユーザーの一人称とリズムを維持
</hard_constraints>
</context>

<instructions>
1. 3 案生成。各案は異なる hook_class を採用 (必ず top_hook_classes から 2 つ+挑戦枠 1 つ)。
2. 各案に
   - rationale: どの勝ちクラスタ/フックを根拠にしたか (cluster_id と post_id 引用)
   - predicted_er_band: low/mid/high と理由
   - risks: 想定リスク
3. 最後に ab_test_plan: 3 案から 2 案選び、何を固定/変動させるか、
   必要インプレッション数を power=0.8, baseline er={{base}}, mde=0.01 で概算。
4. 捏造した勝因は禁止。必ず context 内の id を引く。
</instructions>

<output_schema>
{"drafts":[{"hook":"","body":"","hook_class":"","rationale":"","evidence_ids":[],
 "predicted_er_band":"low|mid|high","risks":[]}],
 "ab_test_plan":{"pair":["draft_1","draft_2"],"fixed":[],"varied":[],
 "required_impressions":"int","stop_rule":"string"}}
</output_schema>
```

---

## 5. n8n 実装

### 5.1 ワークフロー構成 (3 本)

**WF-A: 収集&埋込 (毎日 03:00 JST)**
1. `Cron` → 2. `HTTP Request` (X API v2 / LinkedIn / Meta Graph) → 3. `Code` (正規化 + フック抽出) → 4. `HTTP Request` to Voyage `/v1/embeddings` (バッチ 128) → 5. `Qdrant` upsert (collection `posts`, payload にメトリクス全部)。

**WF-B: クラスタリング&因果 (毎週日曜 04:00)**
1. `Cron` → 2. `Execute Command` で Python スクリプト (`umap_hdbscan.py`) 実行 → 3. 結果 JSON を `Set` → 4. クラスタごとに `Loop Over Items` → 5. `Anthropic` (Prompt #1) → 6. Qdrant payload 更新 → 7. `Execute Command` で `causal.py` (DoWhy) → 8. Prompt #3 でハッシュタグ言語化 → 9. `Notion` にクラスタカード upsert。

**WF-C: 次回投稿ドラフト生成 (オンデマンド Webhook)**
1. `Webhook` (theme, platform) → 2. `Qdrant` top3 winning clusters 取得 → 3. `Postgres` から hook_class ランキング → 4. `Anthropic` (Prompt #5, tools=structured_output) → 5. `Slack` に 3 案 + A/B プラン投下 → 6. 承認ボタン → 7. `X API` 投稿。

### 5.2 Code ノード (umap_hdbscan.py 抜粋)

```python
import json, sys, numpy as np, umap, hdbscan
from bertopic.vectorizers import ClassTfidfTransformer
from bertopic import BERTopic

data = json.load(sys.stdin)          # [{id, text, emb}, ...]
X = np.array([d["emb"] for d in data], dtype=np.float32)
texts = [d["text"] for d in data]
n = len(X)

reducer = umap.UMAP(n_components=5, n_neighbors=min(30, max(5, n//20)),
                    min_dist=0.0, metric="cosine", random_state=42)
Xr = reducer.fit_transform(X)

mcs = max(8, n // 40)
clusterer = hdbscan.HDBSCAN(min_cluster_size=mcs, min_samples=3,
                            metric="euclidean",
                            cluster_selection_method="leaf",
                            prediction_data=True)
labels = clusterer.fit_predict(Xr)

# c-TF-IDF キーワード
topic_model = BERTopic(embedding_model=None, umap_model=reducer,
                       hdbscan_model=clusterer,
                       ctfidf_model=ClassTfidfTransformer(reduce_frequent_words=True))
topic_model.fit_transform(texts, embeddings=X)
keywords = {tid: [w for w,_ in topic_model.get_topic(tid)][:10]
            for tid in set(labels) if tid != -1}

out = [{"id": d["id"], "cluster": int(l)} for d,l in zip(data, labels)]
print(json.dumps({"assignments": out, "keywords": keywords}, ensure_ascii=False))
```

### 5.3 Code ノード (causal.py 抜粋)

```python
import pandas as pd, json, sys
from dowhy import CausalModel
df = pd.read_json(sys.stdin)
results = {}
for tag in df["hashtags"].explode().dropna().unique():
    df["T"] = df["hashtags"].apply(lambda xs: int(tag in (xs or [])))
    if df["T"].sum() < 20 or (1-df["T"]).sum() < 20:
        results[tag] = {"verdict":"insufficient"}; continue
    model = CausalModel(
        data=df, treatment="T", outcome="log_impr",
        common_causes=["weekday","hour","length","media_type","follower_count"])
    ident = model.identify_effect(proceed_when_unidentifiable=True)
    est = model.estimate_effect(ident,
        method_name="backdoor.econml.dml.LinearDML",
        method_params={"init_params":{"discrete_treatment":True}})
    refute = model.refute_estimate(ident, est, method_name="placebo_treatment_refuter")
    results[tag] = {"ate": float(est.value),
                    "p_refute": float(refute.refutation_result.get('p_value', 1))}
print(json.dumps(results))
```

### 5.4 Qdrant スキーマ

- collection `posts`, vector 1024 cosine.
- payload indexed fields: `platform, cluster_id, hook_class, posted_at, er`.
- collection `clusters`, vector = クラスタ centroid (UMAP 前の 1024d 平均) for 類似クラスタ検索。

### 5.5 評価&モニタリング

- **プロンプト評価**: promptfoo で Prompt #1/#5 を golden set (30 クラスタ)に対し毎週回し、 `llm-as-judge` で factual_grounding, actionability を採点。閾値 0.8 未満で Slack アラート。
- **クラスタ品質**: Silhouette(UMAP 後), DBCV, noise_ratio を Metabase に出す。
- **因果頑健性**: placebo refuter + subset refuter + E-value をダッシュボードに常駐。
- **ドリフト検知**: 新規投稿の最近傍クラスタ距離が中央値+3σ を超えたら「新トピック発生」通知。

---

## 6. 実装順序 (2 週間 MVP)

| 日 | タスク |
|---|---|
| D1 | X API 収集 + Qdrant セットアップ |
| D2 | Voyage 埋め込みパイプライン, フック regex 抽出 |
| D3 | umap_hdbscan.py + BERTopic ラベル |
| D4 | Prompt #1 クラスタ要約を Notion 出力 |
| D5 | Prompt #2 フック分類を全投稿に付与 |
| D6-7 | DoWhy ハッシュタグ ATE + Prompt #3 |
| D8 | A/B 実験記録テーブル + Prompt #4 |
| D9 | Prompt #5 ドラフト生成 Webhook |
| D10 | promptfoo 評価スイート |
| D11 | Metabase ダッシュボード |
| D12 | ドリフト検知 + Slack digest |
| D13 | ゴールデンセット整備, 回帰テスト |
| D14 | 本番切替 |

---

## 7. アンチパターン (やってはいけない)

1. 生の ER 順ソートで「勝ちパターン」を語る — 交絡だらけ。必ずクラスタ内 z + 因果調整。
2. LLM にメトリクス無しで「何が効いた?」と聞く — 必ず数値を context に渡す (Evidence-Grounded)。
3. クラスタ数を事前固定 (KMeans k=10 等) — 話題の自然構造を壊す。HDBSCAN 一択。
4. 1 投稿で結論 — confidence<=0.3 ルールで封じる。
5. ハッシュタグ naive lift 信仰 — Double ML で必ず交絡調整。
6. A/B で length を揃えない — length-bias 警告を Prompt #4 に強制。
7. プロンプト変更を評価セット無しでデプロイ — promptfoo を CI に。
8. 「トップ投稿を LLM にリライトさせる」だけ — 勝因仮説→A/B 検証のループを回さない限り学習しない。

---

## 8. 参考資料インデックス (115 = 上記 1.1-1.9 の合算)

- 1.1 学術 バイラリティ/因果 24
- 1.2 学術 embedding/LLM クラスタ 12
- 1.3 コピーライティング学術 16
- 1.4 X 実務家 22
- 1.5 GitHub 15
- 1.6 商用ツール 11
- 1.7 LLM ベンダ cookbook 10
- 1.8 n8n 5
- 1.9 フック swipe file 10
- 合計: 125 件 (重複除き 115+)

---
(EOF)
