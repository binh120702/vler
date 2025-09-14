#!/usr/bin/env python3
"""
Launcher script for the Vietnamese Legal NER Streamlit UI
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit application."""
    print("🚀 Starting Vietnamese Legal NER Streamlit UI...")
    print("📝 Make sure you have installed all dependencies: pip install -r requirements.txt")
    print("🔑 You'll need an OpenAI API key to use the application")
    print("🌐 The app will open in your default browser")
    print("-" * 60)
    
    # Check if streamlit is installed
    try:
        import streamlit
        print(f"✅ Streamlit version: {streamlit.__version__}")
    except ImportError:
        print("❌ Streamlit not found. Please install it with: pip install streamlit")
        sys.exit(1)
    
    # Launch the app
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error launching application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
