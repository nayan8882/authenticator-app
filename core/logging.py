import logging
import sys
from datetime import datetime
from typing import Optional

class SecurityLogger:
    """Security-focused logging"""
    
    def __init__(self, log_file: str = "auth_security.log"):
        self.logger = logging.getLogger('authenticator_security')
        self.logger.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Create console handler (errors only)
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(logging.WARNING)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log_account_added(self, account_name: str, issuer: str):
        """Log when account is added"""
        self.logger.info(f"Account added: {issuer} - {account_name}")
    
    def log_account_accessed(self, account_name: str, issuer: str):
        """Log when account is accessed"""
        self.logger.info(f"Account accessed: {issuer} - {account_name}")
    
    def log_account_deleted(self, account_name: str, issuer: str):
        """Log when account is deleted"""
        self.logger.warning(f"Account deleted: {issuer} - {account_name}")
    
    def log_export_operation(self, filename: str, account_count: int):
        """Log export operations"""
        self.logger.info(f"Export operation: {filename} ({account_count} accounts)")
    
    def log_import_operation(self, filename: str, account_count: int):
        """Log import operations"""
        self.logger.info(f"Import operation: {filename} ({account_count} accounts)")
    
    def log_security_event(self, event: str, severity: str = "INFO"):
        """Log general security events"""
        if severity == "WARNING":
            self.logger.warning(f"Security event: {event}")
        elif severity == "ERROR":
            self.logger.error(f"Security event: {event}")
        else:
            self.logger.info(f"Security event: {event}")
    
    def log_failed_login_attempt(self):
        """Log failed login attempts"""
        self.logger.warning("Failed login attempt")

# Global logger instance
security_logger = SecurityLogger()