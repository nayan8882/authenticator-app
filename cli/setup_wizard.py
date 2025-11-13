import getpass
import os
from core.security import PasswordChecker
from core.time_sync import TimeSyncChecker
from core.totp import TOTPGenerator
from core.models import OTPAccount
from core.utils import QRCodeGenerator
from storage.json_storage import JSONStorage
from .commands import AuthenticatorCLI

class SetupWizard:
    """Interactive setup wizard for first-time users"""
    
    def __init__(self):
        self.cli = AuthenticatorCLI()
    
    def run(self):
        """Run the interactive setup wizard"""
        print("🚀 Welcome to MyAuthenticator Setup!")
        print("=" * 50)
        
        # Check time synchronization
        print("\n1. Checking time synchronization...")
        time_ok = TimeSyncChecker.print_time_sync_report()
        if not time_ok:
            print("\n⚠️  Please fix time synchronization issues before continuing!")
            return False
        
        # Setup storage
        print("\n2. Storage setup...")
        storage_setup = self._setup_storage()
        if not storage_setup:
            print("❌ Storage setup failed.")
            return False
        
        # Add first account
        print("\n3. Adding your first account...")
        account_added = self._add_first_account()
        
        # Test functionality
        print("\n4. Testing functionality...")
        self._test_functionality()
        
        print("\n🎉 Setup complete! Your authenticator is ready to use.")
        print("\nQuick start commands:")
        print("  python auth_cli.py list                    - View your accounts")
        print("  python auth_cli.py code <account>          - Get a code")
        print("  python auth_cli.py watch                   - Monitor all accounts")
        print("  python auth_cli.py export backup.json      - Backup your accounts")
        
        return True
    
    def _setup_storage(self) -> bool:
        """Setup regular storage"""
        print("📁 Setting up regular storage...")
        
        try:
            from storage.json_storage import JSONStorage
            self.cli.storage = JSONStorage()
            print("✅ Regular storage setup complete!")
            return True
        except Exception as e:
            print(f"❌ Failed to setup storage: {e}")
            return False
    
    def _add_first_account(self) -> bool:
        """Guide user through adding first account"""
        print("\nLet's add your first OTP account:")
        print("You can:")
        print("  1. Enter details manually (recommended)")
        print("  2. Scan a QR code from a service") 
        print("  3. Skip for now")
        
        choice = input("\nChoose option (1-3): ").strip()
        
        if choice == '1':
            return self._add_account_manual()
        elif choice == '2':
            return self._add_account_qr()
        elif choice == '3':
            print("ℹ️  Skipped account setup. You can add accounts later using:")
            print("   python auth_cli.py add <name> --issuer <service>")
            return True
        else:
            print("❌ Invalid choice. Please try again.")
            return self._add_first_account()
    
    def _add_account_manual(self) -> bool:
        """Add account manually"""
        name = input("Account name/email: ").strip()
        if not name:
            print("❌ Account name is required.")
            return self._add_account_manual()
        
        issuer = input("Service name: ").strip()
        if not issuer:
            issuer = name.split('@')[-1] if '@' in name else "Service"
            print(f"ℹ️  Using issuer: {issuer}")
        
        use_existing = input("Use existing secret? (y/N): ").strip().lower() == 'y'
        secret = None
        
        if use_existing:
            secret = input("Enter your existing secret: ").strip()
            from core.totp import TOTPGenerator
            if not TOTPGenerator.is_valid_secret(secret):
                print("❌ Invalid secret format. Please ensure it's a valid base32 string.")
                print("   Generating a new secret instead...")
                secret = None
        
        generate_qr = input("Generate QR code for backup? (Y/n): ").strip().lower() in ['', 'y', 'yes']
        
        success = self.cli.add_account(name, issuer, secret, generate_qr)
        if not success:
            print("❌ Failed to add account. Please try again.")
            return self._add_account_manual()
        return True
    
    def _add_account_qr(self) -> bool:
        """Add account from QR code"""
        filepath = input("Enter path to QR code image/URI file: ").strip()
        if os.path.exists(filepath):
            success = self.cli.scan_qr_file(filepath)
            if not success:
                print("❌ Failed to add account from QR code.")
                retry = input("Try manual entry instead? (Y/n): ").strip().lower()
                if retry in ['', 'y', 'yes']:
                    return self._add_account_manual()
            return success
        else:
            print("❌ File not found. Please check the path.")
            retry = input("Try manual entry instead? (Y/n): ").strip().lower()
            if retry in ['', 'y', 'yes']:
                return self._add_account_manual()
            return False
    
    def _test_functionality(self):
        """Test that everything is working"""
        accounts = self.cli.storage.get_all_accounts()
        
        if accounts:
            print("Testing code generation...")
            success = self.cli.get_code(accounts[0].name, show_timer=True)
            if success:
                print("✅ Code generation working!")
            else:
                print("❌ Code generation failed!")
        else:
            print("ℹ️  No accounts to test. You can add accounts later.")

def run_setup_wizard():
    """Run the setup wizard"""
    wizard = SetupWizard()
    return wizard.run()