-- boom command rankings table to store all random booms
CREATE TABLE boom_command_rankings (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  action_id UUID NOT NULL UNIQUE,

  command TEXT NOT NULL,
  ranking SMALLINT NOT NULL CHECK (ranking >= 1 AND ranking <= 6),
  multiplier SMALLINT NOT NULL DEFAULT 1,

  odds SMALLINT NOT NULL DEFAULT 15,
  drought SMALLINT,

  host TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'bash', -- this is here in case boom is written for other shells/programs
  is_import BOOLEAN DEFAULT FALSE,
  is_quest BOOLEAN DEFAULT FALSE,

  timestamp TIMESTAMPTZ NOT NULL
);

CREATE INDEX idx_boom_rankings_user
ON boom_command_rankings (user_id);

CREATE INDEX idx_boom_rankings_command
ON boom_command_rankings (command);

CREATE INDEX idx_boom_rankings_timestamp
ON boom_command_rankings (timestamp);

-- boom drought longest tracking table
CREATE TABLE boom_current_droughts (
    user_id BIGINT PRIMARY KEY
        REFERENCES users(id) ON DELETE CASCADE,

    drought INTEGER NOT NULL CHECK (drought >= 0),

    observed_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- boom drought record view built from commands
CREATE VIEW boom_highest_droughts AS
SELECT DISTINCT ON (user_id)
    user_id,
    drought,
    timestamp
FROM boom_command_rankings
WHERE drought IS NOT NULL
ORDER BY
    user_id,
    drought DESC,
    timestamp DESC;

-- boom favorite table to track favorite per day
CREATE TABLE boom_favorites (
    day DATE PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    selected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- boom favorite entries function to return number of entries per user per day in tz
CREATE FUNCTION boom_favorite_entries(tz TEXT, max_entries INTEGER DEFAULT 8)
RETURNS TABLE (
    user_id BIGINT,
    entry_count INTEGER
)
LANGUAGE SQL
AS $$
WITH latest_day AS (
    SELECT MAX(DATE(timestamp AT TIME ZONE tz)) AS boom_day
    FROM boom_command_rankings
)
SELECT
    b.user_id,
    LEAST(COUNT(*), GREATEST(max_entries, 1))::INTEGER AS entry_count
FROM boom_command_rankings b
JOIN latest_day d
  ON DATE(b.timestamp AT TIME ZONE tz) = d.boom_day
GROUP BY b.user_id;
$$;

-- boom hall table to store all times users have hit 6/5 big booms
CREATE VIEW boom_hall AS
SELECT
    id,
    user_id,
    command,
    timestamp
FROM boom_command_rankings
WHERE ranking = 6;

-- boom avg/freq stats per command per user
CREATE VIEW boom_command_stats AS
SELECT
    user_id,
    command,
    COUNT(*)::INTEGER AS entry_count,
    AVG(ranking * multiplier)::NUMERIC(4,2) AS avg_score
FROM boom_command_rankings
GROUP BY user_id, command;

-- boom users view that returns all users with a boom
CREATE VIEW boom_users AS
SELECT
    u.id AS user_id,
    u.username,
    MIN(b.timestamp) AS first_boomed_at
FROM users u
JOIN boom_command_rankings b
  ON b.user_id = u.id
GROUP BY
    u.id,
    u.username;

