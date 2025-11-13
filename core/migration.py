import json
import base64
import qrcode
from typing import List, Optional
from core.models import OTPAccount
from core.totp import TOTPGenerator

class GoogleAuthenticatorMigration:
    """Handle migration from Google Authenticator"""
    
    @staticmethod
    def generate_google_migration_qr(accounts: List[OTPAccount], output_file: str = "google_migration.png") -> bool:
        """
        Generate a QR code that Google Authenticator can scan to import multiple accounts
        Google uses a special protobuf format, but we can simulate with multiple QR codes
        """
        try:
            # For multiple accounts, we need to create a special format
            # Since Google doesn't officially support multi-account import from third-party apps,
            # we'll create individual QR codes and provide instructions
            print("📱 Google Authenticator Migration")
            print("=" * 50)
            print("Note: Google Authenticator doesn't support multi-account import from third-party apps.")
            print("But you can manually add accounts using individual QR codes.")
            print()
            
            # Generate individual QR codes for each account
            for i, account in enumerate(accounts, 1):
                qr_filename = f"google_import_{account.issuer}_{account.name}_{i}.png".replace(" ", "_")
                from core.utils import QRCodeGenerator
                QRCodeGenerator.generate_otpauth_qr(account, qr_filename)
                print(f"✓ QR code {i}: {qr_filename}")
                print(f"  Account: {account.issuer} - {account.name}")
            
            print()
            print("Instructions:")
            print("1. Open Google Authenticator on your phone")
            print("2. Tap '+' → 'Scan a QR code'")
            print("3. Scan each QR code above individually")
            print("4. Delete the QR code files after import for security")
            
            return True
            
        except Exception as e:
            print(f"✗ Error generating migration QR: {e}")
            return False
    
    @staticmethod
    def export_for_aegis(accounts: List[OTPAccount], output_file: str = "aegis_export.json") -> bool:
        """Export in Aegis Authenticator format"""
        try:
            aegis_data = {
                "version": 1,
                "header": {
                    "slots": None,
                    "params": None
                },
                "db": {
                    "version": 1,
                    "entries": []
                }
            }
            
            for account in accounts:
                entry = {
                    "type": "totp",
                    "uuid": account.id,
                    "name": account.name,
                    "issuer": account.issuer,
                    "note": f"Imported from MyAuthenticator",
                    "icon": account.icon,
                    "info": {
                        "secret": account.secret,
                        "algo": account.algorithm,
                        "digits": account.digits,
                        "period": account.period
                    }
                }
                aegis_data["db"]["entries"].append(entry)
            
            with open(output_file, 'w') as f:
                json.dump(aegis_data, f, indent=2)
            
            print(f"✓ Aegis export saved to: {output_file}")
            print(f"  Total accounts: {len(accounts)}")
            return True
            
        except Exception as e:
            print(f"✗ Error exporting for Aegis: {e}")
            return False
    
    @staticmethod
    def export_for_and_otp(accounts: List[OTPAccount], output_file: str = "and_otp_export.json") -> bool:
        """Export in andOTP format"""
        try:
            and_otp_data = {}
            
            for account in accounts:
                entry = {
                    "secret": account.secret,
                    "label": account.name,
                    "issuer": account.issuer,
                    "digits": account.digits,
                    "type": "TOTP",
                    "algorithm": account.algorithm,
                    "thumbnail": account.icon,
                    "last_used": int(account.created_at.timestamp()) if account.created_at else 0,
                    "used_frequency": 0,
                    "period": account.period
                }
                and_otp_data[account.id] = entry
            
            with open(output_file, 'w') as f:
                json.dump(and_otp_data, f, indent=2)
            
            print(f"✓ andOTP export saved to: {output_file}")
            return True
            
        except Exception as e:
            print(f"✗ Error exporting for andOTP: {e}")
            return False

class MigrationUtilities:
    """Utilities for various migration scenarios"""
    
    @staticmethod
    def detect_export_format(file_path: str) -> str:
        """Detect the format of an export file"""
        try:
            with open(file_path, 'r') as f:
                content = f.read()
                data = json.loads(content)
            
            if "db" in data and "entries" in data.get("db", {}):
                return "aegis"
            elif any(key in data for key in ["secret", "label", "issuer"]):
                # Check if it's andOTP format by looking at first value
                first_key = next(iter(data)) if data else None
                if first_key and isinstance(data[first_key], dict) and "secret" in data[first_key]:
                    return "and_otp"
            elif "accounts" in data:
                return "generic"
            
            return "unknown"
                
        except Exception:
            return "unknown"
    
    @staticmethod
    def import_from_generic_backup(file_path: str) -> List[OTPAccount]:
        """Import from generic backup format"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            accounts = []
            for account_data in data.get("accounts", []):
                accounts.append(OTPAccount.from_dict(account_data))
            
            print(f"✓ Imported {len(accounts)} accounts from generic backup")
            return accounts
            
        except Exception as e:
            print(f"✗ Error importing from generic backup: {e}")
            return []