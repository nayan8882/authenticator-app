import time
import hmac
import hashlib
import base64
import re
from typing import Optional
from .models import OTPAccount, OTPCode

class TOTPGenerator:
    """Pure TOTP implementation without any storage or platform dependencies"""
    
    @staticmethod
    def is_valid_secret(secret: str) -> bool:
        """Check if a secret is valid base32"""
        try:
            # Remove any spaces and convert to uppercase
            secret = secret.replace(' ', '').upper()
            # Add padding if needed
            secret += '=' * ((8 - len(secret) % 8) % 8)
            base64.b32decode(secret, casefold=True)
            return True
        except Exception:
            return False
    
    @staticmethod
    def normalize_secret(secret: str) -> str:
        """Normalize a base32 secret by removing spaces and adding padding"""
        # Remove spaces and convert to uppercase
        secret = secret.replace(' ', '').upper()
        # Remove any existing padding
        secret = secret.rstrip('=')
        # Base32 should only contain these characters
        if not re.match(r'^[A-Z2-7]+$', secret):
            raise ValueError("Invalid base32 characters in secret")
        return secret
    
    @staticmethod
    def generate_code(secret: str, digits: int = 6, period: int = 30, 
                     algorithm: str = "SHA1") -> OTPCode:
        """Generate TOTP code for given secret"""
        # Get current time counter
        time_counter = int(time.time()) // period
        
        # Convert secret to bytes
        try:
            # Normalize the secret first
            secret = TOTPGenerator.normalize_secret(secret)
            # Add padding for base32 decoding
            secret += '=' * ((8 - len(secret) % 8) % 8)
            secret_bytes = base64.b32decode(secret, casefold=True)
        except Exception as e:
            raise ValueError(f"Invalid base32 secret: {e}")
        
        # Convert time to bytes (big-endian)
        time_bytes = time_counter.to_bytes(8, byteorder='big')
        
        # Generate HMAC
        alg = getattr(hashlib, algorithm.lower(), hashlib.sha1)
        hmac_digest = hmac.new(secret_bytes, time_bytes, alg).digest()
        
        # Dynamic truncation
        offset = hmac_digest[-1] & 0x0F
        binary_code = (hmac_digest[offset] & 0x7F) << 24
        binary_code |= (hmac_digest[offset + 1] & 0xFF) << 16
        binary_code |= (hmac_digest[offset + 2] & 0xFF) << 8
        binary_code |= (hmac_digest[offset + 3] & 0xFF)
        
        # Convert to digits
        code = binary_code % (10 ** digits)
        code_str = str(code).zfill(digits)
        
        # Calculate time remaining
        time_remaining = period - (int(time.time()) % period)
        is_valid = time_remaining > 5  # Consider valid if more than 5 seconds left
        
        return OTPCode(
            account_id="",  # Will be set by caller
            code=code_str,
            valid_for=time_remaining,
            valid=is_valid
        )
    
    @staticmethod
    def generate_code_for_account(account: OTPAccount) -> OTPCode:
        """Generate TOTP code for an account"""
        # Validate the secret before generating code
        if not TOTPGenerator.is_valid_secret(account.secret):
            raise ValueError(f"Invalid base32 secret for account {account.name}: {account.secret}")
        
        code = TOTPGenerator.generate_code(
            secret=account.secret,
            digits=account.digits,
            period=account.period,
            algorithm=account.algorithm
        )
        code.account_id = account.id
        return code
    
    @staticmethod
    def verify_code(secret: str, code: str, digits: int = 6, 
                   period: int = 30, algorithm: str = "SHA1", 
                   window: int = 1) -> bool:
        """Verify a TOTP code with optional time window"""
        current_time = int(time.time())
        
        for i in range(-window, window + 1):
            time_counter = (current_time + i * period) // period
            
            try:
                secret = TOTPGenerator.normalize_secret(secret)
                secret += '=' * ((8 - len(secret) % 8) % 8)
                secret_bytes = base64.b32decode(secret, casefold=True)
            except Exception:
                return False
            
            time_bytes = time_counter.to_bytes(8, byteorder='big')
            
            alg = getattr(hashlib, algorithm.lower(), hashlib.sha1)
            hmac_digest = hmac.new(secret_bytes, time_bytes, alg).digest()
            
            offset = hmac_digest[-1] & 0x0F
            binary_code = (hmac_digest[offset] & 0x7F) << 24
            binary_code |= (hmac_digest[offset + 1] & 0xFF) << 16
            binary_code |= (hmac_digest[offset + 2] & 0xFF) << 8
            binary_code |= (hmac_digest[offset + 3] & 0xFF)
            
            generated_code = str(binary_code % (10 ** digits)).zfill(digits)
            
            if hmac.compare_digest(generated_code, code):
                return True
        
        return False
    
    @staticmethod
    def generate_secret() -> str:
        """Generate a new random secret"""
        import os
        random_bytes = os.urandom(20)
        secret = base64.b32encode(random_bytes).decode('utf-8')
        # Remove padding and return
        return secret.rstrip('=')
    
    @staticmethod
    def parse_otpauth_uri(uri: str) -> OTPAccount:
        """Parse otpauth URI and return OTPAccount"""
        from urllib.parse import urlparse, parse_qs
        import uuid
        
        if not uri.startswith('otpauth://totp/'):
            raise ValueError("Invalid otpauth URI")
        
        parsed = urlparse(uri)
        path_parts = parsed.path.split(':')
        
        if len(path_parts) == 2:
            issuer, name = path_parts
            issuer = issuer.lstrip('/')
        else:
            name = parsed.path.lstrip('/')
            issuer = ""
        
        query_params = parse_qs(parsed.query)
        
        # Extract parameters with defaults
        secret = query_params.get('secret', [''])[0]
        if not secret:
            raise ValueError("No secret found in URI")
        
        # Validate the secret from URI
        if not TOTPGenerator.is_valid_secret(secret):
            raise ValueError(f"Invalid base32 secret in URI: {secret}")
        
        # Normalize the secret
        secret = TOTPGenerator.normalize_secret(secret)
        
        issuer_from_params = query_params.get('issuer', [''])[0]
        if issuer_from_params:
            issuer = issuer_from_params
        
        algorithm = query_params.get('algorithm', ['SHA1'])[0]
        digits = int(query_params.get('digits', [6])[0])
        period = int(query_params.get('period', [30])[0])
        
        return OTPAccount(
            id=str(uuid.uuid4()),
            name=name,
            issuer=issuer,
            secret=secret,
            algorithm=algorithm,
            digits=digits,
            period=period
        )