import os
import sys
import platform
from datetime import datetime
from typing import Dict, Any

class Diagnostics:
    """System diagnostics and health checks"""
    
    @staticmethod
    def run_full_diagnostic() -> Dict[str, Any]:
        """Run comprehensive system diagnostic"""
        results = {
            "timestamp": datetime.now().isoformat(),
            "system": Diagnostics._check_system(),
            "python": Diagnostics._check_python(),
            "dependencies": Diagnostics._check_dependencies(),
            "security": Diagnostics._check_security(),
            "storage": Diagnostics._check_storage(),
            "time": Diagnostics._check_time_sync()
        }
        
        return results
    
    @staticmethod
    def _check_system() -> Dict[str, Any]:
        """Check system information"""
        return {
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "hostname": platform.node()
        }
    
    @staticmethod
    def _check_python() -> Dict[str, Any]:
        """Check Python environment"""
        return {
            "executable": sys.executable,
            "path": sys.path,
            "argv": sys.argv,
            "stdout_encoding": sys.stdout.encoding
        }
    
    @staticmethod
    def _check_dependencies() -> Dict[str, Any]:
        """Check required dependencies"""
        dependencies = {
            "pyotp": False,
            "qrcode": False,
            "pillow": False,
            "cryptography": False
        }
        
        for dep in dependencies.keys():
            try:
                __import__(dep)
                dependencies[dep] = True
            except ImportError:
                pass
        
        return dependencies
    
    @staticmethod
    def _check_security() -> Dict[str, Any]:
        """Check security settings"""
        from .config_manager import ConfigManager
        config = ConfigManager()
        
        return {
            "auto_lock_enabled": config.get('security.auto_lock_timeout', 0) > 0,
            "auto_lock_timeout": config.get('security.auto_lock_timeout'),
            "encryption_enabled": os.path.exists("accounts.encrypted.json"),
            "config_file_secure": Diagnostics._check_file_permissions("auth_config.json")
        }
    
    @staticmethod
    def _check_storage() -> Dict[str, Any]:
        """Check storage status"""
        files = {
            "accounts_json": os.path.exists("accounts.json"),
            "accounts_encrypted": os.path.exists("accounts.encrypted.json"),
            "config_file": os.path.exists("auth_config.json"),
            "log_file": os.path.exists("auth_security.log")
        }
        
        if files["accounts_json"]:
            import json
            with open("accounts.json", 'r') as f:
                data = json.load(f)
                files["account_count"] = len(data.get('accounts', {}))
        
        return files
    
    @staticmethod
    def _check_time_sync() -> Dict[str, Any]:
        """Check time synchronization"""
        from .time_sync import TimeSyncChecker
        return TimeSyncChecker.check_time_sync()
    
    @staticmethod
    def _check_file_permissions(filename: str) -> bool:
        """Check if file has secure permissions"""
        if not os.path.exists(filename):
            return True
        
        import stat
        file_stat = os.stat(filename)
        # Check if file is readable by others
        return not bool(file_stat.st_mode & stat.S_IROTH)
    
    @staticmethod
    def print_diagnostic_report():
        """Print a comprehensive diagnostic report"""
        print("🔍 System Diagnostic Report")
        print("=" * 60)
        
        diagnostic = Diagnostics.run_full_diagnostic()
        
        # System info
        print("\n💻 System Information:")
        print(f"  Platform: {diagnostic['system']['platform']}")
        print(f"  Python: {diagnostic['system']['python_version']}")
        print(f"  Machine: {diagnostic['system']['machine']}")
        
        # Dependencies
        print("\n📦 Dependencies:")
        for dep, available in diagnostic['dependencies'].items():
            status = "✅" if available else "❌"
            print(f"  {status} {dep}")
        
        # Security
        print("\n🔐 Security:")
        security = diagnostic['security']
        print(f"  Auto-lock: {'✅' if security['auto_lock_enabled'] else '❌'} ({security['auto_lock_timeout']}s)")
        print(f"  Encryption: {'✅' if security['encryption_enabled'] else '❌'}")
        print(f"  Config secure: {'✅' if security['config_file_secure'] else '❌'}")
        
        # Storage
        print("\n💾 Storage:")
        storage = diagnostic['storage']
        print(f"  Accounts file: {'✅' if storage['accounts_json'] else '❌'}")
        print(f"  Encrypted file: {'✅' if storage['accounts_encrypted'] else '❌'}")
        if storage.get('account_count'):
            print(f"  Account count: {storage['account_count']}")
        
        # Time sync
        print("\n🕒 Time Synchronization:")
        time_sync = diagnostic['time']
        status_emoji = "✅" if time_sync['status'] in ['perfect', 'good'] else "❌"
        print(f"  Status: {status_emoji} {time_sync['message']}")
        print(f"  Difference: {time_sync['difference']:+.2f} seconds")