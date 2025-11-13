import json
import base64
from datetime import datetime
from typing import List
from core.models import OTPAccount
from core.crypto import encrypt_secret, decrypt_secret

class BackupManager:
    """Handle backup and restore of accounts"""
    
    @staticmethod
    def export_accounts(accounts: List[OTPAccount], include_secrets: bool = True) -> dict:
        """Export accounts to a portable format"""
        export_data = {
            "version": "1.0",
            "exported_at": datetime.now().isoformat(),
            "account_count": len(accounts),
            "accounts": []
        }
        
        for account in accounts:
            account_data = account.to_dict()
            if not include_secrets:
                account_data['secret'] = '[REDACTED]'
            export_data['accounts'].append(account_data)
        
        return export_data
    
    @staticmethod
    def export_to_file(accounts: List[OTPAccount], filename: str, include_secrets: bool = True):
        """Export accounts to a JSON file"""
        export_data = BackupManager.export_accounts(accounts, include_secrets)
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✓ Accounts exported to: {filename}")
        print(f"  - Total accounts: {len(accounts)}")
        print(f"  - Secrets included: {include_secrets}")
    
    @staticmethod
    def import_from_file(filename: str) -> List[OTPAccount]:
        """Import accounts from a backup file"""
        try:
            with open(filename, 'r') as f:
                import_data = json.load(f)
            
            accounts = []
            for account_data in import_data.get('accounts', []):
                if account_data.get('secret') != '[REDACTED]':
                    accounts.append(OTPAccount.from_dict(account_data))
            
            print(f"✓ Accounts imported from: {filename}")
            print(f"  - Total accounts: {len(accounts)}")
            return accounts
            
        except Exception as e:
            print(f"✗ Error importing backup: {e}")
            return []
    
    @staticmethod
    def generate_plaintext_backup(accounts: List[OTPAccount]) -> str:
        """Generate a human-readable backup"""
        backup_text = f"# TOTP Authenticator Backup\n"
        backup_text += f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        backup_text += f"# Total accounts: {len(accounts)}\n\n"
        
        for i, account in enumerate(accounts, 1):
            backup_text += f"## Account {i}: {account.issuer} - {account.name}\n"
            backup_text += f"Secret: {account.secret}\n"
            backup_text += f"Algorithm: {account.algorithm}\n"
            backup_text += f"Digits: {account.digits}\n"
            backup_text += f"Period: {account.period}s\n"
            backup_text += f"Added: {account.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
            backup_text += "\n"
        
        return backup_text
    
    @staticmethod
    def export_plaintext_backup(accounts: List[OTPAccount], filename: str):
        """Export human-readable backup to file"""
        backup_text = BackupManager.generate_plaintext_backup(accounts)
        
        with open(filename, 'w') as f:
            f.write(backup_text)
        
        print(f"✓ Plaintext backup saved to: {filename}")