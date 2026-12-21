# Installation and first monitoring session

## Prepare your laptop

### 1   Choose the software

Use a 64-bit laptop with 8 GB RAM and a few GB free. Download Python 3.11 from python.org/downloads and the Node.js 22 LTS line from nodejs.org. Node 20.19.6 also works for this build. A GPU, cloud account and separate database server are unnecessary.

On Windows, choose the Python installer option that adds Python to PATH. Install Node with npm enabled. On macOS, open the signed installers. If Python offers Install Certificates.command, run it for HTTPS downloads. Reopen your terminal after installing tools.

### 2   Open the root folder

Extract the ZIP into a writable folder. In VS Code use File → Open Folder and select the folder containing README.md. Choose Terminal → New Terminal. Use Command Prompt on Windows or a shell on macOS. Do not type the prompt symbols.

```
node --version
```

```
npm --version
```

Windows

```
py -3.11 --version
```

macOS

```
python3.11 --version
```

### 3   Check permissions

Only use sources you are allowed to process. The supplied video needs no webcam. Keep the database and exports out of shared folders. Installation downloads dependencies and weights. Local operation uses the files already installed.


## Create the environment

### Windows • Command Prompt

```
py -3.11 -m venv .venv
```

```
.venv\Scripts\activate.bat
```

For PowerShell use .\.venv\Scripts\Activate.ps1 instead. If scripts are disabled, use Command Prompt.

### macOS • Terminal

```
python3.11 -m venv .venv
```

```
source .venv/bin/activate
```

### Both systems • from the project root

The environment gives this project its own packages. In VS Code select its interpreter with Python: Select Interpreter.

```
python -m pip install --upgrade pip
```

On Windows or Linux, install the CPU build first to avoid downloading optional GPU packages.

```
python -m pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cpu
```

On macOS skip the previous command. Continue on all platforms.

```
python -m pip install -r backend/requirements.txt
```

```
python scripts/download_model.py
```

```
cd frontend
```

```
npm ci
```

```
cd ..
```

The downloader checks the official YOLOv8n release against the tested file digest. Never substitute untrusted weights. npm ci reads package-lock.json. Keep this terminal in the project root.


## Initialize and launch

### Local configuration

Defaults work without an environment file. For another database location, copy .env.example to .env and uncomment SURVEILLANCE_DB with an absolute writable path. Stop Flask before changing the location. Do not put passwords in this file.

### First start only

```
python -m flask --app backend/app.py auth init-admin
```

SQLite initializes automatically. Enter your own email and a unique password of 12–256 characters twice. The prompt hides your input. The command refuses to replace an existing account. The packaged database contains no credentials.

### Start both services

```
python scripts/start.py
```

Open http://127.0.0.1:5173 in Chrome. Sign in with the account you just created. Stop monitoring before exiting. Ctrl+C ends the services launched here. If the Watchline Vite server is already open, the launcher reuses it and leaves it running. On subsequent days reactivate .venv and run only the startup command.

### Alternative two-terminal launch

Terminal A, with the environment active

```
python backend/app.py
```

Terminal B, from the project root

```
cd frontend
```

```
npm run dev
```

Use a single Flask process. The browser talks to Vite on port 5173, which forwards /api to 127.0.0.1 port 5050. The backend creates a new session key on restart, so sign in again.


## Demonstrate and verify

### Sample mode

Choose Live monitoring → Demo · City walk → Start monitoring. Give the first model load time. Watch the frame counter change and check labels, confidence and current people. The clip ends automatically. Start again for another pass. A new session begins fresh cooldowns.

Open Alerts to review an estimate. Search Event history for person, export CSV and inspect Analytics. The preview on the idle dashboard is a still from the bundled clip. No fictional example records are imported.

### Another file

Place your own trusted WebM, MP4, M4V, AVI or MOV directly in sample_data/videos. Under Cameras choose Authorized video, select its filename, supply a unique name, confirm permission and add it. A supported extension does not guarantee codec support.

### Webcam • manual check

Obtain participant consent first. Under Cameras register Local webcam, index 0 and a label. Select it in Live monitoring, click Start and decline once. Verify no capture. Start again, confirm permission and grant the OS prompt for Python or Terminal. Show a consenting participant or bottle. Stop and verify the device indicator turns off and another application can open it.

### Repeat tests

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

The real-video test skips if the model is absent. Frontend build output goes to dist. Use the local development server for the API proxy.


## Troubleshooting

### No compatible package

Check Python 3.11, a 64-bit interpreter and available disk space. The system Python and the activated interpreter can differ. Check the exact executable below. Retry interrupted downloads on a reliable connection.

```
python -c "import sys; print(sys.executable)"
```

### Cannot sign in

Check that the CLI and server use the same database. For a forgotten password preserve the old database privately and initialize a separate empty path in .env. This creates a new installation without transferring history.

### Connection refused or browser errors

Visit http://127.0.0.1:5050/api/health and expect an ok flag. Stop an old copy using Ctrl+C if a port is busy. Restart from the root and use the exact browser address. A Vite preview server alone has no configured Flask proxy.

### No frames

Check the Flask terminal. Re-run the model downloader for missing weights. Close competing camera apps and check OS camera permissions. A webcam may have a different local index. For a black video, try the bundled WebM or a locally re-encoded file. A disconnected dashboard times out after about 30 seconds between worker iterations.

### Slow or empty results

Select 320 px and process every 5th frame. Lower the threshold gradually if people are missed. Raise it for too many weak boxes. Check storage, notifications, review filters, cooldown and date settings. Repeated motion can come from changing light. No measured frame rate is guaranteed.
