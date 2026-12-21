-- Timestamps use UTC. The API translates calendar filters into UTC boundaries.
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
 password_hash TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS cameras (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE,
 source_type TEXT NOT NULL CHECK(source_type IN ('video','webcam')),
 source TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'inactive' CHECK(status IN ('active','inactive')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(source_type,source)
);
-- Keep events after camera removal, including a snapshot of the original label.
CREATE TABLE IF NOT EXISTS detection_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, camera_id INTEGER REFERENCES cameras(id) ON DELETE SET NULL,
 camera_name TEXT NOT NULL, event_type TEXT NOT NULL CHECK(event_type IN ('object','person','motion')),
 object_class TEXT NOT NULL, confidence REAL CHECK(confidence BETWEEN 0 AND 1),
 person_count INTEGER NOT NULL CHECK(person_count>=0), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS by_time ON detection_events(created_at);
CREATE INDEX IF NOT EXISTS by_camera ON detection_events(camera_id,created_at);
CREATE INDEX IF NOT EXISTS by_type ON detection_events(event_type,created_at);
CREATE TABLE IF NOT EXISTS alerts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL UNIQUE REFERENCES detection_events(id) ON DELETE CASCADE,
 message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','reviewed')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS review_queue ON alerts(status,id);
CREATE TABLE IF NOT EXISTS settings (
 id INTEGER PRIMARY KEY, setting_key TEXT NOT NULL UNIQUE, setting_value TEXT NOT NULL,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
