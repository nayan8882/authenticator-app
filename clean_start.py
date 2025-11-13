#!/usr/bin/env python3
"""
Clean start script - remove all data and start fresh
"""

import os
import shutil

def clean_start():
    """Remove all data files and start fresh"""
    print("🧹 Starting fresh...")
    
    files_to_remove = [
        "accounts.json",
        "accounts.encrypted.json", 
        "auth_config.json",
        "auth_security.log",
    ]
    
    patterns_to_remove = [
        "*_qr.png",
        "*_qrcode.png",
        "backup_*.json",
        "backup_*.txt",
    ]
    
    directories_to_remove = [
        "__pycache__",
        "core/__pycache__",
        "storage/__pycache__",
        "cli/__pycache__", 
        "mobile/__pycache__",
        "tests/__pycache__",
    ]
    
    # Remove files
    for file in files_to_remove:
        if os.path.exists(file):
            os.remove(file)
            print(f"✅ Removed: {file}")
    
    # Remove directories
    for directory in directories_to_remove:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            print(f"✅ Removed: {directory}")
    
    # Remove .pyc files
    import glob
    for pyc in glob.glob("**/*.pyc", recursive=True):
        os.remove(pyc)
        print(f"✅ Removed: {pyc}")
    
    print("\n🎉 Clean start complete!")
    print("You can now run: python auth_cli.py setup")

if __name__ == "__main__":
    confirm = input("This will remove ALL your accounts and data. Continue? (yes/NO): ")
    if confirm.lower() == 'yes':
        clean_start()
    else:
        print("Clean start cancelled.")