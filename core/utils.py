import qrcode
from typing import Optional
from .models import OTPAccount

class QRCodeGenerator:
    """QR code generation utilities"""
    
    @staticmethod
    def generate_otpauth_qr(account: OTPAccount, output_file: Optional[str] = None) -> str:
        """Generate OTPAuth URI and optionally save as QR code"""
        # Create OTPAuth URI
        uri = f"otpauth://totp/{account.issuer}:{account.name}?secret={account.secret}&issuer={account.issuer}&algorithm={account.algorithm}&digits={account.digits}&period={account.period}"
        
        if output_file:
            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(uri)
            qr.make(fit=True)
            
            qr_img = qr.make_image(fill_color="black", back_color="white")
            qr_img.save(output_file)
        
        return uri
    
    @staticmethod
    def display_qr_in_terminal(account: OTPAccount):
        """Display QR code in terminal (for testing)"""
        try:
            import qrcode
            qr = qrcode.QRCode()
            uri = f"otpauth://totp/{account.issuer}:{account.name}?secret={account.secret}&issuer={account.issuer}"
            qr.add_data(uri)
            qr.make()
            
            qr.print_ascii()
            return uri
        except ImportError:
            print("QRCode package not available")
            return None