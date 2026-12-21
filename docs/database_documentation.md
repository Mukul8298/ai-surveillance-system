# SQLite data model and operations

## How the tables fit together

![Figure](diagrams/er.png)

### Read the relationships

A primary key (PK) names one row. A foreign key (FK) points to another row. A unique constraint (UQ) prevents a duplicate value or combination. A camera can have many events. A surviving event can point to no camera after deletion. A unique alert event_id permits at most one alert per event.

### Independent records

One administrator uses global settings. Neither users nor settings owns a camera. This is a local single-administrator design. Configuration values are JSON-encoded so booleans and numbers keep their types across requests.


## users

```
CREATE TABLE IF NOT EXISTS users (
```

```
id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
```

```
password_hash TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
```

```
);
```

### Accounts

The CLI creates the administrator. The email comparison ignores ASCII case. Werkzeug hashes the password before insertion. Login verifies the hash and returns only an email. Do not export password_hash or share an initialized database.

```
SELECT id, name, email, created_at FROM users;
```


## cameras

```
CREATE TABLE IF NOT EXISTS cameras (
```

```
id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE,
```

```
source_type TEXT NOT NULL CHECK(source_type IN ('video','webcam')),
```

```
source TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'inactive' CHECK(status IN ('active','inactive')),
```

```
created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(source_type,source)
```

```
);
```

### Input configuration

A label is unique, as is the pair of source type and source value. A video uses a filename from sample_data/videos. A webcam uses a digit stored as text. Status becomes active after the first processed frame. Startup resets any stale active flag after a crash.

```
SELECT name FROM cameras WHERE status='active';
```


## detection_events

```
CREATE TABLE IF NOT EXISTS detection_events (
```

```
id INTEGER PRIMARY KEY AUTOINCREMENT, camera_id INTEGER REFERENCES cameras(id) ON DELETE SET NULL,
```

```
camera_name TEXT NOT NULL, event_type TEXT NOT NULL CHECK(event_type IN ('object','person','motion')),
```

```
object_class TEXT NOT NULL, confidence REAL CHECK(confidence BETWEEN 0 AND 1),
```

```
person_count INTEGER NOT NULL CHECK(person_count>=0), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
```

```
);
```

### Historical facts

The event type is person, object or motion. object_class records the actual label or motion. Confidence is absent for motion. The number of visible people can repeat across multiple rows for the same frame. Never sum that column to infer attendance.

### Historical labels

camera_name records the label at insertion. Renaming a source does not rewrite history. Removing it clears the reference. Use text search for a removed source. IDs use AUTOINCREMENT to avoid recycling deleted event numbers.

```
SELECT event_type, count(*) FROM detection_events GROUP BY event_type;
```


## alerts

```
CREATE TABLE IF NOT EXISTS alerts (
```

```
id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL UNIQUE REFERENCES detection_events(id) ON DELETE CASCADE,
```

```
message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','reviewed')),
```

```
created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
```

```
);
```

### Human review

A new alert is optional. Enabling notifications creates a pending entry in the same transaction as an eligible event. Review updates the status only. Its event remains in the chart totals. Deleting the event also deletes the linked alert.

```
SELECT a.id,e.camera_name,a.message FROM alerts a JOIN detection_events e ON a.event_id=e.id WHERE a.status='pending';
```


## settings

```
CREATE TABLE IF NOT EXISTS settings (
```

```
id INTEGER PRIMARY KEY, setting_key TEXT NOT NULL UNIQUE, setting_value TEXT NOT NULL,
```

```
updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
```

```
);
```

### One row per key

The defaults come from config.py. An update changes only validated keys and sets updated_at. The worker receives a new snapshot after commit. The retention period is a rolling count of days. Records expire during initialization, an hourly request check, a settings change or a new eligible event.

```
SELECT setting_key, setting_value FROM settings ORDER BY setting_key;
```


## CRUD and maintenance

### Trace one record

Create records a qualifying event. Read returns rows for the dashboard. Update acknowledges a pending alert. Delete removes an event and cascades to its alert. These parameterized examples illustrate the intent. Run mutations through authenticated endpoints.

```
INSERT INTO cameras(name,source_type,source) VALUES (?,?,?)
```

```
SELECT * FROM detection_events WHERE camera_id=? ORDER BY id DESC
```

```
UPDATE alerts SET status='reviewed' WHERE id=?
```

```
DELETE FROM detection_events WHERE id=?
```

### Connections and indexes

Each request or worker transaction opens a connection, enables foreign keys, commits or rolls back and closes. SQLite WAL lets readers see committed records while one writer works. Indexes on creation time, camera/time, type/time and review status support common queries. Leading wildcard searches can still scan rows.

### Storage hygiene

Stop both servers before making a private backup. SQLite may have sidecar files while open. Prefer sqlite3.Connection.backup for a consistent snapshot. Plain SQLite does not encrypt the file. Use OS protections. Deletion removes logical records, not every physical trace or exported CSV.

### Check a copy

```
PRAGMA integrity_check;
```

```
PRAGMA foreign_key_check;
```

Expect ok from integrity_check and no rows from foreign_key_check. Initialize a fresh path by setting SURVEILLANCE_DB and running the documented CLI. CREATE TABLE IF NOT EXISTS does not migrate older schemas.
