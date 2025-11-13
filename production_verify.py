#!/usr/bin/env python3
"""
Final verification before production use
"""

import os
import sys
import importlib

def verify_production_readiness():
    """Verify everything is ready for production"""
    
    print("🔍 Production Readiness Verification")
    print("=" * 50)
    
    # Check essential files
    essential_files = [
        "core/models.py", "core/totp.py", "core/utils.py", "core/crypto.py",
        "storage/base.py", "storage/json_storage.py", "storage/encrypted_json_storage.py",
        "cli/commands.py", "cli/interface.py", "cli/main.py",
        "auth_cli.py", "requirements.txt"
    ]
    
    print("\n📁 Essential files check:")
    all_files_ok = True
    for file_path in essential_files:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ MISSING: {file_path}")
            all_files_ok = False
    
    # Check dependencies
    print("\n📦 Dependencies check:")
    dependencies = ["pyotp", "qrcode", "PIL", "cryptography"]
    for dep in dependencies:
        try:
            importlib.import_module(dep if dep != "PIL" else "PIL.Image")
            print(f"   ✅ {dep}")
        except ImportError:
            print(f"   ❌ {dep} not installed")
            all_files_ok = False
    
    # Check CLI functionality
    print("\n⚙️  Basic functionality check:")
    try:
        from core.totp import TOTPGenerator
        from storage.json_storage import JSONStorage
        
        # Test TOTP generation
        secret = TOTPGenerator.generate_secret()
        code = TOTPGenerator.generate_code(secret)
        print(f"   ✅ TOTP generation working")
        
        # Test storage
        storage = JSONStorage()
        print(f"   ✅ Storage system working")
        
    except Exception as e:
        print(f"   ❌ Functionality test failed: {e}")
        all_files_ok = False
    
    # Check for test data
    print("\n🧹 Test data check:")
    test_files = [
        "accounts.json", "accounts.encrypted.json", 
        "auth_config.json", "auth_security.log"
    ]
    
    test_data_found = False
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"   ⚠️  Test data present: {file_path}")
            test_data_found = True
    
    if not test_data_found:
        print("   ✅ No test data found")
    
    print("\n" + "=" * 50)
    if all_files_ok:
        print("🎉 PRODUCTION READY!")
        print("   You can now safely remove test data and start fresh.")
    else:
        print("❌ NOT READ FOR PRODUCTION")
        print("   Please fix the issues above before proceeding.")

if __name__ == "__main__":
    verify_production_readiness()