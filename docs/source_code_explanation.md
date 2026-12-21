# Complete Source Code Explanation and Project Structure Guide

## Folder map • 1

```
ai-surveillance-system/
```

```
+ .env.example
```

```
+ .gitignore
```

```
+ README.md
```

```
+ backend/
```

```
   + ai/
```

```
      + camera.py
```

```
      + counter.py
```

```
      + detector.py
```

```
      + motion.py
```

```
   + app.py
```

```
   + config.py
```

```
   + database.py
```

```
   + instance/
```

```
      + surveillance.db
```

```
   + models/
```

```
      + yolov8n.pt (download separately)
```

```
   + requirements.txt
```

```
   + routes/
```

```
      + analytics.py
```

```
      + auth.py
```

```
      + cameras.py
```

```
      + common.py
```


## Folder map • 2

```
ai-surveillance-system/
```

```
      + detection.py
```

```
      + events.py
```

```
      + settings.py
```

```
   + schema.sql
```

```
   + services/
```

```
      + alert_service.py
```

```
      + event_service.py
```

```
   + tests/
```

```
      + test_system.py
```

```
+ docs/
```

```
   + PDF and Markdown publications
```

```
   + diagrams/
```

```
      + SVG and PNG figures
```

```
   + screenshots/
```

```
      + PNG captures
```

```
+ frontend/
```

```
   + index.html
```

```
   + package-lock.json
```

```
   + package.json
```

```
   + postcss.config.js
```

```
   + public/
```

```
      + preview.jpg
```


## Folder map • 3

```
ai-surveillance-system/
```

```
   + src/
```

```
      + App.jsx
```

```
      + components/
```

```
         + Activity.jsx
```

```
         + AlertCard.jsx
```

```
         + LoadingSpinner.jsx
```

```
         + Navbar.jsx
```

```
         + Preferences.jsx
```

```
         + Sidebar.jsx
```

```
         + StatCard.jsx
```

```
         + VideoFeed.jsx
```

```
      + hooks/
```

```
         + useData.js
```

```
      + index.css
```

```
      + main.jsx
```

```
      + pages/
```

```
         + Alerts.jsx
```

```
         + Analytics.jsx
```

```
         + CameraManagement.jsx
```

```
         + Dashboard.jsx
```

```
         + EventHistory.jsx
```

```
         + LiveMonitoring.jsx
```


## Folder map • 4

```
ai-surveillance-system/
```

```
         + Login.jsx
```

```
         + Settings.jsx
```

```
      + services/
```

```
         + api.js
```

```
      + utils/
```

```
         + format.js
```

```
   + tailwind.config.js
```

```
   + tests/
```

```
      + browser.js
```

```
      + format.test.js
```

```
   + vite.config.js
```

```
+ presentation/
```

```
   + project_presentation.pptx
```

```
+ sample_data/
```

```
   + sample_events.json
```

```
   + videos/
```

```
      + city.webm
```

```
+ scripts/
```

```
   + download_model.py
```

```
   + start.py
```


## From a click to a database row

![Figure](diagrams/sequence.png)

### 1   Open the browser

index.html loads main.jsx. BrowserRouter selects a page. App requests auth/me through api.js. If Flask cannot verify the session, Login prompts for the account. With a session, Workspace begins polling and renders a shared sidebar.

### 2   Request capture

LiveMonitoring calls POST /api/monitoring/start. The proxy forwards the JSON body and cookie. Flask checks the source and permission. A background worker opens OpenCV and passes selected arrays to the vision modules.

### 3   Save the observation

The detector annotates boxes. The counter computes the current people estimate. Recorder groups labels and checks the interval. One SQLite transaction inserts the event and its optional alert. On the next poll, the dashboard reads updated totals.


## Reading the project

### Folder responsibilities

backend/ai turns pixels into estimates. backend/services decides what to store. backend/routes translates HTTP requests into Python calls. backend/tests contains isolated checks. backend/instance holds the local database and library settings. backend/models is the weight location.

frontend/src contains UI code. pages assemble complete routes. components are reusable sections. services centralizes HTTP, hooks handles repeated requests and utils formats values. frontend/public serves the preview image. frontend/tests covers JavaScript and browser behaviour.

### Supporting files

README.md is the quick start. scripts contains installation and launch helpers. sample_data includes examples and the authorized video. The original first video frame is frontend/public/preview.jpg. Replace the clip only when you can also update registration and preview. Never put private video in public.

docs includes each publication as a PDF and editable Markdown, plus the screenshots and diagrams used as evidence. presentation contains the editable slide deck. The report and test report describe verification. Update both after changing behaviour.

### Generated data

The blank surveillance.db ships initialized. New databases follow schema.sql. The model file contains learned parameters. .venv holds Python packages, node_modules contains npm packages and dist is the frontend build. They are reproducible from the installation guide. Never edit installed packages to change application behaviour.

### Reading a file card

Start at the path relative to the root. The role paragraph describes its input, output and connections. Follow imports into the next file. Where shown, the excerpt is the opening of the actual source. Read the complete file in the editor alongside this guide.


## Flask lifecycle

```
backend/app.py
```

### Role and data flow

create_app(path) builds a server around a database path. Register blueprints only once. The before_request function checks origin, JSON and the session before dispatch. Error handlers turn expected failures into JSON. The process owns a Monitor and shuts it down on exit.

### Dependencies

import secrets, sqlite3, from time import monotonic, from flask import Flask, request, abort, session, from flask_cors import CORS, from werkzeug.exceptions import HTTPException, from config import DB, ORIGINS, from database import initialize, connect, prune, from ai.camera import Monitor, from routes import auth, cameras, detection, events, analytics, settings

### Function inputs

create_app(path=DB)  •  protect()  •  private(response)  •  error(exc)  •  conflict(exc)  •  health()

### Opening lines

```
"""Application factory. Run a single local Flask process for one capture device."""
```

```
import secrets, sqlite3
```

```
from time import monotonic
```

```
from flask import Flask, request, abort, session
```

### Try it

python backend/app.py

### Debugging

Use one process. If sign-in vanishes after a restart, the random session key has changed.


## Configuration

```
backend/config.py
```

### Role and data flow

Path resolves paths from this module. dotenv loads an optional database override. DEFAULTS supplies typed values for initialization. Offline model configuration is applied before the lazy YOLO import.

### Dependencies

from pathlib import Path, from dotenv import load_dotenv, import os

### Function inputs

Executed from top to bottom as a script.

### Opening lines

```
"""Paths are relative to this module, so startup works from any directory."""
```

```
from pathlib import Path
```

```
from dotenv import load_dotenv
```

```
import os
```

### Try it

Print MODEL from a Python shell in backend.

### Debugging

Check the absolute database path and model location when switching working directories.


## SQLite access

```
backend/database.py
```

### Role and data flow

connect(path) is a context manager. It yields one connection with named columns, commits on success, rolls back on failure and closes it. initialize reads schema.sql and inserts defaults. preferences decodes JSON. prune translates days into a relative SQLite date.

### Dependencies

import sqlite3, import json, from contextlib import contextmanager, from config import BASE, DEFAULTS

### Function inputs

connect(path)  •  initialize(path)  •  preferences(db)  •  prune(db)

### Opening lines

```
"""Short transactions for Flask requests and the independent video thread."""
```

```
import sqlite3
```

```
import json
```

```
from contextlib import contextmanager
```

### Try it

Run the init-admin command from the guide.

### Debugging

A locked database can indicate a long write transaction or a second server.


## SQL schema

```
backend/schema.sql
```

### Role and data flow

CREATE TABLE sets keys and constraints for five tables. ON DELETE SET NULL retains source history. CASCADE prevents orphan alerts. CREATE INDEX accelerates common comparisons. database.initialize runs the script on a new connection.

### Opening lines

```
-- Timestamps use UTC. The API translates calendar filters into UTC boundaries.
```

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

### Try it

Read PRAGMA foreign_key_list(alerts) on a private copy.

### Debugging

IF NOT EXISTS cannot alter an existing incompatible table.


## Capture worker

```
backend/ai/camera.py
```

### Role and data flow

videos lists local choices. Monitor.start saves options and creates a Thread. run reads frames, samples by remainder, calls Motion and Detector, records estimates and replaces the latest JPEG. stream yields multipart bytes until cancellation. stop signals the thread and waits outside the lock so cleanup can acquire it.

### Dependencies

import logging, from threading import Thread, Event, RLock, from time import monotonic, sleep, import cv2, from config import VIDEOS, from database import connect, from ai.detector import Detector, from ai.motion import Motion, from ai.counter import count_people, from services.event_service import Recorder

### Function inputs

videos()  •  __init__(self, path)  •  start(self, camera, options)  •  stop(self)  •  run(self, camera, cancel)  •  stream(self, session_stop)

### Opening lines

```
"""One capture thread shares its latest JPEG with authenticated viewers."""
```

```
import logging
```

```
from threading import Thread, Event, RLock
```

```
from time import monotonic, sleep
```

### Try it

Start the City walk sample and poll monitoring/status.

### Debugging

Read message and the Flask log if frames stays zero. A blocked driver can outlast the stop timeout.


## Pretrained detector

```
backend/ai/detector.py
```

### Role and data flow

Detector loads weights only at first use. draw(frame, options) sends pixels, confidence and image size to CPU prediction. Class IDs select person, backpack, bottle, chair and laptop. Each box becomes an in-place annotation and a label-score pair for counter and recorder.

### Dependencies

import cv2, from config import MODEL

### Function inputs

__init__(self)  •  draw(self, frame, options)

### Opening lines

```
"""The worker creates one model on demand and reuses it across sessions."""
```

```
import cv2
```

```
from config import MODEL
```

### Try it

Change the resolution and restart the sample.

### Debugging

Verify the release file before loading and inspect the threshold when boxes disappear.


## Frame differencing

```
backend/ai/motion.py
```

### Role and data flow

Motion.changed receives unmarked pixels and a minimum area. Convert to grayscale, smooth, retain the new reference, threshold absolute changes and expand nearby patches. Return true when a contour qualifies. A new instance prevents comparisons between sources.

### Dependencies

import cv2

### Function inputs

__init__(self)  •  changed(self, frame, min_area)

### Opening lines

```
"""Measure changed regions at a fixed width so sensitivity stays predictable."""
```

```
import cv2
```

### Try it

Run the motion test in test_system.py.

### Debugging

The first frame has no reference. A camera shake affects many pixels.


## Visible people

```
backend/ai/counter.py
```

### Role and data flow

count_people adds true comparisons for person labels in one sequence of pairs. Input scores have already passed the detector threshold. The return value is an integer used by the worker, never a cumulative total.

### Dependencies

Uses built-in Python operations.

### Function inputs

count_people(boxes)

### Opening lines

```
"""An estimate for one frame. No identity or cross-frame tracking."""
```

```
def count_people(boxes):
```

```
    return sum(label == "person" for label, score in boxes)
```

### Try it

count_people([('person',0.8)]) returns 1.

### Debugging

Preserve lowercase labels and do not pass raw tensor boxes.


## Event decisions

```
backend/services/event_service.py
```

### Role and data flow

Recorder.record receives boxes, count, motion, settings and a monotonic clock. Keep the maximum score per class. Compare elapsed seconds with interval. Insert only eligible rows and call notify in the same transaction. Storage disabled exits before writing.

### Dependencies

from database import connect, prune, from services.alert_service import notify

### Function inputs

__init__(self, path, camera)  •  record(self, boxes, people, moving, options, now)

### Opening lines

```
"""Reduce repeated frames to one event per camera and class per interval."""
```

```
from database import connect, prune
```

```
from services.alert_service import notify
```

### Try it

Compare events at 0, 1 and 10 seconds with interval 10.

### Debugging

Cooldown resets when a new capture session starts.


## Review queue

```
backend/services/alert_service.py
```

### Role and data flow

notify accepts a database connection, event ID and label. It chooses a message and inserts an alert under the existing transaction. It returns no payload. The event service checks notification preferences first.

### Dependencies

Uses built-in Python operations.

### Function inputs

notify(db, event_id, label)

### Opening lines

```
"""Create an optional review item in the same transaction as its event."""
```

```
def notify(db, event_id, label):
```

```
    message = (
```

### Try it

Enable notifications and run a clip.

### Debugging

A second alert for the same event violates the unique constraint.


## Request helpers

```
backend/routes/common.py
```

### Role and data flow

current_app resolves the active Flask instance. database returns the connection context. monitor retrieves shared worker state. body parses JSON objects. require aborts on failed rules. integer returns a bounded positive ID.

### Dependencies

from flask import current_app, request, abort, from database import connect

### Function inputs

database()  •  monitor()  •  body()  •  require(condition, message='Invalid input', status=400)  •  integer(value)

### Opening lines

```
"""Validation and access to the app-specific database and worker."""
```

```
from flask import current_app, request, abort
```

```
from database import connect
```

### Try it

Submit an empty object to monitoring/start.

### Debugging

Accessing current_app outside a request or CLI context raises an application context error.


## Local access

```
backend/routes/auth.py
```

### Role and data flow

Click collects the initial account. Werkzeug stores and checks a salted password hash. login looks up an email, verifies the password and sets session email. me returns it. logout requests stop before clearing the cookie.

### Dependencies

import re, import click, from flask import Blueprint, session, request, abort, from werkzeug.security import generate_password_hash, check_password_hash, from routes.common import body, database, monitor, require

### Function inputs

valid(email)  •  init_admin(email, password)  •  login()  •  me()  •  logout()

### Opening lines

```
"""Initialize one administrator from the terminal. Keep credentials out of source."""
```

```
import re
```

```
import click
```

```
from flask import Blueprint, session, request, abort
```

### Try it

python -m flask --app backend/app.py auth init-admin

### Debugging

Check the email and which database the CLI initialized. Never log passwords.


## Source registration

```
backend/routes/cameras.py
```

### Role and data flow

cameras reads rows and the folder listing. add accepts a label and an authorized local filename or webcam digit. change checks worker state under the lock before updating or deleting. rename and remove call change and return a success flag.

### Dependencies

from flask import Blueprint, from ai.camera import videos, from routes.common import body, database, monitor, require

### Function inputs

name(data)  •  cameras()  •  add()  •  change(camera_id, label=None)  •  rename(camera_id)  •  remove(camera_id)

### Opening lines

```
"""Manage labels and approved local inputs without scanning devices."""
```

```
from flask import Blueprint
```

```
from ai.camera import videos
```

```
from routes.common import body, database, monitor, require
```

### Try it

Register index 0 without starting it.

### Debugging

409 means a duplicate name or input, or an active source during editing.


## Monitoring API

```
backend/routes/detection.py
```

### Role and data flow

start validates camera_id and explicit webcam consent, reads preferences and returns an accepted state. status refreshes the heartbeat. stream wraps the generator in a multipart Response. stop waits for release and reports a timeout if necessary.

### Dependencies

from time import monotonic, from flask import Blueprint, Response, from routes.common import database, monitor, body, integer, require, from database import preferences

### Function inputs

start()  •  stop()  •  status()  •  stream()

### Opening lines

```
"""Start asynchronously. Status polling also acts as a viewer heartbeat."""
```

```
from time import monotonic
```

```
from flask import Blueprint, Response
```

```
from routes.common import database, monitor, body, integer, require
```

### Try it

Start a video then read /api/monitoring/status.

### Debugging

202 precedes actual loading. Look at the subsequent status message.


## History and review

```
backend/routes/events.py
```

### Role and data flow

filters produces a SQL fragment with bound values. listing uses it for both counts and paged rows, joining alerts on demand. review changes status. delete removes an event. export reuses the same filters without pagination and writes CSV.

### Dependencies

import csv, io, from datetime import date, from flask import Blueprint, request, Response, abort, from routes.common import database, body, integer, require

### Function inputs

filters(alert=False)  •  listing()  •  review(item)  •  delete(item)  •  export()

### Opening lines

```
"""Use the same date, text and camera filters for the table and CSV."""
```

```
import csv, io
```

```
from datetime import date
```

```
from flask import Blueprint, request, Response, abort
```

### Try it

GET /api/events?type=motion&page=1

### Debugging

Use local dates in ascending order and remember that a removed source loses its ID link.


## Statistics

```
backend/routes/analytics.py
```

### Role and data flow

stats combines aggregate queries with the current worker count. series selects fixed SQL expressions based on the period. Calendar labels are generated in Python and missing totals default to zero. Object groups omit motion.

### Dependencies

from datetime import date, timedelta, from flask import Blueprint, abort, from routes.common import database, monitor

### Function inputs

stats()  •  series(period)

### Opening lines

```
"""Local calendar buckets with explicit zeroes for periods without events."""
```

```
from datetime import date, timedelta
```

```
from flask import Blueprint, abort
```

```
from routes.common import database, monitor
```

### Try it

GET /api/analytics/daily

### Debugging

Compare local dates to the UTC storage timestamp before diagnosing missing rows.


## Preference updates

```
backend/routes/settings.py
```

### Role and data flow

settings returns typed values for GET. For PUT it checks known keys, bounds and exact boolean types. It updates JSON values, prunes expired records, commits and replaces the worker options. limits defines integer ranges.

### Dependencies

import json, from flask import Blueprint, request, from database import preferences, prune, from routes.common import database, monitor, body, require

### Function inputs

settings()

### Opening lines

```
"""Persist validated settings and replace the worker snapshot in one step."""
```

```
import json
```

```
from flask import Blueprint, request
```

```
from database import preferences, prune
```

### Try it

PUT /api/settings with {"interval":15}

### Debugging

Send numbers as JSON numbers. Shortening retention removes expired rows immediately.


## Pytest integration

```
backend/tests/test_system.py
```

### Role and data flow

Fixtures create a temporary file and a test client. seed supplies known boxes and clock times. Tests compare API results, permissions and cleanup. The real model test waits for a detected person and consumes a JPEG part before stopping.

### Dependencies

import time, secrets, import pytest, import numpy as np, from app import create_app, from database import connect, preferences, initialize, from config import MODEL, from ai.motion import Motion, from ai.counter import count_people, from services.event_service import Recorder

### Function inputs

app(tmp_path)  •  client(app)  •  test_initialize(app)  •  test_session(client)  •  test_access(client)  •  test_sources_and_consent(client)  •  test_motion_and_count()  •  seed(app)  •  test_interval_alerts_and_stats(app, client)  •  test_filters_analytics_csv(app, client)  •  test_storage(app, client)  •  test_unavailable_release(app, client, monkeypatch)  •  test_real_video(app, client)  •  test_video_end(app, client)  •  test_missing_file(app, client, monkeypatch, tmp_path)  •  isOpened(self)  •  release(self)

### Opening lines

```
"""Integration tests use a temporary SQLite database and never open a real webcam."""
```

```
import time, secrets
```

```
import pytest
```

```
import numpy as np
```

### Try it

From backend run python -m pytest -v

### Debugging

A skipped video test means weights are missing. Read the first failed assertion before debugging later output.


## Python dependencies

```
backend/requirements.txt
```

### Role and data flow

pip resolves the pinned runtime and testing libraries into the environment. Flask serves the API, OpenCV supplies video decoding and PyTorch executes Ultralytics. NumPy is pinned for compatibility with this CPU build.

### Opening lines

```
Flask==3.1.2
```

```
flask-cors==6.0.2
```

```
python-dotenv==1.2.1
```

```
pytest==8.4.2
```

```
ultralytics==8.3.228
```

### Try it

python -m pip install -r backend/requirements.txt

### Debugging

Use 64-bit Python 3.11 and install CPU wheels first on Windows.


## Browser entry

```
frontend/index.html
```

### Role and data flow

The root div is the mounting point. The module script requests src/main.jsx from Vite. The viewport tag lets responsive rules use the screen width.

### Opening lines

```
<!doctype html>
```

```
<html lang="en">
```

```
  <head>
```

```
    <meta charset="UTF-8" />
```

```
    <meta name="viewport" content="width=device-width, initial-scale=1" />
```

### Try it

Open the Vite address.

### Debugging

Opening this file directly bypasses transformation and the proxy.


## React entry

```
frontend/src/main.jsx
```

### Role and data flow

createRoot receives the HTML root. BrowserRouter watches addresses. Inter font files and index.css load locally. Rendering App initiates session lookup.

### Imports and connections

react-dom/client  •  react-router-dom  •  @fontsource/inter/400.css  •  @fontsource/inter/500.css  •  @fontsource/inter/600.css  •  @fontsource/inter/700.css  •  ./index.css  •  ./App

### Opening lines

```
import { createRoot } from "react-dom/client";
```

```
import { BrowserRouter } from "react-router-dom";
```

```
import "@fontsource/inter/400.css";
```

```
import "@fontsource/inter/500.css";
```

```
import "@fontsource/inter/600.css";
```

### Try it

Load / in the browser.

### Debugging

A missing root or failed module import leaves an empty page. Read the console.


## Application state

```
frontend/src/App.jsx
```

### Role and data flow

App calls auth/me and listens for signed-out. Workspace uses repeated GETs for state, sources, statistics and preferences. It chooses a component per route and passes shared data as props. refresh increments revision for immediate reloads.

### Imports and connections

react  •  react-router-dom  •  ./components/Sidebar  •  ./components/Navbar  •  ./pages/Login  •  ./pages/Dashboard  •  ./pages/LiveMonitoring  •  ./pages/Alerts  •  ./pages/EventHistory  •  ./pages/Analytics  •  ./pages/CameraManagement  •  ./pages/Settings  •  ./hooks/useData  •  ./services/api  •  ./components/LoadingSpinner

### Opening lines

```
import { useEffect, useState } from "react";
```

```
import { Routes, Route, Navigate } from "react-router-dom";
```

```
import Sidebar, { pages } from "./components/Sidebar";
```

```
import Navbar from "./components/Navbar";
```

```
import Login from "./pages/Login";
```

### Try it

Reload an authenticated route.

### Debugging

Keep the page definitions in Sidebar aligned with the screen order when adding routes.


## Responsive presentation

```
frontend/src/index.css
```

### Role and data flow

Tailwind directives produce utility classes. Variable colours, grids, panels and form styles provide common design. Media queries collapse columns and replace the sidebar with a mobile drawer.

### Opening lines

```
@tailwind base;
```

```
@tailwind components;
```

```
@tailwind utilities;
```

```
:root {
```

```
  font:
```

### Try it

Resize below 900 px.

### Debugging

Check overflow on a narrow screen and keep long tables inside their scroll wrapper.


## HTTP client

```
frontend/src/services/api.js
```

### Role and data flow

api takes path, method and optional data. It prefixes /api, serializes changes to JSON, awaits a response and returns parsed content. A 401 dispatches signed-out. Errors reject the promise for the caller to display.

### Imports and connections

Uses built-in JavaScript features or the browser API.

### Opening lines

```
// Same-origin requests use Vite's local proxy and Flask's HttpOnly cookie.
```

```
export async function api(path, method = "GET", data = {}) {
```

```
  const options =
```

```
    method === "GET"
```

```
      ? {}
```

### Try it

api('/dashboard/stats')

### Debugging

Use the image element for the stream and the download link for CSV. Neither returns JSON.


## Display helpers

```
frontend/src/utils/format.js
```

### Role and data flow

timestamp appends the UTC marker then formats locally. query omits empty fields and encodes values with URLSearchParams. percent displays a dash for missing confidence. EventHistory uses all three.

### Imports and connections

Uses built-in JavaScript features or the browser API.

### Opening lines

```
// SQLite sends UTC without an offset. Render in the laptop's local time.
```

```
export const timestamp = (value) =>
```

```
  new Date(value.replace(" ", "T") + "Z").toLocaleString(undefined, {
```

```
    dateStyle: "medium",
```

```
    timeStyle: "medium",
```

### Try it

percent(0.86) displays 86%.

### Debugging

Do not pass a timestamp already containing a zone suffix.


## Polling hook

```
frontend/src/hooks/useData.js
```

### Role and data flow

useData(path, delay, revision) stores response data and error text. An effect schedules the next request after the preceding one completes. Cleanup cancels timers and ignores late replies. Components receive a pair of values.

### Imports and connections

react  •  ../services/api

### Opening lines

```
import { useEffect, useState } from "react";
```

```
import { api } from "../services/api";
```

```
// Ignore late responses when navigation or a filter changes the URL.
```

```
export function useData(path, delay = 0, revision = 0) {
```

```
  const [data, set] = useState(),
```

### Try it

Change a history filter to trigger a new request.

### Debugging

Include the revision when immediate refresh is needed. A zero delay makes a single request.


## Workspace navigation

```
frontend/src/components/Sidebar.jsx
```

### Role and data flow

The pages array pairs paths, labels and Lucide icons. NavLink highlights the active route. Sidebar receives open, close, pending and logout. Brand is reused on Login.

### Imports and connections

react-router-dom  •  lucide-react

### Opening lines

```
import { NavLink } from "react-router-dom";
```

```
import {
```

```
  ScanEye,
```

```
  LayoutGrid,
```

```
  Video,
```

### Try it

Click Alerts or open the drawer on mobile.

### Debugging

If links lead to the wrong page compare their ordering with App.


## Account header

```
frontend/src/components/Navbar.jsx
```

### Role and data flow

Navbar uses email, running and pending props to render account and activity indicators. The Menu button calls show. A React Router link opens alerts.

### Imports and connections

lucide-react  •  react-router-dom

### Opening lines

```
import { Menu, Bell, Radio } from "lucide-react";
```

```
import { Link } from "react-router-dom";
```

```
export default function Navbar({ email, show, pending, running }) {
```

```
  return (
```

```
    <header>
```

### Try it

Click the bell.

### Debugging

Check the stats response if the pending dot is absent.


## Metric tile

```
frontend/src/components/StatCard.jsx
```

### Role and data flow

StatCard maps an icon component, title, value and colour to one article. Dashboard chooses each live value. Zero is a valid measurement.

### Imports and connections

Uses built-in JavaScript features or the browser API.

### Opening lines

```
export default function StatCard({ icon: Icon, title, value, tone }) {
```

```
  return (
```

```
    <article className="panel row">
```

```
      <div>
```

```
        <p>{title}</p>
```

### Try it

Open the dashboard before starting.

### Debugging

Check the source property when a number is missing.


## Frame viewer

```
frontend/src/components/VideoFeed.jsx
```

### Role and data flow

VideoFeed reads status and camera props. When frames exist it gives the multipart URL to an image. Broken streams expose a reconnect control. The fullscreen action targets the containing element.

### Imports and connections

react  •  lucide-react

### Opening lines

```
import { useState } from "react";
```

```
import { Maximize, VideoOff, LoaderCircle } from "lucide-react";
```

```
export default function VideoFeed({ status, camera }) {
```

```
  const [broken, setBroken] = useState(false);
```

```
  return (
```

### Try it

Run the clip and maximize it.

### Debugging

Check the stream response and whether the worker has reached EOF.


## Recent event summary

```
frontend/src/components/AlertCard.jsx
```

### Role and data flow

AlertCard receives a joined row. It chooses an icon from event_type, formats time and adds a pending marker. Dashboard maps the newest rows to cards.

### Imports and connections

lucide-react  •  ../utils/format

### Opening lines

```
import { UserRound, Move, Box } from "lucide-react";
```

```
import { timestamp } from "../utils/format";
```

```
export default function AlertCard({ item }) {
```

```
  const Icon = { person: UserRound, motion: Move, object: Box }[
```

```
    item.event_type
```

### Try it

Compare the card with the Alerts table.

### Debugging

Pass the joined alert fields including camera_name.


## Loading feedback

```
frontend/src/components/LoadingSpinner.jsx
```

### Role and data flow

An optional error string becomes an accessible warning. Otherwise the animated Lucide loader indicates an outstanding request. Charts and tables share this component.

### Imports and connections

lucide-react

### Opening lines

```
import { LoaderCircle } from "lucide-react";
```

```
export default function LoadingSpinner({ error }) {
```

```
  return error ? (
```

```
    <p role="alert">{error}</p>
```

```
  ) : (
```

### Try it

Reload the event table.

### Debugging

An endless spinner warrants checking Flask health.


## Chart renderer

```
frontend/src/components/Activity.jsx
```

### Role and data flow

Activity accepts period and title. useData fetches buckets. Recharts binds label to the x axis and value to bars. Empty series use text. ResponsiveContainer measures available width.

### Imports and connections

recharts  •  ../hooks/useData  •  ./LoadingSpinner

### Opening lines

```
import {
```

```
  BarChart,
```

```
  Bar,
```

```
  XAxis,
```

```
  YAxis,
```

### Try it

Open Analytics after recording events.

### Debugging

Charts need a nonzero parent width and numeric values.


## Settings form

```
frontend/src/components/Preferences.jsx
```

### Role and data flow

Preferences receives the saved object and a full-mode flag. change stages typed edits. save compares against the original snapshot and sends a partial PUT. A shorter retention window needs confirmation.

### Imports and connections

react  •  ../services/api  •  ../utils/format

### Opening lines

```
import { useState } from "react";
```

```
import { api } from "../services/api";
```

```
import { percent } from "../utils/format";
```

```
// Shared controls keep live monitoring and settings in sync with the same API.
```

```
export default function Preferences({ settings, full = false }) {
```

### Try it

Apply a new confidence value.

### Debugging

Check the server range message. Empty numeric fields block form submission.


## Account form

```
frontend/src/pages/Login.jsx
```

### Role and data flow

Login uses FormData for email and password, a visibility toggle and a busy state. submit calls api, passes a valid user to App or shows an error.

### Imports and connections

react  •  lucide-react  •  ../components/Sidebar  •  ../services/api

### Opening lines

```
import { useState } from "react";
```

```
import { Eye, EyeOff, ArrowRight, ShieldCheck } from "lucide-react";
```

```
import { Brand } from "../components/Sidebar";
```

```
import { api } from "../services/api";
```

```
export default function Login({ onLogin, error = "" }) {
```

### Try it

Use the locally created email.

### Debugging

A rejected login can mean the wrong database was initialized.


## Overview

```
frontend/src/pages/Dashboard.jsx
```

### Role and data flow

Dashboard combines shared stats with a separate recent alert query. It chooses an active feed or the labelled preview still. Links take the user to the workspace pages.

### Imports and connections

lucide-react  •  react-router-dom  •  ../hooks/useData  •  ../components/StatCard  •  ../components/Activity  •  ../components/AlertCard  •  ../components/VideoFeed  •  ../components/LoadingSpinner

### Opening lines

```
import {
```

```
  Camera,
```

```
  Radio,
```

```
  Users,
```

```
  Layers3,
```

### Try it

Click the preview to reach monitoring.

### Debugging

The still appears only when city.webm is registered and capture is idle.


## Session controls

```
frontend/src/pages/LiveMonitoring.jsx
```

### Role and data flow

The selected ID resolves to a configured camera. toggle asks permission for a webcam before POST, shows errors and calls refresh. Status drives the count and VideoFeed. Preferences exposes runtime settings.

### Imports and connections

react  •  lucide-react  •  react-router-dom  •  ../services/api  •  ../components/VideoFeed  •  ../components/Preferences

### Opening lines

```
import { useState } from "react";
```

```
import { Play, Square } from "lucide-react";
```

```
import { Link } from "react-router-dom";
```

```
import { api } from "../services/api";
```

```
import VideoFeed from "../components/VideoFeed";
```

### Try it

Start and stop the sample.

### Debugging

Wait for the loading state to clear and read the final source message.


## Review mode

```
frontend/src/pages/Alerts.jsx
```

### Role and data flow

Alerts passes workspace props to EventHistory with alerts enabled. This changes columns, URL, filtering and row actions without duplicating the table.

### Imports and connections

./EventHistory

### Opening lines

```
import EventHistory from "./EventHistory";
```

```
export default function Alerts(props) {
```

```
  return <EventHistory {...props} alerts />;
```

```
}
```

### Try it

Open Alerts and select pending.

### Debugging

Check notifications and stored events when the queue is empty.


## Filtered records

```
frontend/src/pages/EventHistory.jsx
```

### Role and data flow

filter updates query state and resets page. useData reads rows. act sends PATCH for review or confirms deletion and sends DELETE. Export uses the same encoded filters in a link.

### Imports and connections

react  •  lucide-react  •  ../utils/format  •  ../hooks/useData  •  ../services/api  •  ../components/LoadingSpinner

### Opening lines

```
import { useState } from "react";
```

```
import { Download, Trash2 } from "lucide-react";
```

```
import { timestamp, query, percent } from "../utils/format";
```

```
import { useData } from "../hooks/useData";
```

```
import { api } from "../services/api";
```

### Try it

Search for person and download CSV.

### Debugging

A date range or camera filter can exclude expected rows. Reset filters to inspect the full list.


## Five chart views

```
frontend/src/pages/Analytics.jsx
```

### Role and data flow

Analytics iterates a map of period names and titles. Each Activity instance fetches a series and renders it. Weekly labels are Mondays.

### Imports and connections

../components/Activity

### Opening lines

```
import Activity from "../components/Activity";
```

```
export default function Analytics() {
```

```
  return (
```

```
    <>
```

```
      <h1>Analytics</h1>
```

### Try it

Compare types with objects.

### Debugging

Motion contributes to type totals only.


## Input management

```
frontend/src/pages/CameraManagement.jsx
```

### Role and data flow

The form converts file consent and source type into a POST payload. send handles add, rename and removal, returning success for form reset. Active sources disable editing.

### Imports and connections

react  •  ../services/api  •  lucide-react

### Opening lines

```
import { useState } from "react";
```

```
import { api } from "../services/api";
```

```
import { Pencil, Trash2, Plus } from "lucide-react";
```

```
export default function CameraManagement({ cameras, current, refresh }) {
```

```
  const [kind, set] = useState("video"),
```

### Try it

Add a unique local label.

### Debugging

Only unregistered filenames appear. Stop the source before renaming.


## Preferences screen

```
frontend/src/pages/Settings.jsx
```

### Role and data flow

Settings passes full mode to Preferences. A separate panel reads retained event totals and links to Event history for storage management.

### Imports and connections

../components/Preferences  •  react-router-dom

### Opening lines

```
import Preferences from "../components/Preferences";
```

```
import { Link } from "react-router-dom";
```

```
export default function Settings({ settings, stats }) {
```

```
  return (
```

```
    <>
```

### Try it

Change sampling and apply.

### Debugging

If changes seem delayed compare with the settings GET response.


## Browser journey

```
frontend/tests/browser.js
```

### Role and data flow

Playwright opens Chrome, signs in with environment variables, starts the sample, captures real PNGs and checks review, export, mobile navigation and logout. A finally block closes Chrome.

### Imports and connections

playwright-core  •  node:assert/strict

### Opening lines

```
// Run against an isolated, empty demo database. Never opens a webcam.
```

```
import { chromium } from "playwright-core";
```

```
import assert from "node:assert/strict";
```

```
const browser = await chromium.launch({ channel: "chrome", headless: true });
```

```
try {
```

### Try it

Run npm run e2e against a temporary demo installation.

### Debugging

Use a clean database with the demo source first. Set DEMO_EMAIL and DEMO_PASSWORD in the test process.


## Node tests

```
frontend/tests/format.test.js
```

### Role and data flow

node:test and strict assertions check formatted scores, encoded filter text and UTC parsing. Inputs are examples without a backend.

### Imports and connections

node:test  •  node:assert/strict  •  ../src/utils/format.js

### Opening lines

```
import test from "node:test";
```

```
import assert from "node:assert/strict";
```

```
import { percent, query, timestamp } from "../src/utils/format.js";
```

```
test("motion has no confidence", () => {
```

```
  assert.equal(percent(null), "—");
```

### Try it

npm test

### Debugging

Run from frontend with a compatible Node version.


## Node package manifest

```
frontend/package.json
```

### Role and data flow

npm reads dependencies and scripts. Vite runs the server and build. React, Router, Lucide, Recharts and Inter support the interface. The testing scripts use Node and Playwright.

### Opening lines

```
{
```

```
  "name":"watchline-local","private":true,"version":"1.0.0","type":"module",
```

```
  "scripts":{"dev":"vite","build":"vite build","test":"node --test tests/*.test.js","e2e":"node
```

```
  "dependencies":{"react":"18.3.1","react-dom":"18.3.1","react-router-dom":"6.30.3","lucide-rea
```

```
  "devDependencies":{"vite":"6.4.3","@vitejs/plugin-react":"4.7.0","autoprefixer":"10.4.21","po
```

### Try it

npm run build

### Debugging

Run npm ci first.


## Dependency resolution

```
frontend/package-lock.json
```

### Role and data flow

npm generated this complete version and integrity map from package.json. npm ci installs its resolved dependency tree. It has no runtime functions.

### Opening lines

```
{
```

```
  "name": "watchline-local",
```

```
  "version": "1.0.0",
```

```
  "lockfileVersion": 3,
```

```
  "requires": true,
```

### Try it

npm ci

### Debugging

Regenerate with npm install only after deliberate dependency changes.


## CSS pipeline

```
frontend/postcss.config.js
```

### Role and data flow

The exported plugin map enables Tailwind and Autoprefixer when Vite reads CSS. The output is compiled browser styling.

### Imports and connections

Uses built-in JavaScript features or the browser API.

### Opening lines

```
export default { plugins: { tailwindcss: {}, autoprefixer: {} } };
```

### Try it

Run npm run build.

### Debugging

Verify both plugins are installed.


## Utility discovery

```
frontend/tailwind.config.js
```

### Role and data flow

The content patterns scan HTML, JS and JSX to discover required utilities. The exported configuration supplies them to Tailwind.

### Imports and connections

Uses built-in JavaScript features or the browser API.

### Opening lines

```
export default {
```

```
  content: ["./index.html", "./src/**/*.{js,jsx}"],
```

```
  theme: { extend: {} },
```

```
  plugins: [],
```

```
};
```

### Try it

Use a static utility class in a component.

### Debugging

A class name built dynamically may be missed by the scanner.


## Local development server

```
frontend/vite.config.js
```

### Role and data flow

defineConfig applies the React plugin, separates chart code for production and forwards /api to Flask. Port 5173 is fixed to match the local origin allowlist.

### Imports and connections

vite  •  @vitejs/plugin-react

### Opening lines

```
import { defineConfig } from "vite";
```

```
import react from "@vitejs/plugin-react";
```

```
export default defineConfig({
```

```
  build: {
```

```
    rollupOptions: {
```

### Try it

npm run dev

### Debugging

Stop competing services on port 5173 or 5050.


## Local launcher

```
scripts/start.py
```

### Role and data flow

Path locates the project. dashboard_running checks for an existing Watchline page on 5173. subprocess runs Flask with the current interpreter and Vite with Node. The wait loop checks server exits and finally blocks stop child processes.

### Dependencies

from pathlib import Path, import http.client, import subprocess, import sys

### Function inputs

dashboard_running()

### Opening lines

```
"""Start local services. Ctrl+C stops only processes started here."""
```

```
from pathlib import Path
```

```
import http.client
```

```
import subprocess
```

### Try it

python scripts/start.py

### Debugging

Check the activated interpreter and frontend/node_modules first.


## Model installation

```
scripts/download_model.py
```

### Role and data flow

urlopen reads the official release. hashlib checks its bytes against the expected SHA-256 before writing backend/models/yolov8n.pt. The detector expects this exact path.

### Dependencies

import hashlib, from pathlib import Path, from urllib.request import urlopen

### Function inputs

Executed from top to bottom as a script.

### Opening lines

```
"""Fetch the release used for testing. Never load arbitrary .pt files."""
```

```
import hashlib
```

```
from pathlib import Path
```

```
from urllib.request import urlopen
```

### Try it

python scripts/download_model.py

### Debugging

On a digest mismatch discard the response and verify the upstream release.


## Optional environment settings

```
.env.example
```

### Role and data flow

The template describes the database location override loaded by config.py. Defaults are usable without a copy.

### Opening lines

```
# Optional absolute SQLite path. Default is backend/instance/surveillance.db
```

```
# SURVEILLANCE_DB=/absolute/path/to/local.db
```

### Try it

Copy to .env and set SURVEILLANCE_DB.

### Debugging

Use an absolute writable path.


## Local exclusions

```
.gitignore
```

### Role and data flow

Git reads these patterns to keep local accounts, weights, dependencies, environment variables and temporary outputs out of commits.

### Opening lines

```
.venv/
```

```
.build/
```

```
.env
```

```
*.db*
```

```
backend/instance/
```

### Try it

Inspect ignored paths before publishing.

### Debugging

Ignore rules do not remove files already tracked.


## Example rows

```
sample_data/sample_events.json
```

### Role and data flow

This JSON document contains illustrative event fields and a warning. It is deliberately separate from database initialization and has no application imports.

### Opening lines

```
{
```

```
 "description":"Fictional examples for reading the schema only. Never imported into the dashboa
```

```
 "events":[{"camera_id":1,"camera_name":"Demo · City walk","event_type":"person","object_class"
```

```
}
```

### Try it

Compare the two examples with the events endpoint.

### Debugging

Do not confuse these fictional entries with test measurements.
