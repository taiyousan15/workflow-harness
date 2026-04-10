-- n8nワークフローテンプレカタログ
-- 3リポ (zengfr / Zie619 / awesome-n8n) から取り込んだテンプレ本体を保存

CREATE TABLE IF NOT EXISTS templates (
  id            SERIAL PRIMARY KEY,
  source_repo   TEXT NOT NULL,        -- zengfr | zie619 | awesome
  file_path     TEXT NOT NULL,        -- リポ内パス
  name          TEXT,                 -- n8nワークフロー名
  node_count    INT,
  node_types    TEXT[],               -- 使用ノード種別 (nodes[].type)
  category      TEXT,                 -- trigger/transform/output/ai/social/ops 等
  tags          TEXT[],
  raw_json      JSONB NOT NULL,       -- n8nワークフロー本体
  summary_ja    TEXT,                 -- Grokで後付け生成（初期はNULL）
  embedding     vector(1536),         -- 類似検索用（初期はNULL）
  content_hash  TEXT UNIQUE,          -- ファイル内容ハッシュで重複排除
  imported_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_templates_repo     ON templates(source_repo);
CREATE INDEX IF NOT EXISTS idx_templates_category ON templates(category);
CREATE INDEX IF NOT EXISTS idx_templates_nodes    ON templates USING gin(node_types);
CREATE INDEX IF NOT EXISTS idx_templates_tags     ON templates USING gin(tags);
CREATE INDEX IF NOT EXISTS idx_templates_embed    ON templates USING ivfflat (embedding vector_cosine_ops);
