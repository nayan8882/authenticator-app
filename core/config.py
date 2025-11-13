import json
import os
from typing import Dict, Any

class ConfigManager:
    """Manage application configuration"""
    
    def __init__(self, config_file: str = "auth_config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            "version": "1.0",
            "storage_type": "json",  # or "encrypted"
            "auto_lock": False,
            "backup_reminder_days": 7,
            "last_backup": None
        }
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.config[key] = value
        self.save_config()
    
    def is_encryption_enabled(self) -> bool:
        """Check if encryption is enabled"""
        return self.config.get("storage_type") == "encrypted"