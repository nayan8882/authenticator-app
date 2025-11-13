import os
import tempfile
from typing import Optional
from core.totp import TOTPGenerator
from core.models import OTPAccount

class QRScanner:
    """Handle QR code scanning (simulated for CLI)"""
    
    @staticmethod
    def scan_from_file(image_path: str) -> Optional[OTPAccount]:
        """Simulate QR code scanning from image file"""
        try:
            # For CLI, we'll simulate this by expecting a text file with the URI
            # In a real mobile app, this would use camera QR scanning
            if image_path.endswith('.txt'):
                with open(image_path, 'r') as f:
                    uri = f.read().strip()
                return TOTPGenerator.parse_otpauth_uri(uri)
            else:
                print("Note: Real QR scanning requires camera access (mobile app only)")
                print("For CLI, create a text file with the otpauth:// URI")
                return None
        except Exception as e:
            print(f"✗ Error scanning QR file: {e}")
            return None
    
    @staticmethod
    def scan_from_uri(uri: str) -> Optional[OTPAccount]:
        """Scan from direct URI string"""
        try:
            return TOTPGenerator.parse_otpauth_uri(uri)
        except Exception as e:
            print(f"✗ Error parsing URI: {e}")
            return None
    
    @staticmethod
    def create_scan_simulation(account: OTPAccount) -> str:
        """Create a simulated QR scan file for testing"""
        import qrcode
        from core.utils import QRCodeGenerator
        
        # Create temp file with URI
        uri = QRCodeGenerator.generate_otpauth_qr(account)
        temp_dir = tempfile.gettempdir()
        scan_file = os.path.join(temp_dir, f"qr_scan_{account.issuer}.txt")
        
        with open(scan_file, 'w') as f:
            f.write(uri)
        
        print(f"✓ Simulated QR scan file created: {scan_file}")
        return scan_file