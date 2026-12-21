"""Start local services. Ctrl+C stops only processes started here."""

from pathlib import Path
import http.client
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
ui = root / "frontend"
vite = ui / "node_modules/vite/bin/vite.js"


def dashboard_running():
    """Recognize an already open Watchline dev server without following redirects."""
    connection = http.client.HTTPConnection("127.0.0.1", 5173, timeout=2)
    try:
        connection.request("GET", "/")
        html = connection.getresponse().read(8192).decode("utf-8", errors="replace")
        return (
            "<title>Watchline · Local monitoring</title>" in html
            and "/@vite/client" in html
        )
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


if not vite.is_file():
    raise SystemExit("Run npm ci in frontend first.")
existing = dashboard_running()
if existing:
    print("Using the open Watchline dashboard at http://127.0.0.1:5173")
processes = []
try:
    processes.append(subprocess.Popen([sys.executable, "backend/app.py"], cwd=root))
    if not existing:
        processes.append(subprocess.Popen(["node", str(vite)], cwd=ui))
    while all(p.poll() is None for p in processes):
        try:
            processes[0].wait(timeout=1)
        except subprocess.TimeoutExpired:
            continue
    raise SystemExit(
        "A service exited. Check the messages above and ports 5050 and 5173."
    )
except KeyboardInterrupt:
    pass
finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()
        process.wait()
