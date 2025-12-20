import os
import subprocess
import sys
import webbrowser
import time

def run_streamlit():
    subprocess.Popen([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "shop_demo.py",
        "--server.headless=true"
    ])

    time.sleep(3)
    webbrowser.open("http://localhost:8501")

if __name__ == "__main__":
    run_streamlit()
 