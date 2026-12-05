-- Enable pg_trgm extension for fuzzy search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Create partitioned master table
CREATE TABLE IF NOT EXISTS credentials (
    id BIGSERIAL,
    host TEXT NOT NULL DEFAULT '',
    username TEXT NOT NULL DEFAULT '',
    password TEXT NOT NULL DEFAULT '',
    source_file TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ DEFAULT NOW()
) PARTITION BY HASH (id);

-- Create 16 partitions for T-level data distribution
DO $$
BEGIN
    FOR i IN 0..15 LOOP
        EXECUTE format(
            'CREATE TABLE IF NOT EXISTS credentials_p%s PARTITION OF credentials FOR VALUES WITH (modulus 16, remainder %s)',
            i, i
        );
    END LOOP;
END $$;

-- GIN indexes for fuzzy search
CREATE INDEX IF NOT EXISTS idx_credentials_host_trgm ON credentials USING GIN (host gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_credentials_username_trgm ON credentials USING GIN (username gin_trgm_ops);

-- B-tree indexes for exact match
CREATE INDEX IF NOT EXISTS idx_credentials_host ON credentials (host);
CREATE INDEX IF NOT EXISTS idx_credentials_username ON credentials (username);

-- Import logs table
CREATE TABLE IF NOT EXISTS import_logs (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    total_rows INTEGER,
    inserted_rows INTEGER,
    error_message TEXT,
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ
);