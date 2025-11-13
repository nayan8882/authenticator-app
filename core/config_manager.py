import json
import os
from typing import Dict, Any, Optional

class ConfigManager:
    """Manage application configuration with validation"""
    
    DEFAULTS = {
        "version": "1.0",
        "security": {
            "auto_lock_timeout": 300,  # 5 minutes
            "max_login_attempts": 3,
            "password_min_strength": "moderate",
            "backup_reminder_days": 7
        },
        "appearance": {
            "show_timer": True,
            "refresh_interval": 1
        },
        "backup": {
            "auto_backup": False,
            "backup_location": "./backups"
        }
    }
    
    def __init__(self, config_file: str = "auth_config.json"):
        # Ensure config_file has a proper path
        if not config_file:
            config_file = "auth_config.json"
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration with validation"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    user_config = json.load(f)
                return self._merge_with_defaults(user_config)
        except Exception as e:
            print(f"⚠️  Error loading config: {e}. Using defaults.")
        
        return self.DEFAULTS.copy()
    
    def _merge_with_defaults(self, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user config with defaults"""
        config = self.DEFAULTS.copy()
        
        def deep_merge(default: Dict, user: Dict):
            for key, value in user.items():
                if isinstance(value, dict) and key in default and isinstance(default[key], dict):
                    deep_merge(default[key], value)
                else:
                    default[key] = value
        
        deep_merge(config, user_config)
        return config
    
    def save_config(self):
        """Save configuration to file"""
        try:
            # Ensure directory exists
            config_dir = os.path.dirname(self.config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
            
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error saving config: {e}")
            return False
    
    def get(self, key: str, default=None) -> Any:
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config = self.config
        
        try:
            # Navigate to the parent level
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                elif not isinstance(config[k], dict):
                    config[k] = {}
                config = config[k]
            
            # Set the value
            config[keys[-1]] = value
            return self.save_config()
        except Exception as e:
            print(f"❌ Error setting config: {e}")
            return False
    
    def validate_security_settings(self) -> bool:
        """Validate security settings"""
        timeout = self.get('security.auto_lock_timeout')
        if timeout < 30:
            print("⚠️  Auto-lock timeout is very short (< 30 seconds)")
            return False
        return True