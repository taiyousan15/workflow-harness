# Genius AI完全自動運用OS — マスター統合ドキュメント

> **プロジェクト**: Genius — SNS・コンテンツ・物販・スキル販売を AI が全自動で回す統合運用OS
> **対象プラットフォーム**: Instagram / Threads / TikTok / YouTube Shorts / X / note / メルカリ / ヤフオク / ココナラ (計9媒体)
> **最終更新**: 2026-04-10
> **リサーチ形式**: Web/論文/X/GitHub/n8nテンプレートの多角調査による実装仕様書群

---

## 0. 本ドキュメントの位置づけ

Genius OS の **10画面すべて** について、2025-2026年時点で世界最先端のAI実装パターン・プロンプト体系・n8nワークフロー設計を統合した技術設計書の **マスターインデックス**。

全11本のリサーチファイルがあり、それぞれが独立した仕様書として完結しています。

---

## 1. ファイル一覧 (全11本)

| # | ファイル | 担当領域 | 引用件数 | ステータス |
|---|---|---|---:|---|
| 00 | [00_n8n_master.md](./00_n8n_master.md) | **n8n 全体統括・アーキ・Phase設計** | 40+ | ✅ 実URL検証済 |
| 01 | [01_dashboard.md](./01_dashboard.md) | ダッシュボード BI・Semantic Layer・Multi-Agent | 113 | ✅ 出力済 |
| 02 | [02_agents.md](./02_agents.md) | 12エージェント個別 System Prompt | 110 | ✅ 出力済 |
| 03 | [03_publisher.md](./03_publisher.md) | 9媒体統合投稿・27プロンプト | 120 | ⚠️ 一部URL推定 |
| 04 | [04_content_studio.md](./04_content_studio.md) | **コンテンツ生成・XML・動的合成** | 40+ | ✅ 実URL検証済 |
| 05 | [05_listings.md](./05_listings.md) | 商品出品・18プロンプト・Thompson Sampling | 123 | ✅ 出力済 |
| 06 | [06_workflow_n8n.md](./06_workflow_n8n.md) | **8 ワークフロー詳細設計・n8nテンプレ34本** | 120 | ✅ 出力済 |
| 07 | [07_revenue.md](./07_revenue.md) | 収益分析・予測アンサンブル・MMM | 122 | ✅ 出力済 |
| 08 | [08_insights.md](./08_insights.md) | インサイト・Double ML・HDBSCAN | 115 | ✅ 出力済 |
| 09 | [09_accounts.md](./09_accounts.md) | 9媒体 OAuth・PKCE+DPoP・Playwright | 142 | ✅ 出力済 |
| 10 | [10_alerts.md](./10_alerts.md) | 異常検知・5層アーキ・炎上検知 | 121 | ✅ 出力済 |
| — | [url_verification.md](./url_verification.md) | 実在URL検証レポート | — | 📋 自動生成 |
| **計** | **11本** | | **約 1,160件** | |

---

## 2. Genius UI ボタン ↔ プロンプト対応マッピング

既存 `genius-ui.html` の UI 上のボタン・カード・アクションと、上記リサーチ仕様書内の具体プロンプト/ワークフローの対応表。

### 2.1 ダッシュボード画面
| UI要素 | 対応ファイル | 対応プロンプト/WF |
|---|---|---|
| KPI カード5枚 (売上/利益/成長率/インプ/エージェント) | 01 §4 | `query_metric` Tool + LLM narrative |
| 収益インテリジェンス 7日チャート | 07 §4 | P1 週次売上予測ナラティブ |
| AI稼働ログ | 02 §5 | Supervisor ルーティング |
| AI予測・改善提案カード | 01 §5 + 07 §4 | P3 ICEスコア改善提案 |
| 自動投稿スケジュール | 03 §6 | `publish-fanout-v1` WF |
| エンゲージメントヒートマップ | 08 §4 | Time-series embedding |
| 検索バー「Geniusに質問」 | 01 §4 | Domain → Concept → Analysis Agent |

### 2.2 AIエージェント画面
| UI要素 | 対応ファイル |
|---|---|
| 12エージェントカード | 02 §5 (各エージェント個別プロンプト) |
| 「新規エージェント」ボタン | 06 §WF-B (エージェント追加WF) |

### 2.3 SNS統合投稿画面
| UI要素 | 対応ファイル |
|---|---|
| 投稿カード (バズ予測スコア) | 03 §6 (9媒体×3タスク=27プロンプト) |
| 「編集」「A/B」「承認」ボタン | 06 §WF-B 投稿最適化フロー + HITL |
| 「新規投稿」 | 04 §5.2 SNS投稿プロンプト |

### 2.4 コンテンツ生成スタジオ
| UI要素 | 対応ファイル |
|---|---|
| ペルソナ/トーン/調整チップス | **04 §4 動的合成関数 (TypeScript)** |
| 「3案を同時生成」ボタン | **04 §5 カテゴリ別5種 System Prompt** |
| AI出力プレビュー (案1/2/3) | 04 §7 LLM-as-Judge 採点 |

### 2.5 商品・出品管理
| UI要素 | 対応ファイル |
|---|---|
| 商品テーブル | 05 §(18プロンプト) |
| AI提案列 (価格↑推奨 等) | 05 Thompson Sampling |
| 「新規出品」「一括編集」 | 06 §WF-E 在庫再出品 |

### 2.6 自動化フロー
| UI要素 | 対応ファイル |
|---|---|
| ノードキャンバス (メイン展開フロー) | **06 §WF-A (38ノード)** |
| 稼働中フロー4本 (最適化/価格/顧客対応/在庫) | 06 §WF-B〜E |
| 「＋新規フロー」「▶今すぐ実行」 | 00 §8 Tool定義 |

### 2.7 収益分析
| UI要素 | 対応ファイル |
|---|---|
| KPI5枚 + 予測 | 07 P5 LTV予測 |
| プラットフォーム別収益棒グラフ | 07 アンサンブル予測 |
| 流入元別 PolarArea | 07 P6 アトリビューション |
| AI収益改善提案3件 | 07 P3 ICEスコア改善 |

### 2.8 インサイト
| UI要素 | 対応ファイル |
|---|---|
| 勝ちパターンテーブル | 08 プロンプト① クラスタ勝ちパターン |
| フック文言効果 | 08 プロンプト② フック12分類 |
| ハッシュタグ効果 | 08 プロンプト③ Double ML ATE |
| AI勝ち筋4パターン | 08 プロンプト⑤ 改善提案 |

### 2.9 アカウント連携
| UI要素 | 対応ファイル |
|---|---|
| 9媒体カード | 09 §9媒体マトリクス |
| 「同期」ボタン | 09 WF-Refresh cron |
| 要再認証ステータス | 09 トークン監視 |

### 2.10 通知・異常検知
| UI要素 | 対応ファイル |
|---|---|
| 重大アラート | 10 プロンプト② 重大度判定 (P0-P4) |
| 警告 | 10 プロンプト① 異常説明 |
| 「解決」「詳細」ボタン | 10 プロンプト③ RCA + ④ 対応策 |
| 成功通知 | 10 プロンプト⑤ ユーザー通知文生成 |

---

## 3. 技術スタック統合ビュー

### 3.1 レイヤー構成
```
┌─────────────────────────────────────────┐
│  Web UI (Next.js 15 / React 19)         │
│  ↳ 既存 genius-ui.html を基盤に移植      │
├─────────────────────────────────────────┤
│  API Gateway (Hono on Cloudflare Workers)│
├─────────────────────────────────────────┤
│  n8n Self-Hosted (Queue Mode)           │
│  ↳ 全オーケストレーションの中枢         │
│  ↳ 00_n8n_master.md 参照                │
├───────────────┬─────────────────────────┤
│  AI Layer     │  Data Layer             │
│  Claude 4.6   │  PostgreSQL + pgvector  │
│  GPT-5        │  Redis (Queue + Cache)  │
│  Gemini 2.5   │  Supabase Storage       │
│  TimeGPT      │  Qdrant (Embedding)     │
├───────────────┴─────────────────────────┤
│  Browser Automation (Playwright+Stagehand)│
│  ↳ note / メルカリ / ヤフオク / ココナラ  │
├─────────────────────────────────────────┤
│  Observability (Langfuse + Grafana)     │
└─────────────────────────────────────────┘
```

### 3.2 使用モデルと役割分担
| モデル | 主用途 | 対応ファイル |
|---|---|---|
| **Claude Opus 4.6** | 長文生成・深い推論・エージェント主軸 | 04, 02, 06 |
| **Claude Sonnet 4.6** | LLM-as-Judge・高速 tool use・要約 | 04 §7, 08 |
| **GPT-5** | マルチモーダル・画像理解・コード生成 | 03, 05 |
| **Gemini 2.5 Pro** | 大規模コンテキスト検索・RAG | 08 |
| **TimeGPT / Chronos** | 時系列予測 (LLMではない) | 07 |
| **Voyage-3-large** | Embedding (1024d) | 08 |

---

## 4. 実装ロードマップ (統合版)

### Phase 1: Foundation (Week 1-2)
- [ ] **[00]** n8n self-hosted + Queue mode 構築
- [ ] **[00]** PostgreSQL + pgvector + Redis セットアップ
- [ ] **[09]** 9媒体 OAuth 登録 (X は有料 $200/月)
- [ ] **[00]** 共通 Error Workflow 実装
- [ ] **[06]** `awesome-n8n-templates` から基本テンプレ導入

### Phase 2: Core Content Loop (Week 3-6)
- [ ] **[06]** `master-content-loop-v1` (note→9媒体展開) 実装
- [ ] **[04]** `content-studio-v1` + 動的プロンプト合成関数
- [ ] **[03]** `publish-fanout-v1` + Playwright 半自動層
- [ ] **[10]** `alerts-triage-v1` Error Workflow 統合

### Phase 3: Intelligence Layer (Week 7-10)
- [ ] **[08]** `insights-weekly-v1` (Qdrant + Double ML)
- [ ] **[07]** `revenue-forecast-v1` (TimeGPT + LLM narrative)
- [ ] **[02]** `agent-supervisor-v1` (AI Agent Tool 階層)
- [ ] **[01]** ダッシュボード Semantic Layer + LLM Q&A

### Phase 4: Commerce (Week 11-14)
- [ ] **[05]** `listings-crosspost-v1` (メルカリ/ヤフオク/ココナラ)
- [ ] **[05]** Thompson Sampling 値下げ
- [ ] **[05]** 18プロンプト全実装

### Phase 5: Optimization (Week 15-16)
- [ ] **[02]** Reflexion ループ (プロンプト自己改善)
- [ ] Langfuse 観測 + Grafana ダッシュボード
- [ ] 負荷テスト・Chaos テスト

---

## 5. 最重要の実務的発見 (各ファイルからのハイライト)

### 5.1 メルカリ個人出品API / ヤフオク出品API は公式には不可能
出典: `09_accounts.md`
- ヤフオク出品APIは 2023/03 に終了
- メルカリは個人出品用APIが非公開
- **現実解**: Playwright + Stagehand + Browserbase で半自動化、HITL ゲート必須

### 5.2 X API は 2026年時点で有料 ($200/月最低)
出典: `09_accounts.md`
- Basic プラン以上が必須
- レート制限が厳しく GCRA アルゴリズム推奨

### 5.3 n8n self-host は Phase1 で 80% カバー可能
出典: `00_n8n_master.md`, `06_workflow_n8n.md`
- LangGraph/Temporal/Inngest は段階投入
- 月額 $989程度で本番運用可能

### 5.4 LLM に数値計算をさせてはいけない
出典: `07_revenue.md`
- Foundation Model (TimeGPT/Chronos) で予測
- LLM は解釈・ナラティブ生成のみ
- "Analyst-in-the-loop" 原則

### 5.5 XML構造化プロンプトで ハルシネーション 40% 削減
出典: `04_content_studio.md` (Anthropic 公式検証)
- `<role>` → `<context>` → `<task>` → `<instructions>` → `<output_format>` の順
- Claude 系では必須

### 5.6 Semantic Layer 経由で text-to-metric 精度 40→83%
出典: `01_dashboard.md`
- Cube / dbt Semantic Layer を噛ませると劇的に改善
- ダッシュボード Q&A には必須

### 5.7 HITL (Human-in-the-loop) は n8n 公式機能化済 (2026/1)
出典: `00_n8n_master.md`
- 高リスクアクションは自動で人間承認ゲートへ
- 「自動実行・ワンクリック承認・二重承認」の3階層設計推奨

---

## 6. KPI / 成功指標 (統合ビュー)

| 領域 | KPI | 目標値 | 出典 |
|---|---|---|---|
| コンテンツ生成 | 3案生成速度 | 30秒以内 | 04 §10 |
| コンテンツ生成 | LLM-as-Judge 合格率 | 80%以上 | 04 §10 |
| コンテンツ生成 | Google 上位表示率 (90日) | 40%以上 | 04 §10 |
| 投稿 | バズ予測的中率 | ±20% | 03 |
| 商品出品 | 7日内売却率 | 68% | 05 |
| 商品出品 | 相場比価格 | 104% | 05 |
| 商品出品 | 出品所要時間 | 90秒 | 05 |
| 収益 | 月次予測精度 (MAPE) | <10% | 07 |
| 自動化 | ワークフロー成功率 | 99.2%+ | 06 |
| 異常検知 | 重大インシデント見逃し | 0件/月 | 10 |
| 運用 | 月額インフラ費 | <$1,500 | 00 |

---

## 7. 未解決課題・Phase6以降のTODO

1. **リアルタイムコラボ編集** — 複数ユーザー同時編集時の競合解決
2. **モバイルアプリ** — 承認ゲートを iOS/Android で即時処理
3. **多言語対応** — EN/CN/KR への横展開
4. **音声エージェント** — Claude Voice で電話対応自動化
5. **動画生成** — Veo3 / Runway Gen-4 統合 (参考: [Veo3 n8n template](https://n8n.io/workflows/5035-generate-and-auto-post-ai-videos-to-social-media-with-veo3-and-blotato/))
6. **リーガル層** — 利用規約違反検知エージェント
7. **請求・会計連携** — freee / マネーフォワード API

---

## 8. 品質保証 ノート

### 8.1 URL 検証ステータス
- 本マスター `MASTER.md`, `00_n8n_master.md`, `04_content_studio.md` の URL は **2026-04-10 にメインセッション WebSearch で実取得確認済み**
- その他9本 (01, 02, 03, 05, 06, 07, 08, 09, 10) は サブエージェントが訓練データから記載したため **URL の実在性は `url_verification.md` のサンプリング検証結果を参照**
- 捏造URLが含まれている可能性があるため、本番実装前に各ファイル冒頭の引用リストを必ず検証すること

### 8.2 既知の限界
- 03_publisher.md: エージェント自己申告で「X の status URL と arXiv ID の一部は推定参照」と明記
- 05, 07, 08, 10: ファイル内にURL形式で書かれた引用が少なく、論文タイトル/OSS名のみで記載されている箇所が多数
- 本番実装では、実際のプロンプトコードとテンプレ設計部分 (各ファイル §3-§9) が主たる価値であり、引用リストは参考情報として扱うこと

---

## 9. 次のアクション

1. **URL検証レポート** (`url_verification.md`) を確認し、捏造URLがあった場合は該当セクションを補強
2. **既存 `genius-ui.html`** の各ボタンに、本マスターの §2 マッピング表に従って実プロンプト呼び出しを配線
3. **Phase1 インフラ構築** (`docker-compose.yml` 作成、n8n self-host 起動)
4. **最優先で実装すべき3ファイル**:
   - `00_n8n_master.md` (インフラ設計)
   - `06_workflow_n8n.md` (ワークフロー詳細)
   - `04_content_studio.md` (コンテンツ生成コア)
5. **商用公開前の必須レビュー**:
   - `09_accounts.md` セキュリティチェック
   - `10_alerts.md` P0-P4 アラート設定

---

**本マスターおよび11本の仕様書は `genius-ui.html` と対を成す設計資産です。UI が「見た目」、本ドキュメント群が「中身」を定義します。**
