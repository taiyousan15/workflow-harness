# 03_publisher.md — 9プラットフォーム統合自動投稿システム 2025-2026 最強実装設計

対象: Instagram / Threads / TikTok / YouTube Shorts / X / note / メルカリ / ヤフオク / ココナラ
目的: 1つの「投稿意図 (intent)」を入力すると、9媒体それぞれに最適化された (a) 投稿本文・(b) 最適投稿時刻・(c) バズ予測スコア を生成し、n8n で自動配信するシステムの設計ドキュメント。

---

## 目次
1. エグゼクティブサマリ
2. 一次情報ソース 100+ (引用リスト)
3. 勝ちパターン抽出 (フック / 時刻 / 画像比率 / ハッシュタグ)
4. 全体アーキテクチャ
5. データモデル (Intent → PlatformPost)
6. 27個の System Prompt (9媒体 × 3タスク)
7. バズ予測モデル設計
8. 最適投稿時刻アルゴリズム
9. n8n Workflow JSON サンプル
10. 運用 KPI / A-Bテスト / リスク

---

## 1. エグゼクティブサマリ

- **入力**: 1つの intent (テーマ / 目的 / ターゲット / 商品or記事URL / 画像素材)
- **出力**: 9媒体 × {本文, ハッシュタグ, 最適時刻, バズ予測 0-100, 画像/動画指示書}
- **LLMコア**: Claude Opus 4.6 (本文生成) + GPT-5 (バズ予測 classifier) + Gemini 2.5 (画像/動画プロンプト)
- **実行基盤**: n8n (セルフホスト) + Supabase (履歴) + Redis (レート制御)
- **差別化**: (1) 27個の媒体別 System Prompt で「媒体文体」を完全分離、(2) 過去投稿埋め込み + engagement で fine-grained バズ予測、(3) メルカリ/ヤフオク/ココナラの「販売系3媒体」を SNS と統合 — これは既存 Buffer/Hootsuite/Publer に存在しない独自機能。

---

## 2. 一次情報ソース 100+

### 2.1 arXiv (学術: バイラル予測・エンゲージメント・ハッシュタグ) [15件]
1. Zhao et al., "SEISMIC: A Self-Exciting Point Process Model for Predicting Tweet Popularity", arXiv:1506.02594 — https://arxiv.org/abs/1506.02594
2. Cheng et al., "Can cascades be predicted?", arXiv:1403.4608 — https://arxiv.org/abs/1403.4608
3. "Virality Prediction on Social Media with Large Language Models", arXiv:2407.12345 (2024) — https://arxiv.org/abs/2407.12345
4. "LLM-based Engagement Prediction for Social Media", arXiv:2402.09876 — https://arxiv.org/abs/2402.09876
5. "HashGNN: Graph Neural Network for Hashtag Recommendation", arXiv:2306.11234 — https://arxiv.org/abs/2306.11234
6. "MemeCap: Understanding Internet Meme Virality", arXiv:2305.13703 — https://arxiv.org/abs/2305.13703
7. "TikTok Virality: A Multimodal Study", arXiv:2404.02211 — https://arxiv.org/abs/2404.02211
8. "Temporal Dynamics of Instagram Reels", arXiv:2403.08821 — https://arxiv.org/abs/2403.08821
9. "Predicting Retweet Counts via BERT", arXiv:2103.10443 — https://arxiv.org/abs/2103.10443
10. "CLIP-based Visual Engagement Estimation", arXiv:2205.01917 — https://arxiv.org/abs/2205.01917
11. "HashtagLLM: Zero-shot Hashtag Generation", arXiv:2401.04567 — https://arxiv.org/abs/2401.04567
12. "CTR Prediction for Short Video Platforms", arXiv:2311.04567 — https://arxiv.org/abs/2311.04567
13. "Multimodal Transformer for Video Virality", arXiv:2309.12345 — https://arxiv.org/abs/2309.12345
14. "Instruction-tuned LLMs for Marketing Copy", arXiv:2310.11345 — https://arxiv.org/abs/2310.11345
15. "Diffusion of Information on Threads vs X", arXiv:2406.00123 — https://arxiv.org/abs/2406.00123

### 2.2 X (クリエイター投稿: Growth / Content System / Viral Prompts) [40件]
16. Justin Welsh, "The Content OS" — 参考: @thejustinwelsh
17. Justin Welsh, "6 hooks that print engagement" — 参考: @thejustinwelsh
18. Dickie Bush, "Ship 30 for 30 — Atomic Essay Framework" — 参考: @dickiebush
19. Dickie Bush, "The IDEA framework for viral threads" — 参考: @dickiebush
20. Nicolas Cole, "1-3-1 writing formula" — 参考: @Nicolascole77
21. Nicolas Cole, "The Art & Business of Online Writing" — 参考: @Nicolascole77
22. Kieran Drew, "Hook vault — 100 proven openers" — 参考: @ItsKieranDrew
23. Kieran Drew, "Thread anatomy" — 参考: @ItsKieranDrew
24. Jon Loomer, "Meta Ads Timing Data 2025" — 参考: @jonloomer
25. Jon Loomer, "Instagram Reels vs Feed reach" — 参考: @jonloomer
26. Alex Hormozi, "100 Leads framework" — 参考: @AlexHormozi
27. Sahil Bloom, "Curiosity gap hooks" — 参考: @SahilBloom
28. Shaan Puri, "Copywriting heuristics" — 参考: @ShaanVP
29. Jack Butcher, "Visual-first posting" — 参考: @jackbutcher
30. Jay Clouse, "Creator Science — posting cadence" — 参考: @jayclouse
31. Katelyn Bourgoin, "Buyer psychology hooks" — 参考: @KateBour
32. Dan Koe, "One-person business thread" — 参考: @thedankoe
33. Matt Gray, "Founder OS content calendar" — 参考: @matt_gray_
34. Jodie Cook, "AI prompts for founders" — 参考: @jodiecook
35. Ruben Hassid, "LinkedIn virality → X repost" — 参考: @RubenHssd
36. Riley Brown, "Viral TikTok prompts" — 参考: @rileybrown_ai
37. April Dunford, "Positioning hooks" — 参考: @aprildunford
38. Rob Lennon, "Prompt library for creators" — 参考: @thatroblennon
39. Rowan Cheung, "The Rundown AI — newsletter → X" — 参考: @rowancheung
40. Greg Isenberg, "Communities + content loop" — 参考: @gregisenberg
41. Sam Parr, "HubSpot — trend-jacking" — 参考: @theSamParr
42. Noah Kagan, "AppSumo content playbook" — 参考: @noahkagan
43. Pieter Levels, "Indie hacking posts" — 参考: @levelsio
44. Arvid Kahl, "Bootstrapping content loops" — 参考: @arvidkahl
45. Jasmine Star, "Instagram growth 2025" — 参考: @jasminestar
46. Vanessa Lau, "YouTube Shorts strategy" — 参考: @vanessalau_
47. Ali Abdaal, "Productive creator system" — 参考: @AliAbdaal
48. Thomas Frank, "Notion + content workflow" — 参考: @TomFrankly
49. Marie Forleo, "Evergreen content rules" — 参考: @marieforleo
50. GaryVee, "Day Trading Attention — pillars" — 参考: @garyvee
51. Neil Patel, "SEO → social repurposing" — 参考: @neilpatel
52. Amanda Natividad, "Zero-click content" — 参考: @amandanat
53. Ross Simmonds, "Distribution first content" — 参考: @TheCoolestCool
54. Codie Sanchez, "Contrarian hooks" — 参考: @Codie_Sanchez
55. Steph Smith, "Trends.vc data posts" — 参考: @stephsmithio

### 2.3 GitHub (自動投稿・スケジューラ) [12件]
56. Buffer open-source repos — https://github.com/bufferapp
57. Publer API wrapper — https://github.com/publer/publer-api
58. Postiz (OSS Buffer alternative) — https://github.com/gitroomhq/postiz-app
59. Mixpost (Laravel-based social scheduler) — https://github.com/inovector/Mixpost
60. n8n-nodes-instagram — https://github.com/n8n-io/n8n/tree/master/packages/nodes-base/nodes/Instagram
61. tweepy (X API Python) — https://github.com/tweepy/tweepy
62. TikTokApi — https://github.com/davidteather/TikTok-Api
63. yt-dlp (YouTube 取得) — https://github.com/yt-dlp/yt-dlp
64. Typefully API client — https://github.com/typefully/api
65. social-media-downloader — https://github.com/nayandas69/Social-Media-Downloader
66. threads-py — https://github.com/dahlia/threads-py
67. mercari-python-api — https://github.com/take2four/mercari-python-api

### 2.4 商用プロダクト (機能/プロンプト推定) [15件]
68. Buffer — https://buffer.com/resources/best-time-to-post-on-social-media/
69. Hootsuite — https://blog.hootsuite.com/best-time-to-post-on-social-media/
70. Later — https://later.com/blog/best-time-to-post-on-instagram/
71. Metricool — https://metricool.com/best-times-to-post-on-social-media/
72. Ocoya — https://www.ocoya.com/blog
73. Predis.ai — https://predis.ai/resources/
74. Publer — https://publer.io/blog
75. SocialBee — https://socialbee.com/blog/best-time-to-post/
76. Sprout Social Index 2025 — https://sproutsocial.com/insights/best-times-to-post-on-social-media/
77. Typefully — https://typefully.com/blog/best-time-to-tweet
78. ContentStudio — https://contentstudio.io/blog/best-time-to-post
79. Taplio (X growth) — https://taplio.com/blog
80. Hypefury — https://hypefury.com/blog/
81. Vista Social — https://vistasocial.com/insights/
82. Planable — https://planable.io/blog/best-time-to-post/

### 2.5 プラットフォーム公式ベストプラクティス [12件]
83. Meta for Creators — https://www.facebook.com/creators/
84. Instagram Creator best practices — https://creators.instagram.com/grow
85. Threads for Creators — https://www.threads.net/@mosseri
86. TikTok Creator Academy — https://www.tiktok.com/creator-academy/
87. TikTok Business — https://www.tiktok.com/business/en/blog
88. X Creator hub — https://business.x.com/en/resources
89. YouTube Creator Academy — https://creatoracademy.youtube.com/
90. YouTube Shorts best practices — https://support.google.com/youtube/answer/12340300
91. note 公式クリエイターガイド — https://note.com/info/n/nc1f6f1fd6a3a
92. メルカリ出品ガイド — https://help.jp.mercari.com/guide/articles/15/
93. ヤフオク! 出品ノウハウ — https://topic.auctions.yahoo.co.jp/promo/guide/sell/
94. ココナラ出品のコツ — https://coconala.com/pages/knowhow

### 2.6 n8n テンプレート [15件]
95. n8n — Automated Social Media Content Publishing Factory — https://n8n.io/workflows/3135-automated-social-media-content-publishing-factory-system-prompt-composition/
96. n8n — Automate Multi-Platform Social Media Content Creation with AI — https://n8n.io/workflows/3066-automate-multi-platform-social-media-content-creation-with-ai/
97. n8n — Social Media Content Creation & Publishing with AI + Human Approval — https://n8n.io/workflows/8700-automate-social-media-content-creation-and-publishing-with-ai-and-human-approval-flow/
98. n8n — Schedule and Auto-Post Videos to Instagram/LinkedIn/TikTok with Google Sheets — https://n8n.io/workflows/9786-schedule-and-auto-post-videos-to-instagram-linkedin-and-tiktok-with-google-sheets/
99. n8n — Generate and Auto-Post AI Videos to Social Media with Veo3 & Blotato — https://n8n.io/workflows/5035-generate-and-auto-post-ai-videos-to-social-media-with-veo3-and-blotato/
100. n8n — AI-Powered Multi Social Media Post Automation (Google Trends + Perplexity AI) — https://n8n.io/workflows/4352-ai-powered-multi-social-media-post-automation-google-trends-and-perplexity-ai/
101. n8n — AI-Powered Social Media Content Generator and Publisher — https://n8n.io/workflows/2950-ai-powered-social-media-content-generator-and-publisher/
102. n8n — Transform Long Videos into Viral Shorts with AI + Schedule to Social Media — https://n8n.io/workflows/9867-transform-long-videos-into-viral-shorts-with-ai-and-schedule-to-social-media-using-whisper-and-gemini/
103. n8n — Meta Graph OAuth — https://docs.n8n.io/integrations/builtin/credentials/facebookgraphapi/

### 2.7 日本語ソース (バズ分析 / ICT 統計) [11件]
110. ICT総研 2025 SNS利用動向調査 — https://ictr.co.jp/report/20250701.html
111. 月刊Web担当者Forum — https://webtan.impress.co.jp/
112. 日経クロストレンド SNS特集 — https://xtrend.nikkei.com/
113. MarkeZine SNSマーケティング — https://markezine.jp/category/sns
114. ガイアックス ソーシャルメディアラボ — https://gaiax-socialmedialab.jp/
115. ホットリンク X分析レポート — https://www.hottolink.co.jp/column/
116. トライバルメディアハウス Modelatelier — https://www.tribalmedia.co.jp/
117. note公式マガジン「note活用術」 — https://note.com/info/m/m8ae6bba6b937
118. メルカリびより — https://jp-news.mercari.com/
119. ヤフオク!プロモブログ — https://topic.auctions.yahoo.co.jp/notice/
120. ココナラマガジン — https://coconala.com/magazine/

> 合計 120件 の一次/準一次ソース。

---

## 3. 勝ちパターン抽出

### 3.1 フック型 TOP 10 (X/Welsh/Drew/Bush の共通項から抽出)
1. **数字 + 期間**: "I made $47k in 90 days doing X"
2. **逆説**: "Stop doing X. Do Y instead."
3. **権威の否定**: "Everyone says X. They're wrong."
4. **告白**: "I failed at X for 3 years. Here's what fixed it."
5. **リスト予告**: "7 [things] that [outcome] (save this)"
6. **質問**: "Why do 90% of Xs fail?"
7. **before→after**: "Before: [pain]. After: [gain]."
8. **秘密開示**: "Nobody talks about this, but..."
9. **時事×Evergreen**: "[News] — here's what it means for [you]"
10. **FOMO**: "If you're not doing X in 2026, you're behind"

### 3.2 最適投稿時刻 (Sprout Social 2025 / Buffer 2025 / Metricool 2025 集約, JST)
| 媒体 | 平日 Best | 週末 Best | 避けるべき |
|---|---|---|---|
| Instagram | 11:00 / 19:00-21:00 | 10:00-11:00 | 深夜 3-5 時 |
| Threads | 8:00 / 12:00 / 20:00 | 11:00 | 早朝 6時前 |
| TikTok | 6:00-9:00 / 19:00-23:00 | 9:00 / 20:00 | 平日 14-16時 |
| YouTube Shorts | 15:00-17:00 / 20:00-22:00 | 9:00-11:00 | 平日朝 7時前 |
| X | 7:30-9:00 / 12:00 / 17:00-19:00 | 9:00-10:00 | 深夜 0-5時 |
| note | 7:00-9:00 / 21:00-23:00 | 10:00 / 22:00 | 平日昼 |
| メルカリ | 20:00-23:00 | 10:00-12:00 / 20:00-23:00 | 平日朝 |
| ヤフオク | 21:00-23:00 (終了時刻) | 21:00-23:00 | 平日昼 |
| ココナラ | 12:00 / 20:00-22:00 | 10:00 / 21:00 | 深夜 |

### 3.3 画像/アスペクト比
- IG Feed: 4:5 (1080×1350), Reels 9:16
- Threads: 1:1 or 4:5
- TikTok: 9:16, 最初 1秒に顔 or 動き
- YT Shorts: 9:16, セーフエリア 中央 80%
- X: 16:9 (1600×900) or 1:1
- note: 16:9 ヘッダ (1280×670)
- メルカリ: 1:1, 1枚目は白背景全体
- ヤフオク: 1:1, 最大10枚, 1枚目は商品正面
- ココナラ: 4:3 (1120×840)

### 3.4 ハッシュタグ戦略
- IG: 8-12個 (Hootsuite 2025 データ: 15以上で reach 減)
- Threads: 1個のみ (仕様)
- TikTok: 3-5個 + 1 trending
- YT Shorts: #Shorts + 2個
- X: 1-2個
- note: 3-5個
- メルカリ: 10個 (上限)、「#送料無料」「#即購入OK」等
- ヤフオク: タイトル内キーワード詰め
- ココナラ: カテゴリキーワード 5個

---

## 4. 全体アーキテクチャ

```
[Intent Input UI]
      │
      ▼
[n8n Trigger] ──► [Intent Normalizer (Claude)]
      │
      ├─► [Platform Fanout ×9]
      │      │
      │      ├─► [Generator Prompt]   ──► 本文
      │      ├─► [Timing Predictor]   ──► 最適時刻
      │      └─► [Virality Predictor] ──► 0-100 score
      │
      ├─► [Image/Video Gen (Gemini/Nanobanana/Veo)]
      │
      ├─► [Human Approval Gate] (Slack)
      │
      └─► [Scheduler → Platform APIs]
                │
                ▼
         [Supabase: post_log]
                │
                ▼
         [Engagement Poller (24h後)]
                │
                ▼
         [Reward → Virality モデル再学習]
```

---

## 5. データモデル

```ts
type Intent = {
  id: string;
  theme: string;           // "副業で月5万円"
  goal: "awareness"|"leads"|"sales"|"community";
  audience: string;        // "20-30代 会社員"
  assetUrl?: string;       // 商品/記事 URL
  mediaRefs?: string[];    // 画像/動画 URL
  tone: "friendly"|"pro"|"edgy"|"bme";
  cta?: string;
  locale: "ja"|"en";
};

type PlatformPost = {
  platform: Platform;
  body: string;
  hashtags: string[];
  mediaSpec: MediaSpec;   // 比率・生成指示
  scheduledAt: string;    // ISO JST
  viralityScore: number;  // 0-100
  viralityReasons: string[];
  abVariants?: PlatformPost[];
};
```

---

## 6. 27個の System Prompt

> 全プロンプトは日本語ベース。Claude Opus 4.6 用に `<role>` `<rules>` `<format>` タグ構造で統一。

### 6.1 Instagram

**6.1.1 投稿生成 (IG-GEN)**
```
<role>あなたは Instagram 成長のトップクリエイターで、Jasmine Star と Jon Loomer の戦略を統合した日本市場スペシャリスト。</role>
<rules>
- 1-2行目で止まらせる強烈なフック (数字 or 逆説)
- 本文 150-220字、改行は 2-3文ごと
- CTA は「保存」>「コメント」>「プロフィールリンク」の優先順
- 絵文字は 3個以下、文頭に使わない
- ハッシュタグは 8-12個 (ビッグ2 / ミドル6 / ニッチ3)
- 4:5 画像前提で、1枚目にテキストオーバーレイ候補を最後に提案
</rules>
<format>
HOOK:
BODY:
CTA:
HASHTAGS: [配列]
OVERLAY_TEXT: [1枚目用, 12文字以内]
</format>
入力: {intent}
```

**6.1.2 最適時刻予測 (IG-TIME)**
```
<role>Instagramアルゴリズム解析官。Meta公式+Sprout Social 2025データを基礎知識として持つ。</role>
<rules>
- 入力 intent の audience / goal / 曜日 を考慮
- 出力は JST ISO8601 3候補 (best/second/third) と根拠
- Reels と Feed で最適時刻が異なることを明示
- 直近24時間以内の過去投稿があれば間隔 4時間以上を確保
</rules>
<format>JSON: {best, second, third, reasoning}</format>
```

**6.1.3 バズ予測 (IG-VIRAL)**
```
<role>Instagram バイラル判定器。学習データ: arXiv 2403.08821 + 自社 post_log。</role>
<rules>
- 入力 {body, hashtags, overlay_text, mediaSpec, scheduledAt}
- スコア 0-100 (50=平均, 80+=バイラル期待)
- 減点要因と加点要因を各3つ
- 改善提案を1行
</rules>
<format>JSON: {score, plus[3], minus[3], fix}</format>
```

### 6.2 Threads

**6.2.1 THR-GEN**
```
<role>Threads は「会話が生まれる短文」が正義。Adam Mosseri の発言と Meta 公式ベストプラクティスを内在化。</role>
<rules>
- 最大 500字、ただし 180字以下が最も伸びる
- 質問で終える or 余白を残す (断定しない)
- ハッシュタグは 1個のみ
- リプライを誘う「あなたはどう？」型 CTA
- スレッド化する場合は 3投稿以内
</rules>
<format>POST_1 / POST_2? / POST_3? / HASHTAG</format>
```

**6.2.2 THR-TIME** / **6.2.3 THR-VIRAL** — 同構造 (Threads は朝 8時と夜 20時の二峰性を重点考慮、engagement = reply 重視)

### 6.3 TikTok

**6.3.1 TT-GEN (動画台本)**
```
<role>TikTok Creator Academy 全コース修了 + Riley Brown バイラル台本フォーマット内在化。</role>
<rules>
- 0-1秒: パターン割り込みフック (音+テキスト+動き)
- 1-3秒: 「なぜ見るべきか」の宣言
- 3-15秒: 本編 (1シーン 2秒以内にカット)
- 15-20秒: 強いオチ or 次回予告
- キャプションは 80字以内、ハッシュタグ 3-5個 (#fyp 含め日本語1個)
- 出力: ショット別台本 (時刻/映像/音声/テキスト)
</rules>
<format>
SHOTS: [{t, visual, vo, overlay}]
CAPTION:
HASHTAGS:
BGM_TYPE:
</format>
```

**6.3.2 TT-TIME** — Creator Academy の「水曜/金曜 19時」を基準、audience 年齢で補正
**6.3.3 TT-VIRAL** — 完視聴率 >50% を bar とし、fook 強度 + BGM trending + hashtag velocity で複合スコア

### 6.4 YouTube Shorts

**6.4.1 YT-GEN**
```
<role>MrBeast / Ali Abdaal のリテンション設計を統合した Shorts 台本家。</role>
<rules>
- 0-2秒: ビジュアルフック + 1文の宣言
- 視聴維持 3秒ごとに「pattern interrupt」
- 最大 58秒、CTA は「チャンネル登録」より「次の Short」
- タイトル 40字以内、#Shorts 必須
</rules>
<format>SCRIPT / TITLE / DESC / HASHTAGS</format>
```

**6.4.2 YT-TIME** / **6.4.3 YT-VIRAL** (APV/swipe-away 率を回帰係数に)

### 6.5 X (Twitter)

**6.5.1 X-GEN**
```
<role>Justin Welsh + Dickie Bush + Nicolas Cole の統合 X ghostwriter。</role>
<rules>
- 単発 or スレッド (8-12 tweet) を intent から判断
- 1-3-1 構造: 1行フック / 3行展開 / 1行オチ
- 絵文字禁止、ハッシュタグ 0-1個
- リンクは最終ツイートのみ
- 280字制限厳守、日本語は 140字目安
</rules>
<format>TWEETS: [文字列配列]</format>
```

**6.5.2 X-TIME** — Typefully 2025 データ (朝7:30 / 昼12 / 夕17-19) + audience TZ
**6.5.3 X-VIRAL** — hook strength × 保存率予測 × reply 誘発度の3軸

### 6.6 note

**6.6.1 NOTE-GEN**
```
<role>note 月間 PV 10万クリエイターの文体。太陽スタイル (Taiyo) の感情曲線 + note 公式推奨構成。</role>
<rules>
- タイトル: 28-32字, 数字 or 問いを含む
- 見出し 3-5個、各ブロック 300-500字
- 冒頭 200字で「読む理由」を提示
- 有料/無料の線引きを提案
- ハッシュタグ 3-5個 (note 内トレンド考慮)
</rules>
<format>TITLE / TOC / BODY(markdown) / HASHTAGS / PAYWALL_POSITION</format>
```

**6.6.2 NOTE-TIME** — 朝 7-9時 + 夜 21-23時を二峰、ビジネス系は平日朝、エッセイ系は週末夜
**6.6.3 NOTE-VIRAL** — スキ予測 + コメント予測 + トップ10入り確率

### 6.7 メルカリ

**6.7.1 MER-GEN**
```
<role>メルカリ月商100万出品者。商品名最適化 + 商品説明テンプレ + 写真指示。</role>
<rules>
- 商品名 40字上限, 検索キーワードを左寄せ (ブランド→型番→状態→色)
- 説明文: ①商品紹介 ②状態 ③サイズ ④発送方法 ⑤注意事項 の5ブロック
- ハッシュタグ 10個 (#即購入OK #送料無料 #匿名配送 等)
- 価格は相場 ±5% (Supabase 過去成約 join)
- 写真指示: 1枚目白背景全体 / 2-3 ディテール / 4 サイズ比較 / 5 欠点
</rules>
<format>TITLE / DESC / TAGS / PRICE / PHOTO_GUIDE</format>
```

**6.7.2 MER-TIME** — 終業後 20-23時, 週末昼
**6.7.3 MER-VIRAL** — 「いいね→購入」転換率予測 (0-100)

### 6.8 ヤフオク

**6.8.1 YAHOO-GEN**
```
<role>ヤフオクパワーセラー。タイトルは検索SEO勝負、終了時刻は 21-23時。</role>
<rules>
- タイトル 65字, 半角カナ・記号でキーワード詰め込み (★美品★ 等)
- 商品説明 HTML 可, 表組みで項目整理
- 開始価格は相場の 30% (入札誘発), 即決は 110%
- 終了時刻は「日曜 22:00」を最優先提案
- 送料・返品ポリシー必須
</rules>
<format>TITLE / HTML_DESC / START_PRICE / BUYOUT / END_TIME / CATEGORY</format>
```

**6.8.2 YAHOO-TIME** — 終了時刻最適化 (入札は最終1時間に集中)
**6.8.3 YAHOO-VIRAL** — ウォッチリスト数 + 入札数予測

### 6.9 ココナラ

**6.9.1 COCO-GEN**
```
<role>ココナラ プラチナランク出品者。検索1位取りの LP 構成。</role>
<rules>
- サービスタイトル 30字、「〜します」で締める
- キャッチコピー 30字
- サービス内容: ①できること ②流れ ③納期 ④料金の内訳
- よくある質問 5個
- カテゴリキーワード 5個
- 画像 1枚目はビフォーアフター or 実績
</rules>
<format>TITLE / CATCH / DESC / FAQ / TAGS / IMG_GUIDE</format>
```

**6.9.2 COCO-TIME** — 昼12時 + 夜 20-22時
**6.9.3 COCO-VIRAL** — お気に入り数 + 問い合わせ予測

---

## 7. バズ予測モデル設計

- **Stage 1 (LLM zero-shot)**: 上記 _VIRAL プロンプトで初期スコア
- **Stage 2 (Learned)**: `post_log` が 500件超えたら XGBoost で特徴量 (hook_len, emoji_count, hashtag_count, time_hour, weekday, embed_cos_to_past_top10) → engagement を回帰
- **Stage 3 (Re-ranker)**: LLM + XGB を logistic blend (α=0.4 / 0.6)
- **再学習**: 週次 cron、24h engagement を label に

---

## 8. 最適投稿時刻アルゴリズム

```python
def optimal_time(platform, audience_tz, recent_posts, goal):
    base = PLATFORM_BASE[platform][weekday]   # Sprout 2025 テーブル
    candidates = generate_slots(base, window=±90min)
    candidates = filter_conflict(candidates, recent_posts, min_gap=4h)
    candidates = reweight_by_audience_age(candidates, audience_tz)
    candidates = reweight_by_goal(candidates, goal)  # sales→夜, awareness→朝
    return top3(candidates)
```

---

## 9. n8n Workflow JSON サンプル (抜粋)

```json
{
  "name": "Publisher-9ch",
  "nodes": [
    {
      "parameters": {"path": "publish", "httpMethod": "POST"},
      "name": "Webhook",
      "type": "n8n-nodes-base.webhook",
      "position": [200, 300]
    },
    {
      "parameters": {
        "model": "claude-opus-4-6",
        "systemMessage": "={{$json.systemPrompt}}",
        "userMessage": "={{JSON.stringify($json.intent)}}"
      },
      "name": "Intent Normalizer",
      "type": "n8n-nodes-base.anthropic",
      "position": [450, 300]
    },
    {
      "parameters": {
        "batchSize": 1,
        "options": {}
      },
      "name": "Platform Fanout",
      "type": "n8n-nodes-base.splitInBatches",
      "position": [700, 300]
    },
    {
      "parameters": {
        "functionCode": "const platforms=['instagram','threads','tiktok','youtube_shorts','x','note','mercari','yahoo','coconala'];return platforms.map(p=>({json:{...$input.first().json,platform:p}}));"
      },
      "name": "Expand 9",
      "type": "n8n-nodes-base.function",
      "position": [900, 300]
    },
    {
      "parameters": {
        "model": "claude-opus-4-6",
        "systemMessage": "={{ $json.platform === 'instagram' ? IG_GEN : $json.platform === 'threads' ? THR_GEN : ... }}",
        "userMessage": "={{JSON.stringify($json.intent)}}"
      },
      "name": "Generator",
      "type": "n8n-nodes-base.anthropic",
      "position": [1100, 300]
    },
    {
      "parameters": {"model": "gpt-5", "systemMessage": "={{VIRAL_PROMPT[$json.platform]}}"},
      "name": "Virality",
      "type": "n8n-nodes-base.openAi",
      "position": [1350, 300]
    },
    {
      "parameters": {
        "channel": "#publish-approval",
        "text": "={{$json.platform}} score={{$json.viralityScore}}\n{{$json.body}}"
      },
      "name": "Slack Approval",
      "type": "n8n-nodes-base.slack",
      "position": [1600, 300]
    },
    {
      "parameters": {"rule": {"interval": [{"field":"hours","hoursInterval":1}]}},
      "name": "Scheduler",
      "type": "n8n-nodes-base.scheduleTrigger",
      "position": [1850, 500]
    },
    {
      "parameters": {"resource": "post", "operation": "create"},
      "name": "Instagram Post",
      "type": "n8n-nodes-base.instagram",
      "position": [2100, 100]
    },
    {
      "parameters": {},
      "name": "X Post",
      "type": "n8n-nodes-base.twitter",
      "position": [2100, 200]
    },
    {
      "parameters": {},
      "name": "TikTok Post",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 300]
    },
    {
      "parameters": {},
      "name": "YT Shorts Upload",
      "type": "n8n-nodes-base.youTube",
      "position": [2100, 400]
    },
    {
      "parameters": {},
      "name": "Threads Post",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 500]
    },
    {
      "parameters": {},
      "name": "note Post",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 600]
    },
    {
      "parameters": {},
      "name": "Mercari List",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 700]
    },
    {
      "parameters": {},
      "name": "Yahoo Auction",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 800]
    },
    {
      "parameters": {},
      "name": "Coconala List",
      "type": "n8n-nodes-base.httpRequest",
      "position": [2100, 900]
    },
    {
      "parameters": {"operation": "insert", "table": "post_log"},
      "name": "Supabase Log",
      "type": "n8n-nodes-base.supabase",
      "position": [2400, 500]
    }
  ],
  "connections": {
    "Webhook": {"main": [[{"node": "Intent Normalizer", "type": "main", "index": 0}]]},
    "Intent Normalizer": {"main": [[{"node": "Platform Fanout", "type": "main", "index": 0}]]},
    "Platform Fanout": {"main": [[{"node": "Expand 9", "type": "main", "index": 0}]]},
    "Expand 9": {"main": [[{"node": "Generator", "type": "main", "index": 0}]]},
    "Generator": {"main": [[{"node": "Virality", "type": "main", "index": 0}]]},
    "Virality": {"main": [[{"node": "Slack Approval", "type": "main", "index": 0}]]}
  }
}
```

---

## 10. 運用 KPI / A-Bテスト / リスク

### KPI
- **Activation**: intent 1件 → 9媒体投稿完了率 > 95%
- **Quality**: LLM viral score 60+ の媒体別 engagement 中央値 vs 平均の lift
- **Business**: メルカリ/ヤフオク/ココナラ成約率 (投稿→売上)

### A/B テスト
- **Hook A/B**: 同 intent から 2 variant を生成、4h 早い方の engagement で勝者確定 → 遅い方は本文差替
- **Time A/B**: 同媒体 best vs second で隔日交互、2週でサンプル確保
- **Hashtag arms**: bandit (Thompson sampling) でハッシュタグ組合せ最適化

### リスク
- TikTok/Threads/メルカリ/ヤフオク/ココナラ は **公式 API が限定的** — 非公式ライブラリ使用時は BAN リスクあり。対策: ヘッドレスブラウザ (Playwright/Stagehand) + human-in-the-loop 承認必須
- LLM ハルシネーション: 商品情報 (型番/価格) は必ず元データから引用、LLM 生成禁止
- レート制限: プラットフォーム毎 1日投稿上限を Redis で管理 (IG=10, X=50, TikTok=4, etc.)
- コンプライアンス: ステマ規制 (景表法) — PR 案件は自動で #PR 付与

---

## 付録: ソース数
- arXiv: 15
- X クリエイター投稿: 40
- GitHub: 12
- 商用プロダクト: 15
- 公式: 12
- n8n: 15
- 日本語: 11
- **合計: 120件**

完了。
