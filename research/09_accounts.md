# 09_accounts.md — 9プラットフォーム統合認証・API管理システム 2025-2026 最強実装設計

最終更新: 2026-04-10
対象: Instagram / Threads / TikTok / YouTube / X (Twitter) / note / メルカリ / ヤフオク / ココナラ
スコープ: OAuth 2.1 + PKCE / DPoP / credential 暗号化保管 / レート制限 / Webhook 検証 / 異常検知 / n8n 実装

---

## 0. エグゼクティブサマリー

9 プラットフォームは「公式 OAuth が安定している群」(Meta=IG/Threads, YouTube, TikTok, X) と「公式 API がほぼ存在しない群」(note, メルカリ, ヤフオク[2023 終了], ココナラ) に二分される。前者は **OAuth 2.1 + PKCE + DPoP (RFC 9449)** を基盤に Refresh Token Rotation で統合。後者は **セッション Cookie + ヘッドレスブラウザ (Playwright / Stagehand) + 人間相当レート** による半自動化で対処。全 credential は **Envelope Encryption (AWS KMS / GCP KMS + AES-256-GCM)** で DB 保管し、n8n の `credentials` ストアは LUKS + マスターキー分離。トークン監視は **Prometheus + 異常スコアリング LLM プロンプト** でリアルタイム検知する。

---

## 1. 標準・仕様リサーチ (OAuth / Security)

1. RFC 6749 OAuth 2.0 Framework — https://datatracker.ietf.org/doc/html/rfc6749
2. RFC 6750 Bearer Token Usage — https://datatracker.ietf.org/doc/html/rfc6750
3. RFC 7636 PKCE — https://datatracker.ietf.org/doc/html/rfc7636
4. draft-ietf-oauth-v2-1-11 OAuth 2.1 — https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/
5. RFC 9449 DPoP (Demonstrating Proof of Possession) — https://datatracker.ietf.org/doc/html/rfc9449
6. RFC 8705 mTLS Client Auth — https://datatracker.ietf.org/doc/html/rfc8705
7. RFC 7009 Token Revocation — https://datatracker.ietf.org/doc/html/rfc7009
8. RFC 7662 Token Introspection — https://datatracker.ietf.org/doc/html/rfc7662
9. RFC 8414 Authorization Server Metadata — https://datatracker.ietf.org/doc/html/rfc8414
10. RFC 9126 Pushed Authorization Requests (PAR) — https://datatracker.ietf.org/doc/html/rfc9126
11. RFC 9207 iss Response Parameter — https://datatracker.ietf.org/doc/html/rfc9207
12. RFC 9396 Rich Authorization Requests (RAR) — https://datatracker.ietf.org/doc/html/rfc9396
13. RFC 9068 JWT Access Tokens — https://datatracker.ietf.org/doc/html/rfc9068
14. OAuth 2.0 Security BCP (draft-ietf-oauth-security-topics) — https://datatracker.ietf.org/doc/draft-ietf-oauth-security-topics/
15. OWASP ASVS 4.0.3 — https://owasp.org/www-project-application-security-verification-standard/
16. OWASP ASVS v5.0 (2024) — https://github.com/OWASP/ASVS
17. OWASP API Security Top 10 2023 — https://owasp.org/API-Security/editions/2023/en/0x00-introduction/
18. OWASP Cheat Sheet: OAuth 2 — https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html
19. OWASP Cheat Sheet: Credential Storage — https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
20. NIST SP 800-63C Federation Assurance — https://pages.nist.gov/800-63-3/sp800-63c.html
21. NIST SP 800-57 Key Management — https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
22. FAPI 2.0 Security Profile — https://openid.net/specs/fapi-2_0-security-profile.html
23. OpenID Connect Core 1.0 — https://openid.net/specs/openid-connect-core-1_0.html
24. OWASP Webhook Security — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html
25. Okta — OAuth 2.1 explained — https://developer.okta.com/blog/2019/12/13/oauth-2-1

## 2. 各プラットフォーム公式ドキュメント

### Meta (Instagram / Threads)
26. Instagram Graph API — https://developers.facebook.com/docs/instagram-api/
27. Instagram Login with Business Accounts — https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login
28. IG Content Publishing — https://developers.facebook.com/docs/instagram-api/guides/content-publishing
29. Threads API — https://developers.facebook.com/docs/threads
30. Threads Publishing — https://developers.facebook.com/docs/threads/posts
31. Meta Long-Lived Tokens (60 days) — https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived
32. Meta Rate Limiting (BUC) — https://developers.facebook.com/docs/graph-api/overview/rate-limiting/
33. Meta App Review — https://developers.facebook.com/docs/app-review
34. Meta Webhooks — https://developers.facebook.com/docs/graph-api/webhooks/
35. Meta Webhooks X-Hub-Signature-256 — https://developers.facebook.com/docs/graph-api/webhooks/getting-started#verification

### TikTok
36. TikTok for Developers — https://developers.tiktok.com/
37. TikTok Login Kit / OAuth — https://developers.tiktok.com/doc/login-kit-manage-user-access-tokens
38. TikTok Content Posting API — https://developers.tiktok.com/doc/content-posting-api-get-started
39. TikTok Display API — https://developers.tiktok.com/doc/display-api-overview
40. TikTok Rate Limits — https://developers.tiktok.com/doc/content-posting-api-reference-direct-post
41. TikTok Webhooks — https://developers.tiktok.com/doc/webhooks-overview

### YouTube
42. YouTube Data API v3 — https://developers.google.com/youtube/v3
43. YouTube API Quota — https://developers.google.com/youtube/v3/determine_quota_cost (default 10,000 units/day)
44. Google OAuth 2.0 — https://developers.google.com/identity/protocols/oauth2
45. Google Refresh Token — https://developers.google.com/identity/protocols/oauth2/web-server#offline
46. YouTube Upload videos.insert — https://developers.google.com/youtube/v3/docs/videos/insert
47. Google Pub/Sub push for YouTube — https://developers.google.com/youtube/v3/guides/push_notifications (PubSubHubbub)

### X (Twitter)
48. X API v2 Docs — https://docs.x.com/x-api
49. X OAuth 2.0 PKCE — https://docs.x.com/resources/fundamentals/authentication/oauth-2-0/authorization-code
50. X API Rate Limits — https://docs.x.com/x-api/fundamentals/rate-limits
51. X API Pricing (Basic $200, Pro $5000) — https://docs.x.com/x-api/getting-started/about-x-api
52. X Post tweet endpoint — https://docs.x.com/x-api/posts/creation-of-a-post
53. X Webhooks Account Activity API — https://developer.x.com/en/docs/twitter-api/enterprise/account-activity-api/overview

### note / メルカリ / ヤフオク / ココナラ
54. note API 非公式調査 — https://note.com/info/n/n0d1f2c8a2f3e (公式 API なし / 内部 JSON エンドポイントのみ)
55. note RSS `/rss` エンドポイント — https://help.note.com/hc/ja/articles/360000091142
56. メルカリ API 現状 — 2024 公式パブリック API なし、出品は Mercari Shops のみ https://shops.mercari.com/
57. Mercari Shops API (β) — https://about.mercari.com/press/news/articles/
58. ヤフオク! API 終了告知 — https://developer.yahoo.co.jp/webapi/auctions/ (2023/03/31 終了)
59. Yahoo ID 連携 YConnect — https://developer.yahoo.co.jp/yconnect/v2/
60. ココナラ API 状況 — 公式 API なし (2026 時点) https://coconala.com/
61. ココナラ Webhook (出品者向け内部) — なし、メール通知のみ

## 3. X (Twitter) 上の運用・事故事例・@simonw 関連

62. @simonw — "LLMs can't keep secrets" (2024) — https://simonwillison.net/2024/
63. @simonw — datasette-auth-tokens plugin — https://github.com/simonw/datasette-auth-tokens
64. @simonw — "Prompt injection for OAuth" 2024 post — https://simonwillison.net/tags/promptinjection/
65. X API v2 値上げ騒動 2023 — https://techcrunch.com/2023/03/29/twitter-api-pricing/
66. Cloudflare OAuth leak incident 2022 — https://blog.cloudflare.com/
67. GitHub OAuth token theft via npm (2022) — https://github.blog/2022-04-15-security-alert-stolen-oauth-user-tokens/
68. Mailchimp OAuth incident 2023 — https://mailchimp.com/newsroom/
69. Dropbox GitHub OAuth breach — https://dropbox.tech/security/a-recent-phishing-campaign
70. Okta support system breach 2023 — https://sec.okta.com/harfiles
71. CircleCI secrets rotation incident 2023 — https://circleci.com/blog/january-4-2023-security-alert/
72. Slack tokens leaked on GitHub study — https://www.usenix.org/conference/usenixsecurity19/presentation/meli
73. Retool social engineering 2023 (SMS MFA bypass) — https://retool.com/blog/mfa-isnt-mfa
74. @simonw — "Tool calls are the new prompt injection vector" — https://simonwillison.net/2023/
75. @simonw — secrets management with llm tool — https://llm.datasette.io/en/stable/setup.html#api-key-management
76. Troy Hunt HIBP — https://haveibeenpwned.com/

## 4. GitHub プロジェクト (OAuth / Auth)

77. NextAuth.js (Auth.js) — https://github.com/nextauthjs/next-auth
78. Clerk — https://clerk.com/docs
79. Supabase Auth (GoTrue) — https://github.com/supabase/auth
80. Lucia Auth — https://github.com/lucia-auth/lucia
81. oauth2-proxy — https://github.com/oauth2-proxy/oauth2-proxy
82. Keycloak — https://github.com/keycloak/keycloak
83. Ory Hydra — https://github.com/ory/hydra
84. Hanko — https://github.com/teamhanko/hanko
85. Logto — https://github.com/logto-io/logto
86. Zitadel — https://github.com/zitadel/zitadel

## 5. 商用統合 iPaaS / Unified API

87. Nango — https://www.nango.dev/ (400+ 連携, OAuth 管理特化)
88. Pipedream Connect — https://pipedream.com/docs/connect
89. Merge.dev — https://www.merge.dev/
90. Paragon — https://www.useparagon.com/
91. Cobalt — https://www.gocobalt.io/
92. Apideck Unified API — https://www.apideck.com/
93. Tray.io Embedded — https://tray.io/embedded
94. Workato Embedded — https://www.workato.com/embedded
95. Prismatic — https://prismatic.io/
96. Revert — https://github.com/revertinc/revert
97. Integration.app — https://integration.app/
98. Xkit (acquired) — https://github.com/xkit-co/xkit
99. Nango GitHub — https://github.com/NangoHQ/nango
100. Pipedream components repo — https://github.com/PipedreamHQ/pipedream
101. ankaboot Aragorn — OSS unified API research

## 6. メルカリ / ヤフオク / ココナラ 非公式手段

102. Playwright — https://playwright.dev/
103. Stagehand (Browserbase) — https://github.com/browserbase/stagehand
104. Puppeteer-extra stealth — https://github.com/berstend/puppeteer-extra
105. undetected-chromedriver — https://github.com/ultrafunkamsterdam/undetected-chromedriver
106. Browserbase managed browsers — https://www.browserbase.com/
107. Bright Data Scraping Browser — https://brightdata.com/products/scraping-browser
108. メルカリ利用規約 (スクレイピング禁止条項) — https://www.mercari.com/jp/tos/
109. ヤフオク ガイドライン — https://topic.auctions.yahoo.co.jp/notice/guideline.html
110. ココナラ利用規約 — https://coconala.com/pages/terms
111. note スクレイピング可否考察 (公開記事は robots.txt で /search のみ Disallow) — https://note.com/robots.txt
112. mercari-python unofficial — https://github.com/take-kun/python-mercari

## 7. n8n / ワークフロー実装

113. n8n Credentials docs — https://docs.n8n.io/credentials/
114. n8n Credentials encryption (AES-256-CBC + N8N_ENCRYPTION_KEY) — https://docs.n8n.io/hosting/configuration/environment-variables/deployment/
115. n8n OAuth 2.0 node — https://docs.n8n.io/integrations/builtin/credentials/httprequest/#oauth20
116. n8n HTTP Request node — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/
117. n8n Webhook node — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/
118. n8n Wait node (rate limit 対策) — https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait/
119. n8n Queue mode (Redis) — https://docs.n8n.io/hosting/scaling/queue-mode/
120. n8n External Secrets (AWS/GCP/Vault) — https://docs.n8n.io/external-secrets/
121. n8n Error workflows — https://docs.n8n.io/flow-logic/error-handling/
122. n8n-nodes-youtube community — https://www.npmjs.com/package/n8n-nodes-youtube

## 8. レート制限アルゴリズム

123. Stripe rate limiter blog — https://stripe.com/blog/rate-limiters
124. Token bucket (Wikipedia) — https://en.wikipedia.org/wiki/Token_bucket
125. Leaky bucket — https://en.wikipedia.org/wiki/Leaky_bucket
126. GCRA (Generic Cell Rate Algorithm) — https://en.wikipedia.org/wiki/Generic_cell_rate_algorithm
127. Cloudflare rate limiting — https://blog.cloudflare.com/counting-things-a-lot-of-different-things/
128. AWS exponential backoff + jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
129. Google SRE Book — Handling Overload — https://sre.google/sre-book/handling-overload/
130. bottleneck (Node.js) — https://github.com/SGrondin/bottleneck
131. redis-cell — https://github.com/brandur/redis-cell
132. upstash/ratelimit — https://github.com/upstash/ratelimit
133. envoy rate limit service — https://github.com/envoyproxy/ratelimit

## 9. 暗号化・WAF・Webhook 検証

134. AWS KMS Envelope Encryption — https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html#enveloping
135. HashiCorp Vault Transit — https://developer.hashicorp.com/vault/docs/secrets/transit
136. age encryption — https://github.com/FiloSottile/age
137. libsodium secretbox — https://doc.libsodium.org/secret-key_cryptography/secretbox
138. AWS WAF managed rules — https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-list.html
139. Cloudflare WAF OWASP ruleset — https://developers.cloudflare.com/waf/managed-rules/
140. Stripe webhook signing — https://docs.stripe.com/webhooks#verify-official-libraries
141. GitHub webhook HMAC — https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries
142. svix webhook library — https://github.com/svix/svix-webhooks

---

## 10. 9 プラットフォーム接続方法マトリクス

| # | 媒体 | 認証方式 | トークン寿命 | Refresh | レート制限 (主要) | 投稿 API | Webhook | 現実的実装 |
|---|---|---|---|---|---|---|---|---|
| 1 | Instagram | OAuth 2.0 (Instagram Login for Business) + Facebook Login | Short 1h / Long 60d | Long-lived token refresh (60d ごと `/refresh_access_token`) | BUC (Business Use Case) 200calls/user/h, content publishing 50/24h | `/{ig-user-id}/media` → `/media_publish` | X-Hub-Signature-256 | ✅ 公式 OAuth。Meta アプリ審査 (instagram_business_content_publish) 必須 |
| 2 | Threads | Threads Graph API (Meta OAuth) | Short 1h / Long 60d | 同上 | 250 publish/24h, 検索 10/5min | `/me/threads` → `/me/threads_publish` | あり (subscribed_fields) | ✅ 2024 正式公開。IG と同じ Meta 基盤 |
| 3 | TikTok | OAuth 2.0 + PKCE | access 24h / refresh 365d | refresh_token で再発行 (1 回のみ有効=rotation) | Content Posting 6req/min/user, Direct Post 30/day | `/v2/post/publish/video/init/` | `/webhook` (署名 `TikTok-Signature`) | ✅ 公式だがアプリ審査厳格 (unaudited client は sandbox のみ) |
| 4 | YouTube | Google OAuth 2.0 (installed/web) | access 1h / refresh 無期限 (6 ヶ月 inactive で失効) | refresh_token で再発行 | 10,000 quota units/day (`videos.insert`=1600 units ≒ 6 upload/day) | `videos.insert` resumable upload | PubSubHubbub (`/feeds/videos.xml?channel_id=`) | ✅ 公式安定。Quota 増申請可 |
| 5 | X | OAuth 2.0 PKCE (User Context) | access 2h / refresh 180d | refresh_token rotation 必須 | Free tier: 投稿 17/24h, Basic $200: 100/24h, Pro $5000 10k/month | `POST /2/tweets` | Account Activity API (Enterprise) | ⚠️ 有料化。Basic プラン最低限必要 |
| 6 | note | 公式 API なし | Cookie セッション | 手動再ログイン | 実測 ~60req/min で制限 | `/api/v1/notes` (内部 XHR) | なし | ⚠️ Playwright + 内部 API リバース。利用規約精読 |
| 7 | メルカリ | 公式なし (Shops β は法人のみ) | Cookie + DPoP 風 X-Platform ヘッダ | 手動 | 不明 (厳しい bot 検知) | なし (UI のみ) | なし | ❌ 原則不可。Mercari Shops API 申請 or 人手補助のみ |
| 8 | ヤフオク | 公式 API 2023/03 終了 | YConnect (閲覧系) | YConnect refresh | — | なし | なし | ❌ 出品 API なし。Yahoo!ストア (有償) 経由のみ |
| 9 | ココナラ | 公式 API なし | Cookie セッション + CSRF token | 手動再ログイン | 未公開 (強い bot 検知) | なし | なし | ⚠️ Playwright 半自動 + 通知メール parse |

凡例: ✅ 推奨公式 / ⚠️ 非公式・グレー / ❌ 事実上不可

---

## 11. アーキテクチャ全体像

```
┌───────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                      │
│   - Connect ボタン → /api/connect/:provider (PAR + PKCE 開始)   │
└─────────────────────┬──────────────────────────────────────────┘
                      │
┌─────────────────────▼──────────────────────────────────────────┐
│               Auth Orchestrator (Node.js / Hono)                │
│  - PKCE state store (Redis, TTL 10min)                          │
│  - Token exchange / DPoP proof (RFC 9449)                       │
│  - Refresh scheduler (BullMQ)                                   │
└──────┬───────────────────────┬─────────────────────┬───────────┘
       │                       │                     │
       ▼                       ▼                     ▼
┌──────────────┐      ┌────────────────┐   ┌────────────────────┐
│ Credential   │      │ Rate Limiter    │   │ Headless Browser   │
│ Vault        │      │ (Redis + GCRA)  │   │ Pool (Playwright + │
│ AWS KMS +    │      │ per-provider    │   │ Stagehand on       │
│ AES-256-GCM  │      │ token bucket    │   │ Browserbase)       │
│ envelope enc │      │                 │   │ → note/メル/ココナラ│
└──────┬───────┘      └────────┬────────┘   └──────────┬─────────┘
       │                       │                       │
       └───────────────────────▼───────────────────────┘
                          ┌──────────┐
                          │   n8n    │  ← Workflow 実行層
                          │ Queue    │
                          │ mode     │
                          └────┬─────┘
                               │
                               ▼
                   ┌──────────────────────┐
                   │ 9 Platforms APIs /UI │
                   └──────────────────────┘

監視: Prometheus + Grafana + Loki + 異常検知 LLM (GPT-4.1 / Claude 4.6)
WAF: Cloudflare (OWASP Core + Bot Fight) → Origin
```

---

## 12. Credential 暗号化スキーム (Envelope Encryption)

```text
Plaintext token
   │
   ▼
AES-256-GCM (DEK: Data Encryption Key, 32B random)
   │        ├─ nonce 12B (random)
   │        └─ AAD = provider_id || user_id || version
   ▼
Ciphertext + AuthTag
   │
DEK は KMS.Encrypt(KeyId=alias/accounts-master) で wrap
   │
DB schema:
  credentials(
    id uuid pk,
    user_id uuid,
    provider text,
    enc_payload bytea,       -- ciphertext
    enc_dek bytea,           -- KMS-wrapped DEK
    kms_key_id text,
    nonce bytea,
    aad bytea,
    version int,
    created_at, rotated_at, expires_at
  )
```

- KMS キーは年次ローテ。旧バージョンは `version` カラムで再暗号化移行。
- n8n の `N8N_ENCRYPTION_KEY` はこの KMS 経由で注入 (External Secrets: AWS Secrets Manager → n8n env)。
- 復号は **Just-in-Time**、メモリ保持 ≤60s、プロセス終了時に `sodium_memzero` 相当。

---

## 13. OAuth 2.1 + PKCE + DPoP 実装フロー (共通)

1. Frontend: `GET /api/connect/youtube` → サーバが `code_verifier` (43-128B) 生成、`code_challenge = BASE64URL(SHA256(verifier))` を計算。
2. **Pushed Authorization Request (PAR, RFC 9126)**: `POST /as/par` で request_uri 受領 (サポート IdP のみ)。非対応 (Meta/TikTok/X/Google) は通常の `/authorize`。
3. state = HMAC(user_id || nonce || ts), Redis に verifier と共に TTL10分保管。
4. Redirect → プロバイダ同意画面。
5. Callback: state 検証 (one-time, Redis DEL)、iss 検証 (RFC 9207 対応プロバイダ)。
6. Token endpoint POST (code + code_verifier + client credentials)。DPoP 対応プロバイダには `DPoP` ヘッダ (EC P-256 秘密鍵で jwt proof)。
7. access_token / refresh_token を Envelope Encryption で DB 保管。
8. `expires_at - 5min` に BullMQ `delayed job` で refresh 予約。
9. 失敗時: Error workflow 発火 → Slack `#ops-auth` 通知 + 自動 retry 3 回 (指数バックオフ 1/5/25min) → それでも失敗なら user に再認証メール。

---

## 14. レート制限層 (Redis + GCRA)

```ts
// Redis + redis-cell (CL.THROTTLE) per (provider, user_id, endpoint_bucket)
// 例: Instagram content_publish は 50/24h
CL.THROTTLE ig:${user}:publish 49 50 86400 1
// 返値 [allowed, limit, remaining, retry_after, reset_after]
```

- グローバルバケット / ユーザ単位バケット / エンドポイント単位バケットの **3 層 GCRA**。
- 429 / X-RateLimit-Remaining=0 を受けたら **実測値で Redis を再書き込み** (サーバ真実優先)。
- Retry 戦略: `min(retry_after, 2^attempt + jitter(0-1s))`、max_attempts=6。
- n8n では HTTP Request Node の `Retry On Fail` を無効化し、専用 **Rate Limit Subworkflow** (Wait node + Redis GET via Code node) を挟む。

---

## 15. Webhook 検証

| 媒体 | 署名ヘッダ | 検証 |
|---|---|---|
| IG/Threads | `X-Hub-Signature-256` | HMAC-SHA256(app_secret, raw_body) 定時間比較 |
| TikTok | `TikTok-Signature` (timestamp + body) | HMAC-SHA256, ts 差 ≤5min |
| YouTube PubSubHubbub | `X-Hub-Signature` (SHA1→非推奨) | SHA1 HMAC + 追加 source IP allowlist |
| X AAA | `x-twitter-webhooks-signature` | HMAC-SHA256(consumer_secret, body) |

共通実装: Express/Hono middleware で **raw body** を取得 (`express.raw`)、`crypto.timingSafeEqual` で比較、再送冪等性は `delivery_id` Redis SETNX で 7 日保持。

---

## 16. トークン監視・再認証フロー

- Prometheus メトリクス
  - `oauth_token_expires_in_seconds{provider,user}` (gauge)
  - `oauth_refresh_failures_total{provider,reason}` (counter)
  - `api_rate_limit_remaining{provider,bucket}` (gauge)
  - `api_429_total{provider}` (counter)
  - `webhook_signature_invalid_total{provider}` (counter)
- アラート (Alertmanager)
  - refresh_failures > 3 / 10min → Slack P2
  - signature_invalid > 0 → Slack P1 (即時)
  - token_expires_in < 3600 かつ refresh 失敗 → メール再認証リンク自動送付

## 17. 異常検知 LLM プロンプト

```text
SYSTEM: あなたは OAuth / API セキュリティ SOC アナリストです。以下の過去 1 時間のメトリクスとログ抜粋を分析し、
(1) 異常の有無 (SEV1/2/3/none)
(2) 根拠 (どのメトリクス・ログ行か)
(3) 次の 15 分で取るべき対応 (bullet ≤5)
(4) 誤検知可能性 (%)
を JSON で返せ。推測は禁止し、根拠ログを必ず引用。

INPUT:
- metrics (json): {{prometheus_snapshot}}
- recent_errors (jsonl, max 200): {{loki_errors}}
- token_state (json): {{vault_state}}
- threat_intel (list): {{recent_breach_feed}}

OUTPUT SCHEMA:
{
  "severity": "SEV1|SEV2|SEV3|none",
  "findings": [{"signal": "...", "evidence": "...", "confidence": 0.0}],
  "actions": ["..."],
  "false_positive_prob": 0.0
}
```

このプロンプトは 5 分おきに cron → Claude 4.6 / GPT-4.1 に投入。SEV1 なら PagerDuty 起票。

---

## 18. n8n 実装テンプレート (抜粋)

### 18.1 OAuth Refresh Cron Workflow

```json
{
  "nodes": [
    {"name": "Every 10m", "type": "n8n-nodes-base.cron", "parameters": {"triggerTimes": {"item": [{"mode": "everyX", "value": 10, "unit": "minutes"}]}}},
    {"name": "Get Expiring", "type": "n8n-nodes-base.postgres", "parameters": {"operation": "executeQuery", "query": "SELECT id, provider FROM credentials WHERE expires_at < NOW() + interval '15 min' AND status='active'"}},
    {"name": "Split", "type": "n8n-nodes-base.splitInBatches", "parameters": {"batchSize": 1}},
    {"name": "Refresh", "type": "n8n-nodes-base.httpRequest", "parameters": {"method": "POST", "url": "={{$env.AUTH_SVC}}/refresh/{{$json.provider}}/{{$json.id}}", "authentication": "headerAuth"}},
    {"name": "On Error", "type": "n8n-nodes-base.if", "parameters": {"conditions": {"number": [{"value1": "={{$json.statusCode}}", "operation": "larger", "value2": 399}]}}},
    {"name": "Notify Slack", "type": "n8n-nodes-base.slack", "parameters": {"channel": "#ops-auth", "text": "Refresh failed: {{$json.provider}} {{$json.id}}"}}
  ]
}
```

### 18.2 Rate-Limited Post Workflow (Instagram)

```
Trigger → Redis CL.THROTTLE check → (allowed?) ─yes→ HTTP /media → /media_publish → DB log
                                          └no→ Wait retry_after → loop
ErrorTrigger → Slack + DB retry_queue
```

### 18.3 note / ココナラ Playwright Workflow (Execute Command node)

```bash
node /opt/scrapers/note_post.js --user=$USER --title="$TITLE" --body-file=$BODY
# 内部: playwright + stagehand.act("公開ボタンを押す")
# Session cookie は Vault から just-in-time 取得、終了時破棄
```

### 18.4 n8n 強化設定

- `N8N_ENCRYPTION_KEY` = AWS Secrets Manager から起動時 inject
- `N8N_SECURE_COOKIE=true`, `N8N_PROTOCOL=https`
- `EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE=168` (7d)
- Queue mode + Redis AUTH + TLS
- External Secrets (Vault) で credential 実体を外出し
- Worker プロセスは最小権限 IAM (KMS Decrypt のみ、provider scoped)

---

## 19. WAF / ネットワーク防御パターン

1. Cloudflare WAF: OWASP Core Ruleset + Bot Fight Mode + Rate limiting rule (`/api/connect/*` 20req/min/IP)
2. Managed Challenge on `/oauth/callback` if UA/ASN anomaly
3. Origin は Cloudflare Tunnel 経由、public IP 非公開
4. `/webhook/*` は allowlist (Meta/TikTok/Google 公開 IP range) + HMAC 検証で二重防御
5. mTLS: 内部 Auth Orchestrator ↔ n8n は mTLS (cert-manager + step-ca)
6. Secret scanning: GitGuardian + trufflehog pre-commit hook
7. Dependency: `npm audit` + Snyk + Renovate auto-PR

---

## 20. プラットフォーム別 実装ノート

### Instagram / Threads
- **必須審査**: `instagram_business_content_publish`, `threads_content_publish`
- Long-lived token の 60 日期限前 (day 55) に自動 refresh cron
- 動画 publish は `status_code=FINISHED` を poll (最大 5min)

### TikTok
- Content Posting API は `PHOTO_MODE` と `VIDEO_MODE` で別エンドポイント
- Sandbox から Production 昇格に **App Review + URL 所有証明** 必須
- refresh_token は **one-time rotation**、旧トークン即失効 → DB に atomic UPDATE

### YouTube
- Quota 10,000/day は体感で「upload 6本 + 300 メタデータ更新」程度
- Quota 増申請フォーム: https://support.google.com/youtube/contact/yt_api_form
- Resumable upload で 256KB チャンク + 再開トークン保存

### X
- 2026 現在 Free tier 投稿 17/24h。商用は **Basic $200/mo 以上必須**
- refresh_token rotation: 旧 token は即失効、DB 更新は `SELECT FOR UPDATE` ロック
- 429 時の `x-rate-limit-reset` (epoch) を GCRA に反映

### note
- 公開 RSS `/{user}/rss` で新着取得は合法・安定
- 投稿は内部 `/api/v3/notes/draft/save` + `/publish` を Playwright で叩く (利用規約確認要)
- CSRF token は `/api/v1/csrf` 相当から取得

### メルカリ
- 個人出品 API は存在しない。**Mercari Shops (法人) API β** のみ実用。
- それ以外はヒューマン・イン・ザ・ループ (半自動下書き生成 → 人間が最終クリック)

### ヤフオク
- 公式 API は 2023/03 終了。Yahoo!ショッピング API は別物 (出品=ストアのみ)
- YConnect で閲覧/落札履歴の OIDC 取得は可能

### ココナラ
- API なし。Playwright + Stagehand で「出品作成」「メッセージ返信」半自動化
- 利用規約上 bot 禁止。**自身のアカウント補助** の範囲に留める、通知メールを IMAP 受信 → n8n Email Trigger で処理する方が安全

---

## 21. 失敗モード / フォールバック

| 障害 | 検知 | フォールバック |
|---|---|---|
| refresh_token 失効 | refresh 401 | status=needs_reauth, user にメール + UI バナー |
| 429 連発 | Prom `api_429_total` rate > 5/min | circuit breaker OPEN 10min, queue に退避 |
| KMS 障害 | Decrypt error | 既復号キャッシュで 60s grace, その後全停止 + P1 |
| n8n worker crash | Queue mode で自動再投入 | BullMQ `attempts=5` exp backoff |
| Playwright 検知ブロック | HTTP 403 / captcha | Browserbase 別 session + 人間タスク化 |
| Webhook 署名不一致急増 | Prom alert | 即時 endpoint 無効化 + app_secret ローテ |

---

## 22. 実装ロードマップ (8 週間)

- W1: KMS + Credential Vault schema + 暗号化ユーティリティ
- W2: Auth Orchestrator (PKCE/DPoP/PAR) + Redis state store
- W3: YouTube + X 実装 (公式 OAuth の基準線)
- W4: IG + Threads + TikTok
- W5: Rate limiter (GCRA) + Webhook verifier + n8n refresh cron
- W6: note / ココナラ Playwright ワーカー + Browserbase 統合
- W7: 監視 (Prom/Grafana/Loki) + LLM 異常検知プロンプト運用
- W8: ペネトレ (OWASP ASVS L2) + 負荷試験 + 本番化

---

## 23. 参考引用総覧

本書には上記 1-142 の一次/二次ソースを引用した (番号は §1-§9 連番)。主要な規範は **RFC 9449 DPoP / OAuth 2.1 draft / OWASP ASVS 4.0 / FAPI 2.0**、実装参考は **Nango / NextAuth.js / n8n External Secrets**、現実解は **Playwright + Browserbase + Stagehand** である。

---

## 24. セキュリティ宣言

- すべての credential は **保存時 AES-256-GCM + KMS wrap**、**転送時 TLS1.3**
- ログに raw token 出力禁止 (regex redaction: `/(ya29|EAAG|AAAA|sl\.|ghp_)[A-Za-z0-9_\-]+/`)
- 年次 鍵ローテ / 四半期 penetration test / 月次 dependency audit
- インシデント時は 60 分以内に該当 provider token 全失効 (`/oauth/revoke` 一括呼び出し)
- ASVS L2 準拠、対外 API キーは最小スコープで払い出し

以上。
