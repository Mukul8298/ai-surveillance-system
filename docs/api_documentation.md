# Flask API reference

## Calling Flask

### Contract shared by every route

Base URL http://127.0.0.1:5050/api. React requests /api through the Vite proxy. Prefix each route below with /api. Examples illustrate shapes and do not report measurements. An em dash means no body. Replace <id> with an integer. All endpoints except health and login require an authenticated session.

Mutations require Content-Type application/json even when sending {}. A signed HttpOnly cookie carries the session. Use same-origin fetch. An unapproved Origin returns 403, a missing session 401, a non-JSON mutation 415, excessive body 413 and malformed validated input 400. Unsupported methods return 405. Read the error field before retrying.

```
{"error":"Sign in to continue."}
```

### List filters

GET /api/events, /api/alerts and /api/events/export accept q (SQL LIKE substring over class, type or label), camera_id (positive integer), type (person, motion, object), from and to (inclusive local YYYY-MM-DD). Use ordered bounds. List pages start at 1. Default size is 10 and the maximum is 100. Positive query integers are at most nine digits. Only alerts use status. Encode text with URLSearchParams.

```
GET /api/events?type=person&camera_id=1&page=1&size=10
```

### Follow the response

React parses JSON and raises an error for unsuccessful status codes. A 401 switches back to sign-in. Export uses a direct link. The image stream sends binary JPEG parts. SQLite timestamps are UTC strings. The UI converts them to local time.


## Service and account

### GET /health

Confirm that Flask can answer. Public.

```
Body   —
```

```
Reply  {"ok":true}
```

200

### POST /auth/login

Verify an existing local account. Public.

```
Body   {"email":"student@example.org","password":"<your password>"}
```

```
Reply  {"email":"student@example.org"}
```

200 + session cookie. 400 malformed email or password outside 1–256 characters. 401 credentials do not match.

### GET /auth/me

Read the authenticated email.

```
Body   —
```

```
Reply  {"email":"student@example.org"}
```

200 or 401

### POST /auth/logout

Signal the worker to stop and clear this cookie.

```
Body   {}
```

```
Reply  {"ok":true}
```

200


## Dashboard and sources

### GET /dashboard/stats

Read source counts, retained records, pending reviews and current estimate.

```
Body   —
```

```
Reply  {"cameras":1,"active":0,"events":3,"today":3,"pending":2,"people":0}
```

200. Today uses the local calendar.

### GET /cameras

List configured inputs and eligible filenames.

```
Body   —
```

```
Reply  {"items":[{"id":1,"name":"Demo · City walk","source_type":"video","source":"city.webm","status":"inactive","created_at":"2026-01-01 10:00:00"}],"videos":["city.webm"]}
```

200. Files must be regular, non-symlink local videos.

### POST /cameras

Register a source without starting it.

```
Body   {"name":"Desk","source_type":"webcam","source":"0"}
```

```
Reply  {"id":2}
```

201. For video send source_type video, a listed filename and authorized true. Webcam index is a string from 0 to 9. Label must be printable, 1–60 characters. 400 invalid, 409 duplicate label or source.


## Source maintenance and start

### PUT /cameras/<id>

Rename an inactive source.

```
Body   {"name":"Lab"}
```

```
Reply  {"ok":true}
```

200. Same label rules as registration. 400 invalid, 404 absent, 409 busy or duplicate.

### DELETE /cameras/<id>

Remove a configuration. Historical names remain.

```
Body   {}
```

```
Reply  {"ok":true}
```

200, 404 absent, 409 in use.

### POST /monitoring/start

Queue a worker. Wait for status before expecting a frame.

```
Body   {"camera_id":1}
```

```
Reply  {"running":true,"camera_id":1,"people":0,"motion":false,"frames":0,"message":"Loading model"}
```

202. Supply consent true for a webcam only after permission. 400 invalid ID, 403 no permission, 404 absent, 409 already running. Device errors arrive later in status.


## Live session

### GET /monitoring/status

Refresh the viewer heartbeat and read the last worker state.

```
Body   —
```

```
Reply  {"running":true,"camera_id":1,"people":2,"motion":true,"frames":27,"message":"Monitoring"}
```

200. After stop camera_id is null, people returns to zero and frames retains the session total.

### GET /monitoring/stream

Display as an image source with the same browser session.

```
Body   —
```

```
Reply  --frame  [CRLF]  Content-Type: image/jpeg  [CRLF x2]  JPEG bytes
```

200 multipart/x-mixed-replace, boundary frame. 409 idle. Ends on session stop or file end.

### POST /monitoring/stop

Request cleanup and wait up to five seconds.

```
Body   {}
```

```
Reply  {"ok":true}
```

200 including idle. 503 device still closing. Poll status before another start.


## History and export

### GET /events

List events newest first using the shared filters.

```
Body   —
```

```
Reply  {"items":[{"id":3,"camera_id":1,"camera_name":"Demo · City walk","event_type":"person","object_class":"person","confidence":0.81,"person_count":2,"created_at":"2026-01-01 10:00:00"}],"total":1,"page":1,"size":10}
```

200, 400 invalid filter or page.

### GET /events/export

Download every matching row in CSV form. Page and size are ignored.

```
Body   —
```

```
Reply  id,camera_id,camera_name,event_type,object_class,confidence,person_count,created_at
```

200 text/csv, 400 invalid filters. Motion confidence is empty. Formula-like text receives an apostrophe.

### DELETE /events/<id>

Delete one event and its linked alert permanently.

```
Body   {}
```

```
Reply  {"ok":true}
```

200, 404 absent.


## Alert review

### GET /alerts

Read joined review and event fields. Optional status is pending or reviewed.

```
Body   —
```

```
Reply  {"items":[{"id":1,"event_id":3,"message":"Person detected","status":"pending","created_at":"2026-01-01 10:00:00","camera_name":"Demo · City walk","event_type":"person","object_class":"person"}],"total":1,"page":1,"size":10}
```

200, 400 for invalid filters.

### PATCH /alerts/<id>

Acknowledge a review using the alert ID.

```
Body   {"status":"reviewed"}
```

```
Reply  {"ok":true}
```

200. Repeating is safe. 400 unsupported status, 404 absent.


## Calendar charts

### GET /analytics/hourly

24 local hours for today.

```
Body   —
```

```
Reply  [{"label":"09:00","value":2}]
```

200. Example shows a single bucket. Full series contains zeroes for empty periods.

### GET /analytics/daily

Last seven local calendar dates including today.

```
Body   —
```

```
Reply  [{"label":"2026-01-01","value":2}]
```

200. Example shows a single bucket. Full series contains zeroes for empty periods.

### GET /analytics/weekly

Eight Monday-start weeks including this week.

```
Body   —
```

```
Reply  [{"label":"2025-12-29","value":2}]
```

200. Example shows a single bucket. Full series contains zeroes for empty periods.


## Category charts

### GET /analytics/objects

Group all retained non-motion events by class.

```
Body   —
```

```
Reply  [{"label":"backpack","value":2}]
```

200. Returns an empty array without data. Unrecognized chart names return 404.

### GET /analytics/types

Group all retained events by event type.

```
Body   —
```

```
Reply  [{"label":"object","value":2}]
```

200. Returns an empty array without data. Unrecognized chart names return 404.


## Preferences

### GET /settings

Read all current typed values.

```
Body   —
```

```
Reply  {"confidence":0.4,"resolution":416,"sample_every":3,"interval":10,"motion_area":600,"notifications":true,"retention_days":30,"store_events":true}
```

200

### PUT /settings

Update one or more known values. Returns the entire merged settings object.

```
Body   {"interval":20}
```

```
Reply  {"confidence":0.4,"resolution":416,"sample_every":3,"interval":20,"motion_area":600,"notifications":true,"retention_days":30,"store_events":true}
```

200. 400 empty, unknown key or invalid type or range. Confidence 0.10–0.95, resolution 320, 416, 512 or 640, sample_every 1–30, interval 1–3600 seconds, motion_area 50–20000, retention_days 1–365. The last four ranges require integers. Notifications and store_events require JSON booleans. Shortening retention prunes immediately.
