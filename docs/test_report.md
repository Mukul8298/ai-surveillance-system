# Software verification and test results

## Verification record

### 21 December 2026   /   Intel Mac, local CPU

Python 3.11.18, Pytest 8.4.2, Torch 2.2.2, OpenCV 4.10.0.84 and Ultralytics 8.3.228. Frontend used Node 20.19.6, npm 11.12.1, Vite 6.4.3 and headless Google Chrome via Playwright. The official model download command completed with its expected checksum.

### Passed

Backend suite completed with 12 passes in 55.14 seconds. Three Node unit tests passed. One browser walkthrough passed. The Vite production build succeeded after React and Recharts were separated into different bundles. These elapsed times describe test execution, not inference speed.

### Failed or skipped in the final runs

No failed or skipped cases in those suites. Early package downloads timed out. Retries completed. A first build emitted a bundle size warning. The final build completed without that warning. An initial launcher check found 5173 occupied. After adding reuse of the existing Watchline Vite process, the launcher served the page and proxied health request successfully.

### Outside this test run

No physical webcam activation, OS permission dialog, real hardware disconnect, Windows or Linux installation, accuracy benchmark, sustained load test or long-term retention soak. No claim about precision, recall, FPS or RAM on another machine follows from these checks.

### Data isolation

The backend suite uses temporary SQLite files. The browser uses a separate generated administrator and a clean demo database. The distributed database has no users, events or alerts. SQLite integrity_check returned ok.


## Flask checks • 1

### PASS    test_initialize

Initialize twice, verify integrity and foreign keys, one demo source.

### PASS    test_session

Reject anonymous access and a wrong password. Accept valid login, then invalidate browser access on logout.

### PASS    test_access

Check unapproved origin, JSON requirement, bad ID, idle stream, malformed date and negative page.

### PASS    test_sources_and_consent

Register, rename and remove a local webcam without opening it. Reject a duplicate, missing consent and unlisted files. Re-register an authorized clip.

### PASS    test_motion_and_count

Use unchanged and changed NumPy frames. Count two person labels alongside one chair.

### PASS    test_interval_alerts_and_stats

At 0, 1, 9 and 10 seconds, retain six events across three classes. Check best score, review update, event cascade and camera removal.


## Flask checks • 2

### PASS    test_filters_analytics_csv

Check filtered page two, historical end date, CSV rows and all five aggregate totals.

### PASS    test_storage

Reject bad resolution. Check disabled storage, suppressed notifications and expired row removal.

### PASS    test_unavailable_release

Use a simulated unavailable capture. Confirm release and readable error state.

### PASS    test_real_video

Load local YOLOv8n, decode City walk, reject a second start, find a person, read JPEG bytes, confirm event and stop.

### PASS    test_video_end

Process the real clip at 320 px with every fifteenth frame. Confirm natural end, cleared JPEG and zero active sources.

### PASS    test_missing_file

Use an empty video directory. Confirm a missing-file message and idle worker.


## Frontend and reproduction

### PASS   Node unit tests

The confidence formatter distinguishes an absent score from a percentage. Filter serialization encodes special characters and excludes empty inputs. SQLite UTC strings produce a valid local display.

### PASS   Browser journey

The test captured login, live monitoring, dashboard, alerts, event history, analytics, cameras, settings and a mobile dashboard. It toggled the password field, started the default clip, waited for actual stream pixels, stopped, reviewed an alert, searched for person, downloaded events.csv, checked mobile width at 390 px and signed out. No uncaught page error was recorded. Visiting a page alone does not test every control on it.

### PASS   Production build

The final Vite build completed in 25.37 seconds. Output included separate application, React and chart chunks. The browser journey used the Vite development proxy. Production hosting is outside scope.

### Repeat from the root with .venv active

```
cd backend
```

```
python -m pytest -v
```

```
cd ../frontend
```

```
npm test
```

```
npm run build
```

For the browser test use a separate copy and empty database. Initialize an administrator, start both servers, set DEMO_EMAIL and DEMO_PASSWORD for the test terminal to match the disposable account, then run npm run e2e from frontend with Chrome installed. This overwrites screenshots and changes the test database. Never use a personal account for this step.


## Manual acceptance checklist

### Untested   /   webcam permissions

Register index 0 after participants consent. Decline the first Start prompt. Verify no new worker or OS activity. Start again and allow the device. Expect a live image and increasing processed-frame count. Note the device, OS, permission outcome and relevant message.

### Untested   /   webcam release

Stop capture and verify that the device indicator switches off. Open a different authorized camera application to confirm release. Repeat with logout. A mock release assertion is narrower than this physical check.

### Untested   /   interruption

With an external webcam, disconnect the device during a consenting test. Record how long its driver takes to return. Check the message and inactive status. Confirm a fresh session can start.

### Future measurement

For a labelled, authorized set, count correct matches, missed annotations and extra predictions per class with a declared overlap rule. Report precision and recall alongside inference resolution, sample interval and hardware. Separate parameter selection from the final evaluation.

Tester  [Enter here]
Test date  [Enter here]
Hardware  [Enter here]
Notes  [Enter here]