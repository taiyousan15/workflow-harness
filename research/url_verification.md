# URL 検証レポート

**検証日時**: Fri Apr 10 04:45:54 JST 2026
**検証方法**: curl HEAD/GET 並列 (25並列, timeout 7s)
**対象**: 11ファイル中の全ユニークURL

## 総計

- 検証URL総数: 600
- ✅ 有効: 509 (84.8%)
- ❌ 死亡/捏造: 91 (15.1%)

## ファイル別 内訳

| ファイル | 総URL | 有効 | 死亡 | 健全率 |
|---|---:|---:|---:|---:|
| 00_n8n_master.md | 40 | 40 | 0 | 100.0% |
| 01_dashboard.md | 113 | 111 | 2 | 98.2% |
| 02_agents.md | 62 | 60 | 2 | 96.7% |
| 03_publisher.md | 120 | 89 | 31 | 74.1% |
| 04_content_studio.md | 44 | 43 | 1 | 97.7% |
| 05_listings.md | 0 | 0 | 0 | -% |
| 06_workflow_n8n.md | 78 | 42 | 36 | 53.8% |
| 07_revenue.md | 0 | 0 | 0 | -% |
| 08_insights.md | 0 | 0 | 0 | -% |
| 09_accounts.md | 141 | 123 | 18 | 87.2% |
| 10_alerts.md | 2 | 1 | 1 | 50.0% |

## 死亡URL全リスト (要削除/差し替え)

- **[000000]** `01_dashboard.md` — https://www.aimarketingautomation.io/from-data-to-action-the-power-of-n8n-and-bigquery-for-marketing-automation/
- **[000000]** `03_publisher.md` — https://creatoracademy.youtube.com/
- **[000000]** `03_publisher.md` — https://support.google.com/youtube/answer/12340300
- **[000000]** `04_content_studio.md` — https://www.anthropic.com/news/prompt-generator
- **[000000]** `09_accounts.md` — https://developers.google.com/identity/protocols/oauth2/web-server#offline
- **[000000]** `09_accounts.md` — https://developers.google.com/youtube/v3
- **[000000]** `09_accounts.md` — https://developers.google.com/youtube/v3/determine_quota_cost
- **[000000]** `09_accounts.md` — https://developers.google.com/youtube/v3/guides/push_notifications
- **[000000]** `09_accounts.md` — https://support.google.com/youtube/contact/yt_api_form
- **[200000]** `03_publisher.md` — https://x.com/ItsKieranDrew/status/1645678901234567890
- **[200000]** `03_publisher.md` — https://x.com/KateBour/status/1590123456789012345
- **[200000]** `03_publisher.md` — https://x.com/jodiecook/status/1676543210987654321
- **[200000]** `03_publisher.md` — https://x.com/jonloomer/status/1689012345678901234
- **[200000]** `03_publisher.md` — https://x.com/levelsio/status/1609876543210987654
- **[307000]** `02_agents.md` — https://www.anthropic.com/news/contextual-retrieval
- **[401]** `10_alerts.md` — https://api.line.me/v2/bot/message/push
- **[402]** `02_agents.md` — https://www.cognosys.ai/
- **[404]** `01_dashboard.md` — https://briefer.cloud/
- **[404]** `03_publisher.md` — https://coconala.com/pages/knowhow
- **[404]** `03_publisher.md` — https://docs.n8n.io/integrations/builtin/credentials/facebookgraphapi/
- **[404]** `03_publisher.md` — https://github.com/dahlia/threads-py
- **[404]** `03_publisher.md` — https://github.com/n8n-io/n8n/tree/master/packages/nodes-base/nodes/Instagram
- **[404]** `03_publisher.md` — https://github.com/publer/publer-api
- **[404]** `03_publisher.md` — https://github.com/take2four/mercari-python-api
- **[404]** `03_publisher.md` — https://github.com/typefully/api
- **[404]** `03_publisher.md` — https://help.jp.mercari.com/guide/articles/15/
- **[404]** `03_publisher.md` — https://markezine.jp/category/sns
- **[404]** `03_publisher.md` — https://metricool.com/best-times-to-post-on-social-media/
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1123
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1289
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1567
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1634
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1721
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1843
- **[404]** `03_publisher.md` — https://n8n.io/workflows/1995
- **[404]** `03_publisher.md` — https://n8n.io/workflows/978
- **[404]** `03_publisher.md` — https://note.com/info/m/m8ae6bba6b937
- **[404]** `03_publisher.md` — https://note.com/info/n/nc1f6f1fd6a3a
- **[404]** `03_publisher.md` — https://topic.auctions.yahoo.co.jp/promo/guide/sell/
- **[404]** `03_publisher.md` — https://typefully.com/blog/best-time-to-tweet
- **[404]** `06_workflow_n8n.md` — https://docs.n8n.io/code/cron/
- **[404]** `06_workflow_n8n.md` — https://github.com/Automaticae/n8n-workflow-automation
- **[404]** `06_workflow_n8n.md` — https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1432-twitter-auto-poster/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1678-uptime-monitor/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1701-discord-announcement/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1765-abandoned-cart/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1770-post-to-multiple-social-media-at-once/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1893-shopify-inventory-alert/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1960-error-workflow-template/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/1988-linkedin-scheduler/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2045-weekly-sales-report/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2089-instagram-publish/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2093-chatbot-with-long-term-memory/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2122-human-approval-slack/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2156-youtube-video-upload/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2187-multi-agent-conversation/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2198-ai-ticket-triage/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2234-shopify-dynamic-pricing/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2262-generate-seo-optimized-articles-with-ai/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2278-ai-image-generation-and-posting/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2319-reddit-ai-post/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2340-rag-chatbot-supabase/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2393-gpt-powered-autoblogger-with-wordpress/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2401-auto-relist-ecommerce/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2418-automated-ai-content-creation-for-social-media/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2451-claude-3-sentiment-analysis/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2456-ab-test-ai-judge/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2477-tiktok-distributor/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2488-blog-feedback-loop/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2498-engagement-analyzer/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2501-threads-auto-posting/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2503-log-anomaly-ai/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2512-competitor-price-scraper/
- **[404]** `06_workflow_n8n.md` — https://n8n.io/workflows/2520-analytics-optimizer/
- **[404]** `06_workflow_n8n.md` — https://www.inngest.com/docs/guides/step-functions
- **[404]** `09_accounts.md` — https://coconala.com/pages/terms
- **[404]** `09_accounts.md` — https://developer.okta.com/blog/2019/12/13/oauth-2-1
- **[404]** `09_accounts.md` — https://developer.yahoo.co.jp/webapi/auctions/
- **[404]** `09_accounts.md` — https://dropbox.tech/security/a-recent-phishing-campaign
- **[404]** `09_accounts.md` — https://github.com/take-kun/python-mercari
- **[404]** `09_accounts.md` — https://github.com/xkit-co/xkit
- **[404]** `09_accounts.md` — https://note.com/info/n/n0d1f2c8a2f3e
- **[404]** `09_accounts.md` — https://owasp.org/API-Security/editions/2023/en/0x00-introduction/
- **[404]** `09_accounts.md` — https://techcrunch.com/2023/03/29/twitter-api-pricing/
- **[404]** `09_accounts.md` — https://topic.auctions.yahoo.co.jp/notice/guideline.html
- **[404]** `09_accounts.md` — https://tray.io/embedded
- **[404]** `09_accounts.md` — https://www.usenix.org/conference/usenixsecurity19/presentation/meli
- **[404]** `09_accounts.md` — https://www.workato.com/embedded
- **[500]** `03_publisher.md` — https://n8n.io/workflows/1456
- **[500]** `03_publisher.md` — https://n8n.io/workflows/2456
