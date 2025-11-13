# CodeVault 🔐

A secure, open-source TOTP (Time-based One-Time Password) authenticator app built in Python. Replace Google Authenticator and Microsoft Authenticator with your own self-hosted solution.

## Features ✨

- ✅ **TOTP Code Generation** - RFC 6238 compliant
- ✅ **QR Code Scanning** - Easy setup from service QR codes
- ✅ **Multiple Account Management** - Organize all your 2FA accounts
- ✅ **Real-time Code Monitoring** - Watch codes update in real-time
- ✅ **Backup & Restore** - Export/import your accounts
- ✅ **Cross-Platform** - Works on Windows, macOS, and Linux
- ✅ **Migration Tools** - Import from other authenticators
- ✅ **Time Synchronization** - Ensures accurate code generation
- ✅ **Secure Storage** - Local encrypted storage

## Installation 🚀

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Quick Start
```bash
# Clone the repository
git clone https://github.com/nayan8882/authenticator-app.git
cd authenticator-app

# Create virtual environment
python -m venv auth_env

# Activate virtual environment
# On Windows:
auth_env\Scripts\activate
# On macOS/Linux:
source auth_env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run setup wizard
python auth_cli.py setup
```

## Usage 📖

### Basic Commands

```bash
# Add a new account
python auth_cli.py add "your-email@gmail.com" --issuer "Google"

# Add with existing secret
python auth_cli.py add "username" --issuer "GitHub" --secret "JBSWY3DPEHPK3PXP"

# Add from QR code (save URI as text file)
echo "otpauth://totp/Service:user@example.com?secret=JBSWY3DPEHPK3PXP&issuer=Service" > qr_uri.txt
python auth_cli.py scan-qr qr_uri.txt

# List all accounts
python auth_cli.py list

# Get a code for specific account
python auth_cli.py code "Google"

# Watch codes in real-time
python auth_cli.py watch

# Delete an account
python auth_cli.py delete "Google"
```

### Advanced Features

```bash
# Backup all accounts
python auth_cli.py export my_backup.json

# Restore from backup
python auth_cli.py import my_backup.json

# Generate migration QR for Google Authenticator
python auth_cli.py migrate-google

# Export for Aegis Authenticator
python auth_cli.py export-aegis

# Check time synchronization
python auth_cli.py check-time

# Run system diagnostics
python auth_cli.py diagnose
```

## Project Structure 🏗️

```
authenticator-app/
├── core/                 # Core TOTP logic
│   ├── totp.py          # TOTP algorithm implementation
│   ├── models.py        # Data models
│   ├── utils.py         # Utility functions
├── storage/             # Data persistence
│   ├── json_storage.py  # JSON file storage
│   └── base.py          # Storage interface
├── cli/                 # Command-line interface
│   ├── commands.py      # CLI commands implementation
│   ├── interface.py     # CLI argument parsing
│   └── setup_wizard.py  # Interactive setup
├── tests/               # Test suite
├── auth_cli.py          # Main entry point
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Security 🔒

- **Local Storage**: All data stored locally on your device
- **Base32 Secrets**: Proper TOTP secret validation
- **Time Sync Checks**: Ensures accurate time for code generation
- **Secure Backups**: Encrypted backup options

## Supported Services 🌐

This authenticator works with any service that supports TOTP:
- Google, Microsoft, Apple
- GitHub, GitLab
- AWS, Azure
- Facebook, Twitter
- Banking apps
- And many more...

## Migration 🔄

### From Google Authenticator
```bash
python auth_cli.py migrate-google
```

### From Other Authenticators
```bash
# Export from your current authenticator
# Then import using:
python auth_cli.py import backup_file.json
```

## Troubleshooting 🔧

### Common Issues

**Time Synchronization Problems**
```bash
python auth_cli.py check-time
```

**Invalid Secret Error**
- Ensure secrets are valid base32 strings (A-Z, 2-7)
- Remove any spaces from the secret

**Code Not Working**
- Check system time synchronization
- Verify secret was entered correctly
- Ensure service accepts TOTP codes

### Getting Help

1. Check the troubleshooting guide above
2. Run diagnostics: `python auth_cli.py diagnose`
3. Check time sync: `python auth_cli.py check-time`
4. Create an issue on GitHub with error details

## Development 🛠️

### Running Tests
```bash
python -m pytest tests/
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### Building from Source
```bash
git clone https://github.com/nayan8882/authenticator-app.git
cd authenticator-app
pip install -e .
```
## Acknowledgments 🙏

- **pyotp** - TOTP implementation library
- **qrcode** - QR code generation
- **cryptography** - Encryption utilities

## Support 💝

If you find this project useful, please give it a ⭐ on GitHub!

---

**Note**: Always keep backups of your 2FA secrets. Losing access to both your authenticator and backups may lock you out of your accounts.
