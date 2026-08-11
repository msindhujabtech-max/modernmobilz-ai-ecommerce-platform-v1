#!/usr/bin/env python3
"""
Quick Setup Script - Install Flask and run PostgreSQL Web UI
"""
import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and show progress"""
    print(f"\n📥 {description}...")
    try:
        subprocess.check_call(cmd, shell=True)
        print(f"✅ {description} - Done!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed!")
        print(f"   Error: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("🚀 PostgreSQL Web UI - Quick Setup")
    print("="*70)
    
    # Install Flask
    if not run_command(
        f"{sys.executable} -m pip install flask",
        "Installing Flask"
    ):
        print("\n❌ Failed to install Flask")
        return False
    
    print("\n" + "="*70)
    print("✅ Setup Complete!")
    print("="*70)
    print("\n🌐 Starting PostgreSQL Web UI...\n")
    
    # Start the web UI
    os.system(f"{sys.executable} postgres_web_ui.py")

if __name__ == "__main__":
    main()
