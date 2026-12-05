"""Create a project-local environment, sync requirements, and open Streamlit."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
STAMP = ENV / ".retail_requirements.sha256"

def run(args):
    subprocess.run([str(a) for a in args], cwd=ROOT, check=True)

def main():
    if not (3, 11) <= sys.version_info[:2] <= (3, 13):
        raise RuntimeError("Use Python 3.11, 3.12 or 3.13.")
    if not PYTHON.is_file() or subprocess.run([str(PYTHON), "-c", "import sys; assert (3,11)<=sys.version_info[:2]<=(3,13)"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        print("Creating project virtual environment...", flush=True)
        venv.EnvBuilder(with_pip=True).create(str(ENV))
    digest = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    previous = STAMP.read_text().strip() if STAMP.is_file() else ""
    ready = previous == digest and subprocess.run([str(PYTHON), "-c", "import streamlit,pandas,plotly,sklearn,pyarrow,python_calamine"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not ready:
        print("Installing required libraries (internet required)...", flush=True)
        run([PYTHON, "-m", "pip", "install", "--upgrade", "pip"])
        run([PYTHON, "-m", "pip", "install", "-r", REQUIREMENTS])
        run([PYTHON, "-m", "pip", "check"])
        STAMP.write_text(digest, encoding="utf-8")
    else:
        print("Dependencies already installed. Starting immediately...", flush=True)
    print("Launching dashboard. Keep this window open; press Ctrl+C to stop.", flush=True)
    run([PYTHON, "-m", "streamlit", "run", "dashboard/app.py", "--server.address", "127.0.0.1", "--server.headless", "false", "--browser.gatherUsageStats", "false"])

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"\nSetup or launch failed: {exc}", file=sys.stderr)
        sys.exit(1)
