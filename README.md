# Watchline · AI-Based Smart Surveillance System

A single-laptop teaching project using Python, OpenCV, YOLOv8n, Flask, SQLite and React. Start with the supplied city clip. No webcam, paid API or dedicated GPU is required for the demonstration.

![Dashboard with a sample street scene](docs/screenshots/dashboard.png)

## First run

Extract the ZIP and open the folder containing this file in VS Code. Use Python 3.11, Node.js and npm. The [installation guide](docs/installation_guide.pdf) covers setup from zero. Commands start at the project root.

**macOS**

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

**Windows Command Prompt**

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cpu
```

**Then on either platform**

```sh
python -m pip install -r backend/requirements.txt
python scripts/download_model.py
cd frontend
npm ci
cd ..
python -m flask --app backend/app.py auth init-admin
python scripts/start.py
```

Enter your own email and a unique 12–256 character password at the hidden prompts. There are no default credentials. Initialization creates a database if absent and seeds one demo source. The optional .env.example shows how to configure another database location. No .env is required.

Open [Watchline](http://127.0.0.1:5173). Choose **Live monitoring → Demo · City walk → Start monitoring**. Wait for the first model load. The clip ends automatically. Click Start again to replay. Use Stop before leaving, sign out and press Ctrl+C in the launcher terminal. Any already-open Watchline Vite process remains under its original terminal's control.

On later runs activate the environment and run `python scripts/start.py`. To run separately use `python backend/app.py` and `npm run dev` from frontend in another terminal. Check [the public health endpoint](http://127.0.0.1:5050/api/health) if the dashboard cannot connect. Use one local Flask process and the Vite proxy. Do not publish the development services.

## What the numbers mean

- **Visible people** counts accepted person boxes in the current sampled frame. **Events** counts retained records. Neither number counts distinct visitors.
- Person, chair, bottle, backpack and laptop are enabled. Motion compares successive grayscale images. Motion has no class confidence.
- Each source session stores at most one event per class per interval. The default interval is 10 seconds. Stopping and starting resets it. One optional pending alert links to each saved event.
- Start at 416 px and every third frame. Try 320 px and every fifth frame on a busy CPU. A lower motion area increases sensitivity. Weak light, occlusion, camera shake and rapid changes can mislead the system.
- Hourly activity covers today, daily activity covers seven days and weekly activity covers eight Monday-start weeks. Dates follow the laptop. Database and CSV timestamps are UTC. Category totals exclude motion.
- The latest JPEG stays in memory. Turning off metadata storage stops new events and alerts. Shortening retention prunes expired entries. Exports, original videos and screenshots are separate files. SQLite is unencrypted.

## Authorized sources

Use **Cameras** to register local webcam index 0 or another local index. Registration does not open the device. Get consent from everyone visible and explicitly allow the start request and OS prompt. Test denial, live capture, Stop and release as described in the [test report](docs/test_report.pdf). Closing the last dashboard stops status polling. A worker checks for a missing heartbeat after 30 seconds, subject to device response time.

For another trusted clip, copy it directly to `sample_data/videos`, choose its filename and confirm authorization. No network camera discovery is included. There is no identification, face recognition, cross-camera tracking or threat assessment. Review all estimates yourself.

## Project map

| Path | Contents |
| --- | --- |
| backend/ai | OpenCV capture, frame differences, CPU inference, visible count |
| backend/routes | Account, monitoring, camera, event, settings and chart endpoints |
| backend/services | Interval and alert rules |
| backend/schema.sql, backend/database.py | Schema, transactions, initialization and retention |
| backend/instance/surveillance.db | Clean initialized SQLite database in the archive |
| backend/models | Download destination created by the model script |
| frontend/src | React routes, components, polling, fetch client and CSS |
| backend/tests, frontend/tests | Pytest, Node and Playwright checks |
| sample_data | Authorized sample and standalone fictional JSON examples, never imported |
| scripts | Model installation and server launcher |
| docs, presentation | PDFs, editable Markdown, diagrams, screenshots and PowerPoint |

## Repeat the tests

With the Python environment active and weights installed, run these commands from the root.

```sh
cd backend
python -m pytest -v
cd ../frontend
npm test
npm run build
```

The real-video tests skip if weights are absent. Browser testing additionally requires Google Chrome. Use a disposable project copy and a separate empty database. Initialize a test account, start both servers, set DEMO_EMAIL and DEMO_PASSWORD in the test shell to the disposable credentials and run `npm run e2e` in frontend. It changes review state and writes screenshots. Never use a personal database for this test.

The Intel Mac run passed 12 backend tests, 3 frontend tests, a Chrome journey, the production build and the launcher health check. Physical webcam operation, other operating systems, sustained CPU performance and accuracy on a labelled dataset remain unverified. See [test details](docs/test_report.md).

## Study and submission

- [Academic project report](docs/project_report.pdf) with fillable templates and [editable text](docs/project_report.md)
- [Installation](docs/installation_guide.pdf), [beginner guide](docs/beginner_guide.pdf) and [source walkthrough](docs/source_code_explanation.pdf)
- [Database](docs/database_documentation.pdf), [API reference](docs/api_documentation.pdf) and [test report](docs/test_report.pdf)
- [84 viva questions and timed scripts](docs/viva_questions.pdf) and [18-slide presentation](presentation/project_presentation.pptx)
- [Diagrams](docs/diagrams) and [real screenshots](docs/screenshots)

Personalize the templates, document assistance and verify the project yourself before submission. No institutional endorsement is implied.

## Assets and dependencies

The bundled clip is Coverr’s [Big City Life.webm](https://commons.wikimedia.org/wiki/File:Big_City_Life.webm), released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). It is renamed city.webm. The dashboard preview is its first frame. The example screenshot and test records are independent of the distributed database.

The ZIP omits virtual environments, npm dependencies, caches, compiled output and weights. The installer fetches [Ultralytics YOLOv8n](https://docs.ultralytics.com/models/yolov8/) from the official v8.3.0 assets release and checks the tested SHA-256 digest. Treat model files as trusted software. Consult the [Ultralytics licence information](https://www.ultralytics.com/license) and individual dependency licences before redistribution or reuse.
