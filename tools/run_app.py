"""Start the app for learning, with the tester tools switched on.

    python tools/run_app.py                 the normal build
    python tools/run_app.py --bugs          the build with planted bugs
    python tools/run_app.py --port 8001     if port 8000 is busy

Then open http://127.0.0.1:8000 and click "Tester tools". Stop the app with Ctrl+C.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bugs", action="store_true", help="switch on the planted bugs")
    parser.add_argument("--port", default="8000")
    options = parser.parse_args()

    env = {**os.environ, "TESTER_TOOLS": "1", "PLANTED_BUGS": "1" if options.bugs else "0"}
    print(f"Open http://127.0.0.1:{options.port}  (stop with Ctrl+C)")
    command = [sys.executable, "-m", "uvicorn", "app.api.main:app", "--reload", "--port", options.port]
    try:
        sys.exit(subprocess.run(command, cwd=ROOT, env=env).returncode)
    except KeyboardInterrupt:
        pass
