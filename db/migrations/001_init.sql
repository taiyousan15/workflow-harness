-- ワークフローシステムハーネス 初期スキーマ
-- Supabase Postgres + pgvector

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ============================================
-- X (Twitter) 収集データ
-- ============================================
CREATE TABLE IF NOT EXISTS tweets (
  id              BIGINT PRIMARY KEY,
  author_handle   TEXT NOT NULL,
  author_name     TEXT,
  text            TEXT NOT NULL,
  lang            TEXT DEFAULT 'ja',
  like_count      INT DEFAULT 0,
  retweet_count   INT DEFAULT 0,
  reply_count     INT DEFAULT 0,
  view_count      INT DEFAULT 0,
  url             TEXT,
  created_at      TIMESTAMPTZ NOT NULL,
  fetched_at      TIMESTAMPTZ DEFAULT NOW(),
  embedding       vector(1536),
  trend_score     REAL,
  matched_keyword TEXT
);
CREATE INDEX IF NOT EXISTS idx_tweets_created ON tweets(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_tweets_score ON tweets(trend_score DESC NULLS LAST);
CREATE INDEX IF NOT EXISTS idx_tweets_text_trgm ON tweets USING gin(text gin_trgm_ops);

-- ============================================
-- トピック (1日分集約)
-- ============================================
CREATE TABLE IF NOT EXISTS topics (
  id          SERIAL PRIMARY KEY,
  date        DATE NOT NULL,
  title_ja    TEXT NOT NULL,
  summary_ja  TEXT,
  keywords    TEXT[],
  tweet_ids   BIGINT[],
  score       REAL,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_topics_date ON topics(date DESC, score DESC);

-- ============================================
-- 生成ワークフロー (13本 + 継続生成分)
-- ============================================
CREATE TABLE IF NOT EXISTS workflows (
  id              SERIAL PRIMARY KEY,
  target_id       TEXT NOT NULL,          -- A1, A2, B1... or auto-generated
  category        TEXT NOT NULL,
  title_ja        TEXT NOT NULL,
  description_ja  TEXT,
  source_templates JSONB,                 -- 合成元テンプレのメタ
  n8n_json        JSONB NOT NULL,         -- 生成されたn8nワークフロー
  github_refs     JSONB,                  -- 参考GitHubリポ
  validation      JSONB,                  -- dry-run結果
  status          TEXT DEFAULT 'draft',   -- draft | validated | published | failed
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  published_at    TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_workflows_target ON workflows(target_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_workflows_status ON workflows(status);

-- ============================================
-- 生成動画
-- ============================================
CREATE TABLE IF NOT EXISTS videos (
  id           SERIAL PRIMARY KEY,
  workflow_id  INT REFERENCES workflows(id),
  topic_id     INT REFERENCES topics(id),
  title_ja     TEXT NOT NULL,
  script_ja    TEXT,
  caption_ja   TEXT,
  hashtags     TEXT[],
  duration_sec INT,
  file_path    TEXT,
  thumbnail    TEXT,
  tts_provider TEXT,                       -- voicevox | elevenlabs
  status       TEXT DEFAULT 'rendering',   -- rendering | done | failed
  created_at   TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- SNS投稿履歴
-- ============================================
CREATE TABLE IF NOT EXISTS sns_posts (
  id           SERIAL PRIMARY KEY,
  video_id     INT REFERENCES videos(id),
  platform     TEXT NOT NULL,              -- instagram | tiktok | youtube_shorts
  external_id  TEXT,
  url          TEXT,
  posted_at    TIMESTAMPTZ,
  like_count   INT DEFAULT 0,
  view_count   INT DEFAULT 0,
  comment_count INT DEFAULT 0,
  last_metrics_at TIMESTAMPTZ,
  status       TEXT DEFAULT 'scheduled'
);

-- ============================================
-- 価格監視 (E1用)
-- ============================================
CREATE TABLE IF NOT EXISTS price_watch (
  id          SERIAL PRIMARY KEY,
  source      TEXT NOT NULL,   -- amazon | rakuten | fx_usdjpy ...
  item_key    TEXT NOT NULL,
  price       NUMERIC NOT NULL,
  currency    TEXT DEFAULT 'JPY',
  fetched_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_price_watch_item ON price_watch(source, item_key, fetched_at DESC);

-- ============================================
-- RAG用ベクトルストア (F1用)
-- ============================================
CREATE TABLE IF NOT EXISTS rag_documents (
  id         SERIAL PRIMARY KEY,
  source     TEXT,
  title_ja   TEXT,
  chunk_ja   TEXT NOT NULL,
  embedding  vector(1536),
  metadata   JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_rag_embedding ON rag_documents USING ivfflat (embedding vector_cosine_ops);
