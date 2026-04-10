-- Genius AI OS — Database Initialization
-- 参照: research/05_listings.md, research/07_revenue.md

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Langfuse database
SELECT 'CREATE DATABASE genius_langfuse'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'genius_langfuse')\gexec

-- ============================================
-- Content & Posts
-- ============================================
CREATE TABLE IF NOT EXISTS content_drafts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    category VARCHAR(32) NOT NULL, -- article, sns_post, video_script, product_desc, sales_copy
    theme TEXT NOT NULL,
    persona VARCHAR(32),
    tone VARCHAR(32),
    formula VARCHAR(16),
    drafts JSONB NOT NULL, -- 3案の全文
    winner CHAR(1), -- A, B, C
    judge_scores JSONB,
    status VARCHAR(16) DEFAULT 'draft', -- draft, approved, published
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    draft_id UUID REFERENCES content_drafts(id),
    platform VARCHAR(16) NOT NULL, -- instagram, threads, tiktok, youtube, x, note
    content TEXT NOT NULL,
    media_urls TEXT[],
    hashtags TEXT[],
    scheduled_at TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    buzz_score INTEGER, -- 0-100
    status VARCHAR(16) DEFAULT 'draft', -- draft, scheduled, pending_approval, published, failed
    engagement JSONB, -- {impressions, likes, comments, shares, saves}
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Commerce (Listings)
-- ============================================
CREATE TABLE IF NOT EXISTS listings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform VARCHAR(16) NOT NULL, -- mercari, yahoo_auction, coconala
    external_id VARCHAR(64),
    title TEXT NOT NULL,
    description TEXT,
    price INTEGER NOT NULL,
    original_price INTEGER,
    stock INTEGER DEFAULT 1,
    views INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    purchase_rate NUMERIC(5,2),
    status VARCHAR(16) DEFAULT 'active', -- active, sold, withdrawn, bidding
    ai_suggestion JSONB, -- {type, message, expected_impact}
    images TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_history (
    id BIGSERIAL PRIMARY KEY,
    listing_id UUID REFERENCES listings(id),
    price INTEGER NOT NULL,
    reason VARCHAR(64), -- manual, ai_optimization, competitor_match
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sold_market_data (
    id BIGSERIAL PRIMARY KEY,
    platform VARCHAR(16) NOT NULL,
    category VARCHAR(64),
    keyword TEXT,
    avg_price INTEGER,
    median_price INTEGER,
    volume INTEGER,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Revenue & Analytics
-- ============================================
CREATE TABLE IF NOT EXISTS revenue (
    id BIGSERIAL PRIMARY KEY,
    platform VARCHAR(16) NOT NULL,
    date DATE NOT NULL,
    gross_revenue INTEGER DEFAULT 0,
    net_revenue INTEGER DEFAULT 0,
    transactions INTEGER DEFAULT 0,
    impressions BIGINT DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    conversions INTEGER DEFAULT 0,
    ad_spend INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (platform, date)
);

CREATE TABLE IF NOT EXISTS forecasts (
    id BIGSERIAL PRIMARY KEY,
    platform VARCHAR(16),
    metric VARCHAR(32) NOT NULL, -- revenue, impressions, followers
    forecast_date DATE NOT NULL,
    predicted_value NUMERIC(12,2),
    lower_bound NUMERIC(12,2),
    upper_bound NUMERIC(12,2),
    confidence NUMERIC(5,3),
    model VARCHAR(32), -- timegpt, chronos, prophet, ensemble
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Agents & Workflows
-- ============================================
CREATE TABLE IF NOT EXISTS agent_logs (
    id BIGSERIAL PRIMARY KEY,
    agent_name VARCHAR(32) NOT NULL,
    action TEXT NOT NULL,
    status VARCHAR(16) DEFAULT 'success', -- success, error, timeout
    tokens_used INTEGER,
    duration_ms INTEGER,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS workflow_executions (
    id BIGSERIAL PRIMARY KEY,
    workflow_name VARCHAR(64) NOT NULL,
    status VARCHAR(16) NOT NULL, -- running, success, error, cancelled
    started_at TIMESTAMPTZ DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    metadata JSONB
);

-- ============================================
-- Alerts & Incidents
-- ============================================
CREATE TABLE IF NOT EXISTS incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    severity VARCHAR(4) NOT NULL, -- P0, P1, P2, P3, P4
    title TEXT NOT NULL,
    body TEXT,
    platform VARCHAR(16),
    rca TEXT, -- root cause analysis
    resolution TEXT,
    status VARCHAR(16) DEFAULT 'open', -- open, investigating, resolved, closed
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

-- ============================================
-- Accounts & Auth
-- ============================================
CREATE TABLE IF NOT EXISTS platform_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform VARCHAR(16) NOT NULL UNIQUE,
    username VARCHAR(64),
    display_name VARCHAR(128),
    followers INTEGER,
    rating NUMERIC(3,2),
    auth_method VARCHAR(16), -- oauth2, playwright, manual
    token_encrypted BYTEA, -- AES-256-GCM encrypted
    token_expires_at TIMESTAMPTZ,
    refresh_token_encrypted BYTEA,
    status VARCHAR(16) DEFAULT 'connected', -- connected, expired, error, rate_limited
    last_synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Embeddings (for Insights)
-- ============================================
CREATE TABLE IF NOT EXISTS post_embeddings (
    id BIGSERIAL PRIMARY KEY,
    post_id UUID REFERENCES posts(id),
    embedding vector(1024), -- voyage-3-large 1024d
    cluster_id INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_post_embeddings_vec ON post_embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- ============================================
-- Indexes
-- ============================================
CREATE INDEX IF NOT EXISTS idx_posts_platform ON posts(platform);
CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status);
CREATE INDEX IF NOT EXISTS idx_posts_scheduled ON posts(scheduled_at);
CREATE INDEX IF NOT EXISTS idx_listings_platform ON listings(platform);
CREATE INDEX IF NOT EXISTS idx_listings_status ON listings(status);
CREATE INDEX IF NOT EXISTS idx_revenue_date ON revenue(date);
CREATE INDEX IF NOT EXISTS idx_revenue_platform ON revenue(platform);
CREATE INDEX IF NOT EXISTS idx_agent_logs_name ON agent_logs(agent_name);
CREATE INDEX IF NOT EXISTS idx_agent_logs_created ON agent_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_incidents_severity ON incidents(severity);
CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
