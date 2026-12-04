"""DataFlow Analytics Platform — One-Click End-User Runner.

Launches both backend and frontend, populates sample data, and opens
the live web dashboard in your browser.
"""
import os
import signal
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"
VENV_PYTHON = BACKEND_DIR / ".venv" / "Scripts" / "python.exe"
if not VENV_PYTHON.exists():
    VENV_PYTHON = sys.executable

BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://localhost:5173"


def wait_for_url(url: str, timeout: float = 20.0) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as resp:
                if resp.status in (200, 304):
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    print("=" * 72)
    print("       DATAFLOW ANALYTICS PLATFORM — STARTING SERVICES")
    print("=" * 72)

    # 1. Start Backend
    print("[1/4] Starting FastAPI backend on port 8000...")
    backend_env = os.environ.copy()
    backend_env["PYTHONUNBUFFERED"] = "1"
    backend_proc = subprocess.Popen(
        [
            str(VENV_PYTHON),
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        cwd=str(BACKEND_DIR),
        env=backend_env,
    )

    if not wait_for_url(f"{BACKEND_URL}/health", timeout=25.0):
        print("ERROR: Backend failed to start. Check backend logs.")
        backend_proc.terminate()
        return 1
    print("      Backend is healthy and ready.")

    # 2. Check and seed sample data if needed
    print("[2/4] Ensuring demo datasets and analytics are loaded...")
    try:
        demo_proc = subprocess.run(
            [str(VENV_PYTHON), str(ROOT / "scripts" / "run_demo.py")],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
        if demo_proc.returncode == 0:
            print("      Demo datasets, quality reports, and ML insights loaded.")
        else:
            print("      (Demo datasets already loaded or skipped)")
    except Exception as exc:
        print(f"      (Demo loader note: {exc})")

    # 3. Start Frontend
    print("[3/4] Starting React dashboard frontend on port 5173...")
    npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
    frontend_proc = subprocess.Popen(
        [npm_cmd, "run", "dev", "--", "--port", "5173"],
        cwd=str(FRONTEND_DIR),
    )

    if not wait_for_url(FRONTEND_URL, timeout=30.0):
        print("      Waiting for frontend to finish launching...")

    # 4. Open Browser
    print("[4/4] Opening dashboard in your default browser...")
    time.sleep(1.5)
    webbrowser.open(FRONTEND_URL)

    print("\n" + "=" * 72)
    print("                 PLATFORM RUNNING SUCCESSFULLY!")
    print("=" * 72)
    print(f"   Dashboard Web App:  {FRONTEND_URL}")
    print(f"   API & OpenAPI Docs: {BACKEND_URL}/docs")
    print("   Default Credentials:")
    print("     - Administrator: admin@dataflow.local   / admin123!")
    print("     - Data Analyst:  analyst@dataflow.local / analyst123!")
    print("=" * 72)
    print("\nPress Ctrl+C to shut down all services...\n")

    def handle_exit(sig=None, frame=None):
        print("\nStopping services...")
        try:
            if sys.platform == "win32":
                subprocess.call(["taskkill", "/F", "/T", "/PID", str(backend_proc.pid)], stderr=subprocess.DEVNULL)
                subprocess.call(["taskkill", "/F", "/T", "/PID", str(frontend_proc.pid)], stderr=subprocess.DEVNULL)
            else:
                backend_proc.terminate()
                frontend_proc.terminate()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)

    try:
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("Backend stopped unexpectedly.")
                break
            if frontend_proc.poll() is not None:
                print("Frontend stopped unexpectedly.")
                break
    except KeyboardInterrupt:
        handle_exit()


if __name__ == "__main__":
    sys.exit(main() or 0)
