import argparse
import sys
import time
import uuid
from typing import List, Optional
from core.totp import TOTPGenerator
from core.models import OTPAccount
from core.utils import QRCodeGenerator
from storage.json_storage import JSONStorage
from core.auto_lock import AutoLockManager
from core.logging import SecurityLogger
from core.config_manager import ConfigManager

class AuthenticatorCLI:
    """Main CLI controller for the authenticator"""
    
    def __init__(self, storage: JSONStorage = None):
        self.storage = storage or JSONStorage()
        self.auto_lock = AutoLockManager()
        self.logger = SecurityLogger()
        self.config = ConfigManager()
        
        # Setup auto-lock callback
        self.auto_lock.set_callback(self._on_auto_lock)
        self.auto_lock.update_activity()
    
    def _on_auto_lock(self):
        """Called when auto-lock triggers"""
        self.logger.log_security_event("Application auto-locked", "WARNING")
        print("\n🔒 Application auto-locked due to inactivity")
    
    def _check_lock(self) -> bool:
        """Check if application is locked and require unlock"""
        if self.auto_lock.is_locked():
            from core.secure_input import SecureInput
            password = SecureInput.get_password_with_timeout("Enter password to unlock: ")
            if password and self.auto_lock.unlock(password):
                return True
            print("❌ Unlock failed")
            return False
        return True
    
    def _update_activity(self):
        """Update activity timestamp for auto-lock"""
        self.auto_lock.update_activity()
    
    def _find_account(self, identifier: str) -> Optional[OTPAccount]:
        """Find account by name, issuer, or ID"""
        accounts = self.storage.get_all_accounts()
        
        for account in accounts:
            if (identifier.lower() in account.name.lower() or 
                identifier.lower() in account.issuer.lower() or
                identifier == account.id):
                return account
        return None
    
    def _get_accounts_to_watch(self, identifiers: List[str] = None) -> List[OTPAccount]:
        """Get accounts to watch based on identifiers"""
        all_accounts = self.storage.get_all_accounts()
        
        if not identifiers:
            return all_accounts
        
        accounts_to_watch = []
        for identifier in identifiers:
            account = self._find_account(identifier)
            if account:
                accounts_to_watch.append(account)
            else:
                print(f"Warning: Account '{identifier}' not found")
        
        return accounts_to_watch

    def add_account(self, name: str, issuer: str = "", secret: str = None, 
                   generate_qr: bool = False) -> bool:
        """Add a new OTP account"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            
            if not secret:
                secret = TOTPGenerator.generate_secret()
                print(f"Generated new secret: {secret}")
            
            account = OTPAccount(
                id=str(uuid.uuid4()),
                name=name,
                issuer=issuer or name,
                secret=secret
            )
            
            self.storage.save_account(account)
            print(f"✓ Account '{account.issuer} - {account.name}' added successfully!")
            
            if generate_qr:
                qr_file = f"{account.issuer}_{account.name}_qr.png".replace(" ", "_")
                uri = QRCodeGenerator.generate_otpauth_qr(account, qr_file)
                print(f"✓ QR code saved as: {qr_file}")
                print(f"OTPAuth URI: {uri}")
            
            self.logger.log_account_added(name, issuer or name)
            return True
            
        except Exception as e:
            print(f"✗ Error adding account: {e}")
            return False
    
    def add_from_uri(self, uri: str) -> bool:
        """Add account from otpauth URI"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            account = TOTPGenerator.parse_otpauth_uri(uri)
            self.storage.save_account(account)
            print(f"✓ Account '{account.issuer} - {account.name}' added from URI!")
            self.logger.log_account_added(account.name, account.issuer)
            return True
        except Exception as e:
            print(f"✗ Error parsing URI: {e}")
            return False
    
    def get_code(self, account_identifier: str, show_timer: bool = False) -> Optional[str]:
        """Get current TOTP code for an account"""
        if not self._check_lock():
            return None
        
        self._update_activity()
        account = self._find_account(account_identifier)
        if not account:
            print(f"✗ Account '{account_identifier}' not found")
            return None
        
        code_result = TOTPGenerator.generate_code_for_account(account)
        
        # Update last used timestamp
        from datetime import datetime
        account.last_used = datetime.now()
        self.storage.update_account(account)
        
        validity_indicator = "✓" if code_result.valid else "!"
        if show_timer:
            print(f"{account.issuer} - {account.name}: {code_result.code} | {code_result.valid_for:2d}s {validity_indicator}")
        else:
            print(f"{code_result.code} | {code_result.valid_for:2d}s {validity_indicator}")
        
        self.logger.log_account_accessed(account.name, account.issuer)
        return code_result.code
    
    def list_accounts(self, show_codes: bool = False) -> None:
        """List all stored accounts"""
        if not self._check_lock():
            return
        
        self._update_activity()
        accounts = self.storage.get_all_accounts()
        
        if not accounts:
            print("No accounts stored.")
            return
        
        print(f"\nStored Accounts ({len(accounts)}):")
        print("=" * 60)
        
        for i, account in enumerate(accounts, 1):
            if show_codes:
                code_result = TOTPGenerator.generate_code_for_account(account)
                validity_indicator = "✓" if code_result.valid else "!"
                print(f"{i:2d}. {account.issuer:15} - {account.name:20} | {code_result.code} | {code_result.valid_for:2d}s {validity_indicator}")
            else:
                last_used = account.last_used.strftime("%Y-%m-%d %H:%M") if account.last_used else "Never"
                print(f"{i:2d}. {account.issuer:15} - {account.name:20} | Last used: {last_used}")
    
    def watch_accounts(self, account_identifiers: List[str] = None) -> None:
        """Watch accounts and update codes in real-time"""
        if not self._check_lock():
            return
        
        self._update_activity()
        accounts_to_watch = self._get_accounts_to_watch(account_identifiers)
        
        if not accounts_to_watch:
            print("No accounts to watch.")
            return
        
        print(f"Watching {len(accounts_to_watch)} accounts. Press Ctrl+C to stop.")
        print("Account".ljust(25) + "Code".ljust(10) + "Time Left")
        print("-" * 50)
        
        try:
            while True:
                lines = []
                for account in accounts_to_watch:
                    code_result = TOTPGenerator.generate_code_for_account(account)
                    display_name = f"{account.issuer} - {account.name}"[:24]
                    validity_indicator = "✓" if code_result.valid else "!"
                    lines.append(f"{display_name:25} {code_result.code:10} {code_result.valid_for:2d}s {validity_indicator}")
                
                # Clear previous output and print new codes
                sys.stdout.write('\033[2J\033[H')  # Clear screen and move to top
                print("Watching accounts. Press Ctrl+C to stop.\n")
                for line in lines:
                    print(line)
                
                self._update_activity()
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\nStopped watching.")
    
    def delete_account(self, account_identifier: str) -> bool:
        """Delete an account"""
        if not self._check_lock():
            return False
        
        self._update_activity()
        account = self._find_account(account_identifier)
        if not account:
            print(f"✗ Account '{account_identifier}' not found")
            return False
        
        confirm = input(f"Delete account '{account.issuer} - {account.name}'? (y/N): ")
        if confirm.lower() == 'y':
            success = self.storage.delete_account(account.id)
            if success:
                print("✓ Account deleted!")
                self.logger.log_account_deleted(account.name, account.issuer)
            return success
        else:
            print("Deletion cancelled.")
            return False
    
    def verify_code(self, account_identifier: str, code: str) -> bool:
        """Verify a TOTP code"""
        if not self._check_lock():
            return False
        
        self._update_activity()
        account = self._find_account(account_identifier)
        if not account:
            print(f"✗ Account '{account_identifier}' not found")
            return False
        
        is_valid = TOTPGenerator.verify_code(account.secret, code)
        if is_valid:
            print("✓ Code is VALID!")
        else:
            print("✗ Code is INVALID!")
        
        return is_valid
    
    def generate_qr(self, account_identifier: str) -> None:
        """Generate QR code for an account"""
        if not self._check_lock():
            return
        
        self._update_activity()
        account = self._find_account(account_identifier)
        if not account:
            print(f"✗ Account '{account_identifier}' not found")
            return
        
        qr_file = f"{account.issuer}_{account.name}_qr.png".replace(" ", "_")
        uri = QRCodeGenerator.generate_otpauth_qr(account, qr_file)
        print(f"✓ QR code saved as: {qr_file}")
        print(f"OTPAuth URI: {uri}")
    
    def export_backup(self, filename: str, include_secrets: bool = True) -> bool:
        """Export accounts to backup file"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.backup import BackupManager
            accounts = self.storage.get_all_accounts()
            
            if not accounts:
                print("No accounts to export.")
                return False
            
            BackupManager.export_to_file(accounts, filename, include_secrets)
            self.logger.log_export_operation(filename, len(accounts))
            return True
        except Exception as e:
            print(f"✗ Error exporting backup: {e}")
            return False
    
    def import_backup(self, filename: str) -> bool:
        """Import accounts from backup file"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.backup import BackupManager
            accounts = BackupManager.import_from_file(filename)
            
            if not accounts:
                return False
            
            imported_count = 0
            for account in accounts:
                if not self.storage.account_exists(account.id):
                    self.storage.save_account(account)
                    imported_count += 1
                else:
                    print(f"  - Skipping existing account: {account.issuer} - {account.name}")
            
            print(f"✓ Successfully imported {imported_count} accounts")
            self.logger.log_import_operation(filename, imported_count)
            return imported_count > 0
        except Exception as e:
            print(f"✗ Error importing backup: {e}")
            return False
    
    def scan_qr_file(self, image_path: str) -> bool:
        """Scan QR code from file (simulated)"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.qr_scanner import QRScanner
            account = QRScanner.scan_from_file(image_path)
            
            if account:
                self.storage.save_account(account)
                print(f"✓ Account '{account.issuer} - {account.name}' added from QR code!")
                self.logger.log_account_added(account.name, account.issuer)
                return True
            return False
        except Exception as e:
            print(f"✗ Error scanning QR file: {e}")
            return False
    
    def generate_plaintext_backup(self, filename: str) -> bool:
        """Generate human-readable backup"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.backup import BackupManager
            accounts = self.storage.get_all_accounts()
            
            if not accounts:
                print("No accounts to backup.")
                return False
            
            BackupManager.export_plaintext_backup(accounts, filename)
            return True
        except Exception as e:
            print(f"✗ Error generating backup: {e}")
            return False
    
    def migrate_to_google(self, output_file: str = "google_migration.png") -> bool:
        """Generate migration QR codes for Google Authenticator"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.migration import GoogleAuthenticatorMigration
            accounts = self.storage.get_all_accounts()
            
            if not accounts:
                print("No accounts to migrate.")
                return False
            
            return GoogleAuthenticatorMigration.generate_google_migration_qr(accounts, output_file)
        except Exception as e:
            print(f"✗ Error generating migration: {e}")
            return False
    
    def export_for_aegis(self, output_file: str = "aegis_export.json") -> bool:
        """Export accounts in Aegis Authenticator format"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.migration import GoogleAuthenticatorMigration
            accounts = self.storage.get_all_accounts()
            
            if not accounts:
                print("No accounts to export.")
                return False
            
            return GoogleAuthenticatorMigration.export_for_aegis(accounts, output_file)
        except Exception as e:
            print(f"✗ Error exporting for Aegis: {e}")
            return False
    
    def export_for_and_otp(self, output_file: str = "and_otp_export.json") -> bool:
        """Export accounts in andOTP format"""
        if not self._check_lock():
            return False
        
        try:
            self._update_activity()
            from core.migration import GoogleAuthenticatorMigration
            accounts = self.storage.get_all_accounts()
            
            if not accounts:
                print("No accounts to export.")
                return False
            
            return GoogleAuthenticatorMigration.export_for_and_otp(accounts, output_file)
        except Exception as e:
            print(f"✗ Error exporting for andOTP: {e}")
            return False
    
    def check_time_sync(self) -> bool:
        """Check time synchronization status"""
        try:
            from core.time_sync import TimeSyncChecker
            return TimeSyncChecker.print_time_sync_report()
        except Exception as e:
            print(f"✗ Error checking time sync: {e}")
            return False
    
    def check_password_strength(self, password: str) -> bool:
        """Check password strength"""
        try:
            from core.security import PasswordChecker
            return PasswordChecker.print_strength_report(password)
        except Exception as e:
            print(f"✗ Error checking password: {e}")
            return False
    
    def detect_export_format(self, file_path: str) -> str:
        """Detect the format of an export file"""
        try:
            from core.migration import MigrationUtilities
            return MigrationUtilities.detect_export_format(file_path)
        except Exception as e:
            print(f"✗ Error detecting format: {e}")
            return "unknown"
    
    def get_lock_status(self) -> bool:
        """Get current lock status"""
        return self.auto_lock.is_locked()
    
    def set_auto_lock_timeout(self, timeout: int) -> bool:
        """Set auto-lock timeout"""
        self.auto_lock.set_timeout(timeout)
        self.config.set('security.auto_lock_timeout', timeout)
        print(f"✓ Auto-lock timeout set to {timeout} seconds")
        return True
