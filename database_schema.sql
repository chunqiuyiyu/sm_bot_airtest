

-- =====================================================
-- MULTI-ACCOUNT SOCIAL MEDIA SCHEDULER - FULL SCHEMA
-- Run this once on a fresh sm_bot database
-- =====================================================

-- 1. PLATFORM WINDOWS
-- Controls what hours each platform posts within
CREATE TABLE IF NOT EXISTS platform_windows (
    id          SERIAL PRIMARY KEY,
    platform    VARCHAR(50) UNIQUE NOT NULL,
    min_hour    INTEGER NOT NULL DEFAULT 9,
    max_hour    INTEGER NOT NULL DEFAULT 21,
    enabled     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- 2. SOCIAL ACCOUNTS
-- One row per account per platform
CREATE TABLE IF NOT EXISTS social_accounts (
    id                      SERIAL PRIMARY KEY,
    platform                VARCHAR(50) NOT NULL,
    account_name            VARCHAR(100) NOT NULL,
    bitbrowser_profile_id   VARCHAR(100) NOT NULL,
    enabled                 BOOLEAN NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMP DEFAULT NOW(),
    UNIQUE (platform, account_name)
);

-- 3. SOCIAL QUEUE
-- Videos/content waiting to be posted
CREATE TABLE IF NOT EXISTS social_queue (
    id          SERIAL PRIMARY KEY,
    video_path  TEXT NOT NULL,
    title       TEXT NOT NULL,
    description TEXT DEFAULT '',
    link        TEXT DEFAULT '',
    created_at  TIMESTAMP DEFAULT NOW()
);

-- 4. PLATFORM SCHEDULES
-- One row per account per queued job, tracks posting status
CREATE TABLE IF NOT EXISTS platform_schedules (
    id              SERIAL PRIMARY KEY,
    queue_id        INTEGER NOT NULL REFERENCES social_queue(id) ON DELETE CASCADE,
    account_id      INTEGER NOT NULL REFERENCES social_accounts(id) ON DELETE CASCADE,
    platform        VARCHAR(50) NOT NULL,
    scheduled_time  TIMESTAMP NOT NULL,
    posted          BOOLEAN NOT NULL DEFAULT FALSE,
    posted_at       TIMESTAMP,
    retry_count     INTEGER NOT NULL DEFAULT 0,
    error_message   TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (queue_id, account_id)
);

-- =====================================================
-- DEFAULT POSTING WINDOWS (edit hours to your liking)
-- =====================================================
INSERT INTO platform_windows (platform, min_hour, max_hour, enabled) VALUES
    ('YouTube Shorts',  9,  17, TRUE),
    ('Twitter',         9,  17, TRUE),
    ('LinkedIn Video',  9,  17, TRUE),
    ('TikTok',          9,  17, TRUE),
    ('Pinterest Idea',  9,  17, TRUE),
    ('Facebook',        9,  17, TRUE)
ON CONFLICT (platform) DO NOTHING;

-- =====================================================
-- USEFUL VIEWS (optional but handy in pgAdmin)
-- =====================================================

-- View: upcoming posts
CREATE OR REPLACE VIEW v_upcoming_posts AS
SELECT
    ps.id,
    ps.platform,
    sa.account_name,
    sq.title,
    sq.video_path,
    ps.scheduled_time,
    ps.posted,
    ps.posted_at,
    ps.retry_count,
    ps.error_message
FROM platform_schedules ps
JOIN social_queue sq ON ps.queue_id = sq.id
JOIN social_accounts sa ON ps.account_id = sa.id
WHERE ps.posted = FALSE
ORDER BY ps.scheduled_time ASC;

-- View: posting stats per platform
CREATE OR REPLACE VIEW v_posting_stats AS
SELECT
    platform,
    COUNT(*)                                            AS total,
    SUM(CASE WHEN posted = TRUE  THEN 1 ELSE 0 END)    AS posted,
    SUM(CASE WHEN posted = FALSE THEN 1 ELSE 0 END)    AS pending,
    SUM(CASE WHEN retry_count > 0 THEN 1 ELSE 0 END)   AS failed
FROM platform_schedules
GROUP BY platform
ORDER BY platform;

-- View: queue status
CREATE OR REPLACE VIEW v_queue_status AS
SELECT
    sq.id,
    sq.title,
    sq.video_path,
    sq.created_at,
    COUNT(ps.id)                                            AS total_schedules,
    SUM(CASE WHEN ps.posted = TRUE  THEN 1 ELSE 0 END)     AS posted_count,
    SUM(CASE WHEN ps.posted = FALSE THEN 1 ELSE 0 END)     AS pending_count
FROM social_queue sq
LEFT JOIN platform_schedules ps ON ps.queue_id = sq.id
GROUP BY sq.id, sq.title, sq.video_path, sq.created_at
ORDER BY sq.created_at DESC;

-- =====================================================
-- VERIFY EVERYTHING WAS CREATED
-- =====================================================
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
