import time
import threading
from typing import Optional, Callable

class AutoLockManager:
    """Manage automatic locking of the application"""
    
    def __init__(self, timeout: int = 300):  # 5 minutes default
        self.timeout = timeout
        self.last_activity = time.time()
        self.locked = False
        self.callback: Optional[Callable] = None
        self._timer: Optional[threading.Timer] = None
    
    def set_callback(self, callback: Callable):
        """Set callback to call when auto-lock triggers"""
        self.callback = callback
    
    def update_activity(self):
        """Update last activity time and reset timer"""
        self.last_activity = time.time()
        self._reset_timer()
    
    def _reset_timer(self):
        """Reset the auto-lock timer"""
        if self._timer:
            self._timer.cancel()
        
        self._timer = threading.Timer(self.timeout, self._lock)
        self._timer.daemon = True
        self._timer.start()
    
    def _lock(self):
        """Lock the application"""
        self.locked = True
        if self.callback:
            self.callback()
        
        # Clear any sensitive data from memory
        from .memory_guard import MemoryGuard
        MemoryGuard.clear_sensitive_data()
        
        print("\n🔒 Application auto-locked due to inactivity")
    
    def unlock(self, password: str) -> bool:
        """Unlock the application"""
        # In a real implementation, verify password against stored hash
        if password:  # Simple check for demo
            self.locked = False
            self.update_activity()
            print("✅ Application unlocked")
            return True
        return False
    
    def is_locked(self) -> bool:
        """Check if application is locked"""
        return self.locked
    
    def set_timeout(self, timeout: int):
        """Set auto-lock timeout in seconds"""
        self.timeout = timeout
        self.update_activity()