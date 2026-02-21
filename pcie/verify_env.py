import sys
import os
import subprocess

def verify_environment():
    print("--- Python Environment Check ---")
    print(f"Python Executable: {sys.executable}")
    print(sys.version)
    print("\n--- Path Configuration ---")
    for path in sys.path:
        print(f"PATH: {path}")

    print("\n--- Package Verification ---")
    packages = ['fastapi', 'uvicorn', 'pydantic', 'transformers', 'torch']
    for pkg in packages:
        try:
            m = __import__(pkg)
            print(f"[OK] {pkg} (version: {getattr(m, '__version__', 'unknown')})")
            print(f"     Location: {m.__file__}")
        except ImportError:
            print(f"[ERROR] {pkg} NOT FOUND")

    print("\n--- Recommendations ---")
    print("1. If packages are [ERROR], run: pip install -r requirements.txt")
    print(f"2. Ensure your IDE (VS Code/PyCharm) is using: {sys.executable}")

if __name__ == "__main__":
    verify_environment()
