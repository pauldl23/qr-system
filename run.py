"""Single-command launcher for the Viva x Robust backend API and frontend server."""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def main() -> None:
    backend_proc = subprocess.Popen(
        [sys.executable, str(ROOT_DIR / "backend" / "app.py")],
        cwd=str(ROOT_DIR),
    )
    frontend_proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5500"],
        cwd=str(ROOT_DIR),
    )

    print("Backend API running at: http://127.0.0.1:5000")
    print("Frontend running at:    http://127.0.0.1:5500/frontend/index.html")
    print("Press Ctrl+C to stop both servers.")

    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("\nStopping servers...")
    finally:
        for proc in (backend_proc, frontend_proc):
            if proc.poll() is None:
                proc.terminate()


if __name__ == "__main__":
    main()
