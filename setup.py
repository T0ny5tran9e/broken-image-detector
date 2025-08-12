import os
import subprocess
import sys

def main():
    # Create virtual environment if not exists
    if not os.path.exists(".venv"):
        subprocess.check_call([sys.executable, "-m", "venv", ".venv"])
        print("Virtual environment created: .venv")

    # Activate venv and install requirements
    pip_path = os.path.join(".venv", "Scripts", "pip.exe") if os.name == "nt" else os.path.join(".venv", "bin", "pip")
    subprocess.check_call([pip_path, "install", "-r", "requirements.txt"])
    print("Requirements installed.")

    # Install Playwright browsers
    playwright_path = os.path.join(".venv", "Scripts", "playwright.exe") if os.name == "nt" else os.path.join(".venv", "bin", "playwright")
    subprocess.check_call([playwright_path, "install"])
    print("Playwright browsers installed.")

    # Write a marker file to indicate setup is done
    with open(".setup_done", "w") as f:
        f.write("ok")

if __name__ == "__main__":
    main()