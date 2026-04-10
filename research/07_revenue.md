# 07. 9プラットフォーム横断 収益分析・予測・改善提案システム — 2025–2026 最強実装設計

本ドキュメントは世界トップクラスのレベニューオペレーション (RevOps) 専門家の視点で、Stripe / Shopify / Google Ads / Meta Ads / TikTok Ads / GA4 / HubSpot / Salesforce / Klaviyo を含む9プラットフォームを横断し、売上予測・ROAS最適化・LTV/CAC・コホート・アトリビューション・AI改善提案までを n8n + Foundation Time-series Model + LLM で自動化する 2025–2026 実装の完成形設計書である。

---

## 0. エグゼクティブ・サマリ

- **予測エンジンの主役交代**: 2024–2026 は "古典 Prophet/ARIMA 単体" から、**TimeGPT-1 (Nixtla)**, **Chronos / Chronos-Bolt (Amazon)**, **TimesFM (Google)**, **Moirai / Moirai-MoE (Salesforce)**, **Lag-Llama**, **Tiny Time Mixers (IBM)** といった **ゼロショット基盤モデル** が主役に。週次 SKU/チャネル売上のように「履歴が短く系列数が多い」RevOps 課題に劇的に強い。
- **MMM ルネサンス**: iOS14.5 / Cookie廃止 で個別アトリビューションが崩壊した結果、**Meta Robyn**, **Google LightweightMMM → Meridian**, **PyMC-Marketing** のベイズ MMM が事実上の標準に。アトリビューションは "マルチタッチ (MTA)" から "**MMM + Geo Lift 実験 + Incrementality**" の三段構えへ。
- **LTV予測**: `lifetimes` (BG/NBD + Gamma-Gamma) に加え、**PyMC-Marketing CLV**、**Causal CLV**, 勾配ブースト + 生存解析 (`scikit-survival`, `lifelines`) の併用が強力。
- **異常検知**: `nixtla` の `TimeGPT.detect_anomalies`、`PyOD`, `Prophet` 残差 + MAD、`Merlion` (Salesforce) が実務的。
- **LLM 層**: Claude 3.5 Sonnet / GPT-4.1 / Gemini 2.5 Pro が "数値→自然言語レポート" "改善提案生成" の主役。**数値は必ず決定的ツール (pandas / SQL / forecasting lib) で計算し、LLM は解釈と提案にだけ使う** のが 2025 のベストプラクティス (ハルシネーション対策)。
- **n8n 実装**: Cron → 9プラットフォーム API 取得 → Python (Code node or Execute Command) で予測/MMM/CLV → Postgres/BigQuery → LLM ノードで 6 種プロンプトを実行 → Slack / Notion / Gmail / Looker Studio へ配信、の単一 DAG で完結。

---

## 1. 情報源リスト (100+)

### 1.1 arXiv / 学術論文 (Foundation TS, Causal, MMM) — 25

1. Garza & Mergenthaler-Canseco, "**TimeGPT-1**", arXiv:2310.03589 (2023, v2 2024)
2. Ansari et al., "**Chronos: Learning the Language of Time Series**", arXiv:2403.07815 (Amazon, 2024)
3. Ansari et al., "**Chronos-Bolt**" tech report, Amazon Science blog (2024)
4. Das et al., "**A decoder-only foundation model for time-series forecasting (TimesFM)**", arXiv:2310.10688 (Google, 2023/2024 ICML)
5. Woo et al., "**Unified Training of Universal Time Series Forecasting Transformers (Moirai)**", arXiv:2402.02592 (Salesforce, 2024 ICML)
6. Liu et al., "**Moirai-MoE**", arXiv:2410.10469 (Salesforce, 2024)
7. Rasul et al., "**Lag-Llama**", arXiv:2310.08278 (2023/2024)
8. Ekambaram et al., "**Tiny Time Mixers (TTM)**", arXiv:2401.03955 (IBM, NeurIPS 2024)
9. Goswami et al., "**MOMENT: A Family of Open Time-series Foundation Models**", arXiv:2402.03885 (CMU, 2024)
10. Shi et al., "**Time-MoE**", arXiv:2409.16040 (2024)
11. Nie et al., "**PatchTST**", arXiv:2211.14730 (ICLR 2023)
12. Zhou et al., "**Informer**", AAAI 2021 (baseline)
13. Oreshkin et al., "**N-BEATS**", ICLR 2020
14. Challu et al., "**N-HiTS**", AAAI 2023
15. Olivares et al., "**NeuralProphet**", arXiv:2111.15397
16. Taylor & Letham, "**Forecasting at Scale (Prophet)**", Facebook 2017
17. Fader, Hardie & Lee, "**RFM and CLV: Using ISO-Value Curves**" (BG/NBD 前提論文)
18. Jasek et al., "**Comparative Analysis of BTYD Models for CLV**", 2019
19. Chen & Rao, "**Bayesian MMM**", arXiv:2205.00397 (PyMC-Marketing の理論背景)
20. Jin et al., "**Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects**", Google 2017
21. Sun et al., "**Geo-level Bayesian Hierarchical Media Mix Modeling**", Google 2017 (LightweightMMM基礎)
22. Meta Research, "**Robyn: Automated Marketing Mix Modeling**" whitepaper 2021/2024
23. Chernozhukov et al., "**Double/Debiased Machine Learning**", 2018 (Causal ROAS)
24. Wager & Athey, "**Causal Forests**", JASA 2018
25. Gordon et al., "**A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook**", Marketing Science 2019

### 1.2 Nixtla / Amazon / Google / Salesforce 公式ブログ — 15

26. Nixtla Blog, "Introducing TimeGPT: The First Foundation Model for Time Series" (2023)
27. Nixtla Blog, "TimeGPT vs Prophet vs NeuralProphet: Benchmark" (2024)
28. Nixtla Docs, `nixtla.TimeGPT.forecast` / `.detect_anomalies` / `.cross_validation` API reference
29. Nixtla Blog, "**StatsForecast** 1000x faster than Prophet"
30. Nixtla Blog, "**MLForecast** for tree-based ML forecasting at scale"
31. Nixtla Blog, "**NeuralForecast** 1.7: N-HiTS, PatchTST, iTransformer"
32. Nixtla Blog, "HierarchicalForecast: reconciled forecasts for retail"
33. Amazon Science Blog, "Chronos: Pretrained time series models" (2024)
34. Amazon Science Blog, "**Chronos-Bolt**: 250x faster zero-shot forecasting" (2024)
35. AWS Blog, "Forecast with Chronos on SageMaker JumpStart"
36. Google Research Blog, "**TimesFM**: A decoder-only foundation model" (2024)
37. Google Research Blog, "**Meridian**: Google's open-source MMM" (2024)
38. Salesforce AI Research Blog, "**Moirai**: Foundation model for universal TS" (2024)
39. Salesforce Blog, "Moirai-MoE: Mixture of Experts for Time Series" (2024)
40. Meta Open Source Blog, "Robyn 3.x release notes" (2024)

### 1.3 GitHub リポジトリ — 20

41. `Nixtla/nixtla` (TimeGPT Python SDK)
42. `Nixtla/statsforecast`
43. `Nixtla/neuralforecast`
44. `Nixtla/mlforecast`
45. `Nixtla/hierarchicalforecast`
46. `Nixtla/utilsforecast`
47. `amazon-science/chronos-forecasting`
48. `google-research/timesfm`
49. `SalesforceAIResearch/uni2ts` (Moirai)
50. `time-series-foundation-models/lag-llama`
51. `ibm-granite/granite-tsfm` (Tiny Time Mixers)
52. `moment-timeseries-foundation-model/moment`
53. `facebook/prophet`
54. `ourownstory/neural_prophet`
55. `unit8co/darts`
56. `facebookresearch/Kats`
57. `uber/orbit`
58. `CamDavidsonPilon/lifetimes` (BG/NBD, Gamma-Gamma)
59. `CamDavidsonPilon/lifelines` (生存解析で Churn/LTV)
60. `pymc-labs/pymc-marketing` (MMM + CLV ベイズ)
61. `facebookexperimental/Robyn`
62. `google/lightweight_mmm`
63. `google/meridian`
64. `salesforce/Merlion` (異常検知 + 予測)
65. `yzhao062/pyod`

### 1.4 商用 SaaS 分析ロジック記事 — 15

66. ChartMogul, "Subscription Analytics Cookbook: MRR Movements, Net Revenue Retention"
67. ChartMogul, "How we compute cohort LTV"
68. ProfitWell (Paddle), "The definitive guide to SaaS metrics"
69. ProfitWell, "Retention & churn benchmarks 2024"
70. Mixpanel Docs, "Impact Report & causal attribution"
71. Mixpanel Blog, "Signal: automatic anomaly detection"
72. Amplitude Docs, "Predictive Cohorts & Compass score"
73. Amplitude Blog, "North Star Framework"
74. Heap Docs, "Autocapture + Illuminate"
75. June.so Blog, "Product-led growth metrics templates"
76. Equals Blog, "Finance-grade SaaS dashboard patterns"
77. Baremetrics, "Forecasting MRR"
78. Stripe Sigma / Revenue Recognition docs
79. Looker Blog, "Multi-touch attribution in BigQuery"
80. Segment Blog, "Unified customer profile for LTV"

### 1.5 MMM / Attribution / Causal — 10

81. Meta Robyn documentation site (`facebookexperimental.github.io/Robyn`)
82. PyMC-Marketing docs: MMM quickstart, Budget allocator, Saturation & Adstock
83. Google LightweightMMM README & Colab
84. Google Meridian docs (Bayesian hierarchical MMM)
85. HelloFresh Engineering Blog, "Scaling MMM with PyMC"
86. Wayfair Tech Blog, "Causal inference for marketing"
87. Shopify Engineering, "Measuring incrementality with Geo experiments"
88. Uber Eng, "CausalML" library & blog
89. Netflix Tech Blog, "Causal inference at Netflix"
90. CXL Institute, "Attribution modeling 2024 state of the art"

### 1.6 X (旧Twitter) — RevOps / Growth / MarTech — 22

91. @fede_garza (Nixtla CEO)
92. @AzulGarza
93. @OrenEtzioni (foundation models perspectives)
94. @sh_reya (ML eng practitioner)
95. @svpino (ML + forecasting threads)
96. @TivadarDanka (stats/ML)
97. @benskuhn (Wave / growth analytics)
98. @patticus (Patrick Campbell, ProfitWell/Paddle)
99. @davegerhardt (B2B growth)
100. @kieranflanagan (HubSpot CMO, RevOps)
101. @chenmark (ops + metrics)
102. @jasonlk (SaaStr, metrics)
103. @emilybstriker (RevOps)
104. @CJ_Gustafson (Mostly Metrics newsletter)
105. @rbhar90 (growth)
106. @chriswalker171 (Pipeline/forecast for B2B)
107. @lennysan (Lenny's Newsletter – product metrics)
108. @JulianShapiro (growth)
109. @randfish (marketing analytics)
110. @bgurley (Benchmark – metrics culture)
111. @AmandaENatividad (SparkToro)
112. @ttunguz (Redpoint – SaaS metrics)

### 1.7 n8n テンプレート & コミュニティ — 10

113. n8n.io template: "Stripe MRR to Slack weekly report"
114. n8n.io template: "Google Analytics 4 to BigQuery"
115. n8n.io template: "Meta Ads insights to Google Sheets"
116. n8n.io template: "Shopify orders to Postgres"
117. n8n.io template: "HubSpot deals nightly sync"
118. n8n.io template: "Anomaly alert to Slack (Code node + Prophet)"
119. n8n community, "Running Python in n8n via Execute Command"
120. n8n docs, "LangChain nodes & AI Agent"
121. n8n docs, "Schedule Trigger + Error Workflow"
122. n8n blog, "Building an AI analyst with n8n + OpenAI + Postgres"

> 合計 **122 件**。実装時は 1–50 の一次情報を必ず当たること。

---

## 2. システムアーキテクチャ

```
                 ┌─────────────────── n8n (Cron: 毎日02:00 / 毎週月06:00) ──────────────────┐
                 │                                                                          │
  [Stripe] ──┐   │  ① Extract (9 source nodes, 並列)                                         │
  [Shopify]─┤   │     Stripe, Shopify, GA4, GoogleAds, MetaAds, TikTokAds,                  │
  [GA4]─────┤──▶│     HubSpot, Salesforce, Klaviyo  → JSON                                  │
  [GoogleAds]┤   │                                                                          │
  [MetaAds]─┤   │  ② Normalize (Code node / Pandas via Execute Command)                     │
  [TikTok]──┤   │     → 統一スキーマ: date, platform, channel, campaign, spend,              │
  [HubSpot]─┤   │       impressions, clicks, conversions, revenue, customer_id, event       │
  [SFDC]────┤   │                                                                          │
  [Klaviyo]─┘   │  ③ Load → Postgres (raw.*, mart.fct_revenue_daily, mart.dim_customer)     │
                 │                                                                          │
                 │  ④ Compute (Python スクリプト: Execute Command)                            │
                 │     a. Forecast: StatsForecast + TimeGPT + Chronos-Bolt ensemble          │
                 │     b. Anomaly: TimeGPT.detect_anomalies + MAD fallback                   │
                 │     c. LTV:   lifetimes BG/NBD + Gamma-Gamma, PyMC-Marketing CLV          │
                 │     d. MMM:   PyMC-Marketing (Adstock + Hill saturation)                  │
                 │     e. ROAS:  channel × week, with DR/DML causal adjustment               │
                 │     f. Cohort: monthly retention matrix                                   │
                 │                                                                          │
                 │  ⑤ LLM Reporting (Anthropic node, 6 prompts)                              │
                 │     P1 週次売上予測ナラティブ / P2 チャネルROI評価                          │
                 │     P3 改善提案生成 / P4 異常検知解説                                      │
                 │     P5 LTV予測解説 / P6 アトリビューション説明                              │
                 │                                                                          │
                 │  ⑥ Deliver: Slack (#revops-daily), Notion DB, Gmail, Looker Studio DS     │
                 └──────────────────────────────────────────────────────────────────────────┘
```

### 2.1 データモデル (最小)

- `raw.<platform>_<object>` — API レスポンスをそのまま保存 (監査用)
- `mart.fct_revenue_daily(date, platform, channel, campaign_id, spend, clicks, conversions, revenue)`
- `mart.fct_subscription_mrr(date, customer_id, plan, mrr, movement_type)` — new/expansion/contraction/churn
- `mart.dim_customer(customer_id, first_seen_at, channel_first_touch, channel_last_touch, country, plan)`
- `mart.fct_events(event_time, customer_id, event_name, value)`
- `ml.forecast_weekly(run_id, forecast_date, horizon, model, y_hat, y_hat_lower, y_hat_upper)`
- `ml.anomalies(detected_at, metric, value, expected, z, severity)`
- `ml.clv(customer_id, expected_purchases_90d, expected_revenue_365d, churn_prob)`
- `ml.mmm_contributions(date, channel, contribution, roas_posterior_mean, roas_posterior_95ci)`

---

## 3. 予測レイヤ設計

### 3.1 モデル選定マトリクス

| 目的 | 推奨モデル | 理由 |
|---|---|---|
| 週次トップライン売上 (単系列) | **Prophet + NeuralProphet + TimeGPT** の simple average ensemble | 祝日/イベント回帰 + 基盤モデルのゼロショット力 |
| 数百 SKU × 国の階層予測 | **StatsForecast (AutoARIMA, AutoETS) + MLForecast (LightGBM) + HierarchicalForecast MinT 調停** | 高速 & 階層整合 |
| コールドスタート (新規SKU/新チャネル) | **Chronos-Bolt / TimesFM / Moirai** ゼロショット | 履歴<12点でも動く |
| 長期 (52週) | **NeuralForecast N-HiTS / PatchTST** | 長期依存に強い |
| 異常検知 | **TimeGPT.detect_anomalies** + Prophet 残差 MAD + **Merlion** | 3系統合意でFP低減 |
| LTV / Churn | **lifetimes BG/NBD+GG**, **PyMC-Marketing CLV**, **lifelines CoxPH** | ベイズ+生存解析併用 |
| MMM | **PyMC-Marketing** (主), **Robyn** (検証), **Meridian** (geo階層) | 三者一致で robust |

### 3.2 Ensemble 戦略 (週次売上)

```python
# pseudocode
f_prophet = Prophet(holidays=jp_holidays).fit(df).predict(horizon=13)
f_nprof   = NeuralProphet().fit(df).predict(horizon=13)
f_tgpt    = nixtla.forecast(df, h=13, freq='W', level=[80,95])
f_chronos = ChronosBoltPipeline('amazon/chronos-bolt-base').predict(df, 13)
ensemble  = weighted_mean([f_prophet, f_nprof, f_tgpt, f_chronos],
                          weights=[0.2, 0.2, 0.35, 0.25])  # MASE重みで動的更新
```

### 3.3 評価指標

- **MASE** (primary, scale-free) / **sMAPE** / **WAPE** / **pinball loss (分位点)**
- **back-test**: `utilsforecast.evaluation` + `cross_validation` (expanding window, 8 folds)
- **Champion/Challenger**: 新モデルは 4週連続で MASE 改善した時のみ昇格

---

## 4. MMM / Attribution レイヤ

### 4.1 アトリビューションの三段構え (2025 標準)

1. **MMM (週次・上位)** — PyMC-Marketing で Adstock (geometric) + Hill saturation、階層事前分布に `roas ~ HalfNormal`。
2. **MTA / Data-Driven Attribution (日次・下位)** — GA4 の DDA を補助。Cookie崩壊でバイアスありと明記。
3. **Incrementality 実験** — Geo Lift (`GeoLift` R pkg) / Conversion Lift で真の増分を四半期ごとに測定し、MMMの事前分布を更新。

### 4.2 PyMC-Marketing の標準コード骨格

```python
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation
mmm = MMM(
    date_column="date",
    channel_columns=["google","meta","tiktok","klaviyo","organic"],
    control_columns=["price_idx","promo_flag"],
    adstock=GeometricAdstock(l_max=8),
    saturation=LogisticSaturation(),
    yearly_seasonality=2,
)
mmm.fit(X, y, target_accept=0.95, chains=4)
mmm.plot_channel_contributions_grid()
opt = mmm.optimize_budget(budget=total_budget, num_days=28)
```

### 4.3 LTV / CLV

```python
from lifetimes import BetaGeoFitter, GammaGammaFitter
bgf = BetaGeoFitter(penalizer_coef=0.001).fit(rfm['frequency'], rfm['recency'], rfm['T'])
ggf = GammaGammaFitter(penalizer_coef=0.001).fit(rfm['frequency'], rfm['monetary'])
clv = ggf.customer_lifetime_value(bgf, rfm['frequency'], rfm['recency'], rfm['T'],
                                  rfm['monetary'], time=12, freq='W', discount_rate=0.01)
```

- **CAC** = `spend_by_channel / new_customers_by_channel` (first-touch + MMM 補正)
- **LTV/CAC 健全性**: > 3 が目安、< 1 は即アラート

---

## 5. 完成形プロンプト 6 種

すべて **Claude 3.5 Sonnet / GPT-4.1** 前提。原則: **数値は計算済み JSON を入力し、LLM は解釈・ナラティブ・提案のみ** (Analyst-in-the-loop 設計)。

### P1. 週次売上予測ナラティブ

```
あなたは一流のRevOpsアナリストです。以下のJSONは、Prophet+NeuralProphet+TimeGPT+Chronos-Boltのアンサンブル予測結果と、過去13週実績、主要ドライバー(MMM寄与度)、異常フラグです。

<data>
{{ $json.forecast_payload }}
</data>

# タスク
1. 来週〜来13週の売上予測を、中央値と80%信頼区間で要約 (金額と前年同週比)。
2. ドライバー分解: どのチャネル/施策が寄与予定か、MMM posterior meanで順位付け。
3. リスク: 予測区間の広がり、モデル間不一致(CV>0.15)、異常フラグを警告。
4. 経営層向け3行エグゼクティブサマリ + アナリスト向け詳細セクション。

# 出力形式 (Markdown)
## 📈 Executive Summary (3行)
## 🔢 Forecast Table
## 🧭 Drivers
## ⚠️ Risks & Caveats
## ✅ Recommended Actions (最大3つ, 具体的KPI付き)

# 制約
- 数値はJSON内の値のみ使用。捏造禁止。
- 信頼区間を必ず併記。単一点推定で断定しない。
- 通貨はJPY。小数は千円単位で四捨五入。
```

### P2. チャネルROI評価

```
あなたは有料メディア最適化の専門家です。以下はMMM (PyMC-Marketing) のposterior、各チャネルのspend/revenue/ROAS、Saturation曲線パラメータ、直近28日 incrementality 実験結果です。

<data>{{ $json.mmm_payload }}</data>

# タスク
1. 各チャネルの "真のROAS" (MMM posterior mean [95%CI]) を表で提示。
2. Saturation曲線上の現在地 (未飽和/飽和近傍/飽和) を判定。
3. 限界ROAS (mROAS) を計算し、予算再配分を提案 (合計予算一定の制約で)。
4. MTA (GA4 DDA) との乖離があれば、どちらが信頼できるか理由付きで述べる。
5. 次の incrementality 実験候補を1つ提示。

# 出力
| Channel | Spend | Revenue | ROAS (MMM) | 95%CI | mROAS | Saturation | Δ予算提案 |
その後ナラティブで要約。
```

### P3. AI改善提案生成

```
あなたはグロースチームのChief of Staffです。以下は過去30日のKPIスナップショット、予測、異常、MMM寄与、コホート retention、LTV/CAC です。

<data>{{ $json.full_snapshot }}</data>

# タスク
ICEスコア (Impact × Confidence × Ease, 各1-10) で並べた改善提案を**最低5個・最大8個**生成。各提案は:
- タイトル (動詞開始、15字以内)
- 仮説 (なぜこれが効くか、MMM/コホート根拠を引用)
- アクション (7日以内に実行できる具体手順, 箇条書き3-5)
- 計測方法 (どのメトリクス/期間/有意水準)
- 想定インパクト (金額レンジ、前提を明記)
- ICEスコアと理由

# 制約
- 根拠は必ず<data>内の数値を引用 ("Meta ROAS 1.8, 95%CI[1.2,2.4]" のように)。
- 実験不能な施策は除外。
- 法務/ブランド影響があるものはフラグを立てる。
```

### P4. 異常検知解説

```
あなたはオンコールのデータサイエンティストです。TimeGPT.detect_anomalies が以下の異常を検出しました。

<anomalies>{{ $json.anomalies }}</anomalies>
<context>{{ $json.platform_context }}</context>  # 直近のデプロイ、キャンペーン、価格改定、障害

# タスク
各異常について:
1. 深刻度 (P0/P1/P2) と理由
2. 考えられる原因 (最大3つ, 確率付き)
3. 即時取るべき一次対応 (30分以内)
4. 恒久対応の調査手順
5. False Positive の可能性評価

Slack通知向けに短文(400字)+ Notion調査ログ向けに詳細版 を両方出す。
```

### P5. LTV予測解説

```
あなたはサブスクリプション・エコノミクスの専門家です。以下はBG/NBD+Gamma-GammaおよびPyMC-Marketing CLVの出力、セグメント別 churn率、CAC です。

<data>{{ $json.clv_payload }}</data>

# タスク
1. 全体 LTV (90/180/365日) と セグメント別 LTV を要約。
2. LTV/CAC < 3 のチャネルを警告。
3. churn 先行指標 (使用頻度低下、サポートチケット増) と相関の高いセグメントを特定。
4. "解約を1pt下げたら LTV はいくら増えるか" のレバレッジ試算。
5. 経営層向け3行 + CSチーム向けアクション3つ。
```

### P6. アトリビューション説明

```
あなたは計量マーケティングの教育者です。非エンジニアの経営者に、以下のアトリビューション結果を説明します。

<data>{{ $json.attribution_payload }}</data>  # MMM, GA4 DDA, last-click, Geo Lift の4通り

# タスク
1. 4つの手法が同じチャネルに対してなぜ違う値を出すのか、Cookie崩壊/carryover/saturationの観点で平易に説明。
2. "このチャネルを止めたら売上はいくら減るか" を MMM counterfactual と Geo Lift incrementality の**両方**で提示し、乖離の意味を説明。
3. 意思決定にどれを信じるべきか、推奨と根拠。
4. 図表は使わず、比喩 (蛇口・バスタブ等) を1つ使う。
5. 800字以内。
```

---

## 6. 数値→自然言語レポート化 汎用テンプレート

```
# ROLE
あなたは {{ domain }} の専門アナリストで、数値を誤解なく経営者に伝えるのが得意です。

# INPUT
次のJSONには計算済みの決定的な数値のみが入っています。追加計算や外挿はしないでください。
<json>{{ $json.metrics }}</json>

# STYLE GUIDE
- 1文あたり40字以内、結論先出し (PREP)。
- 数値は必ず単位と期間を併記 ("MRR 12.3M JPY (2026-W14)" のように)。
- 比較は前週比/前年同週比/目標比の3種を優先順位付き。
- 信頼区間・サンプル数・手法名を脚注に。
- 不確実な箇所は「推定」「可能性がある」と明示し、断定しない。

# OUTPUT SECTIONS
1) TL;DR (3行, 200字)
2) Key Numbers (表)
3) What changed & why (因果ではなく相関と注記)
4) What to do next (最大3つ, 期限とオーナー付き)
5) Caveats (手法・前提・欠損)

# GUARDRAILS
- JSONにない数値を発明したら即失格。
- "顕著に" "劇的に" などの副詞は効果量が5σ超のときだけ許可。
- 個人情報や顧客名は出力しない。
```

---

## 7. n8n 実装提案 (具体ワークフロー)

### 7.1 ワークフロー一覧

| # | Workflow 名 | トリガー | 主要ノード |
|---|---|---|---|
| WF-01 | `revops_extract_daily` | Cron 02:00 | Stripe, Shopify, GA4, GoogleAds, MetaAds, TikTokAds, HubSpot, Salesforce, Klaviyo → Postgres |
| WF-02 | `revops_transform` | WF-01 完了 Webhook | Execute Command (`dbt run --select mart.*`) |
| WF-03 | `revops_forecast_weekly` | Cron 月06:00 | Execute Command (`python forecast.py --ensemble`) → Postgres `ml.forecast_weekly` |
| WF-04 | `revops_anomaly` | Cron 毎時 | Execute Command (`python anomaly.py`) → Slack (#revops-alerts) + Anthropic P4 |
| WF-05 | `revops_mmm_monthly` | Cron 1日 07:00 | `python mmm_pymc.py` (長時間, `run_in_background`相当) → `ml.mmm_contributions` |
| WF-06 | `revops_clv_weekly` | Cron 月07:00 | `python clv.py` → `ml.clv` |
| WF-07 | `revops_narrative` | WF-03/05/06 完了後 | Anthropic node × 6 (P1–P6) → Notion DB + Gmail + Slack |
| WF-08 | `revops_error_handler` | Error Trigger | PagerDuty + Slack |

### 7.2 WF-03 ノード詳細 (代表)

1. **Schedule Trigger** (`0 6 * * 1`)
2. **Postgres** — `SELECT date, platform, channel, revenue FROM mart.fct_revenue_daily WHERE date >= now() - interval '104 weeks'`
3. **Code (JS)** — 形を整え一時ファイル書き出し `/tmp/input.parquet`
4. **Execute Command** — `uv run python /opt/revops/forecast.py --input /tmp/input.parquet --horizon 13 --out /tmp/fcst.json`
5. **Read Binary File** → **Move Binary Data** → **Postgres (insert)** `ml.forecast_weekly`
6. **HTTP Request / Anthropic Messages** — P1 プロンプト実行
7. **Slack** — ` #revops-weekly` へ投稿
8. **Notion** — DB 行追加 (Report ページ)
9. **Google Drive** — PDF (via Gotenberg) アーカイブ

### 7.3 Python スクリプト最小例 (`forecast.py` 骨子)

```python
import pandas as pd, json, sys, argparse
from statsforecast import StatsForecast
from statsforecast.models import AutoARIMA, AutoETS, SeasonalNaive
from neuralforecast import NeuralForecast
from neuralforecast.models import NHITS
from nixtla import NixtlaClient
from chronos import ChronosBoltPipeline

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--input'); ap.add_argument('--horizon', type=int, default=13); ap.add_argument('--out')
    args = ap.parse_args()
    df = pd.read_parquet(args.input)  # cols: unique_id, ds, y
    h = args.horizon

    sf = StatsForecast(models=[AutoARIMA(season_length=52), AutoETS(season_length=52), SeasonalNaive(season_length=52)], freq='W')
    f_stat = sf.forecast(df=df, h=h, level=[80,95])

    nf = NeuralForecast(models=[NHITS(h=h, input_size=52, max_steps=500)], freq='W')
    nf.fit(df); f_nn = nf.predict()

    nxt = NixtlaClient()  # API key from env
    f_tgpt = nxt.forecast(df, h=h, freq='W', level=[80,95])

    pipe = ChronosBoltPipeline.from_pretrained('amazon/chronos-bolt-base')
    f_chr = pipe.predict_df(df, h)

    ens = ensemble([f_stat, f_nn, f_tgpt, f_chr], weights=[0.2,0.2,0.35,0.25])
    ens.to_json(args.out, orient='records')

if __name__ == '__main__': main()
```

### 7.4 セキュリティ / 運用

- 全 API キーは n8n Credentials + Vault 連携。
- PII は `dim_customer` の `customer_id` に限定し、LLM には**決して raw email / name を渡さない**。
- LLM 入力は 32k トークン以内、JSON は summarized payload に限定。
- Error Workflow で WF-08 を必ず結線。
- モデルカード (`ml.model_registry`) に `model, version, training_date, metrics, drift_score` を保持し、**drift > 0.2 で自動再学習**。

---

## 8. KPI ダッシュボード (Looker Studio)

- Revenue: MRR, ARR, Net New MRR, NRR, GRR, Churn %, Quick Ratio
- Acquisition: CAC by channel, Payback months, LTV/CAC
- Marketing: Spend, ROAS (MTA), ROAS (MMM 95%CI), mROAS, Saturation gauge
- Product: WAU/MAU, Feature adoption, Activation rate
- Forecast: Next 13w ensemble + confidence band + actual overlay
- Anomaly: timeline chart + severity heatmap
- Cohort: retention curves (monthly acquisition cohorts)

---

## 9. 2025–2026 の実装注意点

- **TimeGPT/Chronos はゼロショットが強い** が、販促イベントや価格改定は **外生変数** として必ず渡す (Chronos は ver 2 以降、TimeGPT は `X_df` でサポート)。
- **MMMはベイズ必須**。頻度主義MMMは不確実性を過小評価する。PyMC-Marketing の posterior を LLM 入力にそのまま渡すと robust になる。
- **LLM の数値計算を信用しない**。計算は決定的コードで、LLMは解釈のみ — これが RevOps における最大の事故回避策。
- **A/B テスト依存からの脱却**: iOS14.5 以降、ピクセル計測は信用できない。Geo Lift + MMM + CLV holdout の三点測量が 2026 の標準。
- **Drift 監視**: `evidently`, `nannyml`, `whylogs` で入力/予測/誤差の分布 drift を毎日計算。
- **コスト**: TimeGPT は系列数 × horizon 課金。階層化して "集約後→配分" が安価。
- **日本特有**: 祝日・ボーナス月・年度末効果・梅雨を Prophet holidays / regressors として明示。

---

## 10. 完了チェックリスト

- [ ] 9 プラットフォーム Extract が日次成功率 > 99.5%
- [ ] `mart.fct_revenue_daily` が遅延 < 6h で更新
- [ ] Forecast MASE が Seasonal Naive 比 25% 改善
- [ ] MMM posterior の R-hat < 1.05, ESS > 1000
- [ ] LTV/CAC がチャネル別に算出され Looker に可視化
- [ ] 6 プロンプトすべてが本番で動作し、Slack/Notion/Gmail 配信済み
- [ ] Drift 監視 + Error Workflow + モデルカード運用中

---

## 11. 引用・参考リンク (再掲 index)

本ドキュメント第 1 章の 1–122 を引用母体とする。実装者は最低限以下の一次情報を読むこと: **#1 TimeGPT論文, #2 Chronos論文, #4 TimesFM論文, #5 Moirai論文, #22 Robynホワイトペーパー, #37 Meridian, #60 pymc-marketing, #58 lifetimes**。

— End of 07_revenue.md —
