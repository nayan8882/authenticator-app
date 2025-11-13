import argparse
import sys
from .commands import AuthenticatorCLI
from .setup_wizard import run_setup_wizard

def setup_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser"""
    parser = argparse.ArgumentParser(
        description="CLI TOTP Authenticator - A Google Authenticator replacement",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s add github --issuer GitHub --user user@example.com
  %(prog)s add custom-service --secret JBSWY3DPEHPK3PXP --qr
  %(prog)s add-from-uri "otpauth://totp/Service:user@example.com?secret=JBSWY3DPEHPK3PXP&issuer=Service"
  %(prog)s code github
  %(prog)s watch github aws
  %(prog)s list --codes
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Add account command
    add_parser = subparsers.add_parser('add', help='Add a new OTP account')
    add_parser.add_argument('name', help='Account name/identifier')
    add_parser.add_argument('--issuer', help='Service issuer name', default='')
    add_parser.add_argument('--secret', help='Existing secret key (optional)')
    add_parser.add_argument('--qr', action='store_true', help='Generate QR code')
    
    # Add from URI command
    uri_parser = subparsers.add_parser('add-from-uri', help='Add account from otpauth URI')
    uri_parser.add_argument('uri', help='otpauth:// URI')
    
    # Generate code command
    code_parser = subparsers.add_parser('code', help='Generate TOTP code for account')
    code_parser.add_argument('account', help='Account name, issuer, or ID')
    code_parser.add_argument('--timer', action='store_true', help='Show timer')
    
    # List accounts command
    list_parser = subparsers.add_parser('list', help='List all accounts')
    list_parser.add_argument('--codes', action='store_true', help='Show current codes')
    
    # Watch accounts command
    watch_parser = subparsers.add_parser('watch', help='Watch accounts in real-time')
    watch_parser.add_argument('accounts', nargs='*', help='Accounts to watch (all if empty)')
    
    # Delete account command
    delete_parser = subparsers.add_parser('delete', help='Delete an account')
    delete_parser.add_argument('account', help='Account to delete')
    
    # Verify code command
    verify_parser = subparsers.add_parser('verify', help='Verify a TOTP code')
    verify_parser.add_argument('account', help='Account name')
    verify_parser.add_argument('code', help='Code to verify')
    
    # Generate QR command
    qr_parser = subparsers.add_parser('qr', help='Generate QR code for account')
    qr_parser.add_argument('account', help='Account name')
    
    # Export backup command
    export_parser = subparsers.add_parser('export', help='Export accounts to backup file')
    export_parser.add_argument('filename', help='Output filename')
    export_parser.add_argument('--no-secrets', action='store_true', help='Exclude secrets from backup')
    
    # Import backup command
    import_parser = subparsers.add_parser('import', help='Import accounts from backup file')
    import_parser.add_argument('filename', help='Input filename')
    
    # Scan QR command
    scan_parser = subparsers.add_parser('scan-qr', help='Scan QR code from file (simulated)')
    scan_parser.add_argument('filepath', help='Path to QR code image or URI file')
    
    # Plaintext backup command
    text_backup_parser = subparsers.add_parser('backup-text', help='Generate human-readable backup')
    text_backup_parser.add_argument('filename', help='Output filename')

    # Migration commands
    migrate_parser = subparsers.add_parser('migrate-google', help='Generate migration for Google Authenticator')
    migrate_parser.add_argument('--output', help='Output file', default='google_migration.png')
    
    aegis_parser = subparsers.add_parser('export-aegis', help='Export in Aegis Authenticator format')
    aegis_parser.add_argument('--output', help='Output file', default='aegis_export.json')
    
    and_otp_parser = subparsers.add_parser('export-and-otp', help='Export in andOTP format')
    and_otp_parser.add_argument('--output', help='Output file', default='and_otp_export.json')
    
    # System check commands
    time_parser = subparsers.add_parser('check-time', help='Check time synchronization')
    
    password_parser = subparsers.add_parser('check-password', help='Check password strength')
    password_parser.add_argument('password', help='Password to check')
    
    detect_parser = subparsers.add_parser('detect-format', help='Detect export file format')
    detect_parser.add_argument('filepath', help='Path to export file')

    wizard_parser = subparsers.add_parser('setup', help='Run interactive setup wizard')

    diag_parser = subparsers.add_parser('diagnose', help='Run system diagnostics')
    diag_parser.add_argument('--full', action='store_true', help='Full diagnostic report')
    
    config_parser = subparsers.add_parser('config', help='Manage configuration')
    config_parser.add_argument('action', choices=['show', 'set', 'reset'], help='Config action')
    config_parser.add_argument('key', nargs='?', help='Config key (for set)')
    config_parser.add_argument('value', nargs='?', help='Config value (for set)')
    
    return parser

def main():
    """Main CLI entry point"""
    parser = setup_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = AuthenticatorCLI()
    
    try:
        if args.command == 'add':
            cli.add_account(args.name, args.issuer, args.secret, args.qr)
        
        elif args.command == 'add-from-uri':
            cli.add_from_uri(args.uri)
        
        elif args.command == 'code':
            cli.get_code(args.account, args.timer)
        
        elif args.command == 'list':
            cli.list_accounts(args.codes)
        
        elif args.command == 'watch':
            cli.watch_accounts(args.accounts)
        
        elif args.command == 'delete':
            cli.delete_account(args.account)
        
        elif args.command == 'verify':
            cli.verify_code(args.account, args.code)
        
        elif args.command == 'qr':
            cli.generate_qr(args.account)

        # Add these to the existing command handling
        
        elif args.command == 'export':
            cli.export_backup(args.filename, not args.no_secrets)
        
        elif args.command == 'import':
            cli.import_backup(args.filename)
        
        elif args.command == 'scan-qr':
            cli.scan_qr_file(args.filepath)
        
        elif args.command == 'backup-text':
            cli.generate_plaintext_backup(args.filename)

        # Add these to the command handling
        elif args.command == 'migrate-google':
            cli.migrate_to_google(args.output)
        
        elif args.command == 'export-aegis':
            cli.export_for_aegis(args.output)
        
        elif args.command == 'export-and-otp':
            cli.export_for_and_otp(args.output)
        
        elif args.command == 'check-time':
            cli.check_time_sync()
        
        elif args.command == 'check-password':
            cli.check_password_strength(args.password)
        
        elif args.command == 'detect-format':
            format_type = cli.detect_export_format(args.filepath)
            print(f"Detected format: {format_type}")

        elif args.command == 'setup':
            run_setup_wizard()

        elif args.command == 'diagnose':
            from core.diagnostics import Diagnostics
            Diagnostics.print_diagnostic_report()
        
        elif args.command == 'config':
            if args.action == 'show':
                # Show all config
                import json
                print(json.dumps(cli.config.config, indent=2))
            elif args.action == 'set' and args.key and args.value:
                # Convert value to appropriate type
                value = args.value
                if value.isdigit():
                    value = int(value)
                elif value.lower() in ['true', 'false']:
                    value = value.lower() == 'true'
                elif value.replace('.', '').isdigit():
                    value = float(value)
                
                if cli.config.set(args.key, value):
                    print("✅ Config updated")
                else:
                    print("❌ Failed to update config")
            elif args.action == 'reset':
                # Reset to defaults
                cli.config.config = cli.config.DEFAULTS.copy()
                cli.config.save_config()
                print("✅ Config reset to defaults")
            else:
                print("❌ Invalid config command usage")
                print("Usage:")
                print("  auth-cli config show")
                print("  auth-cli config set <key> <value>")
                print("  auth-cli config reset")
    
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()