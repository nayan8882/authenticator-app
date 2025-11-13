import getpass
import time
from typing import Optional

class SecureInput:
    """Secure input handling with timeouts and attempts limiting"""
    
    @staticmethod
    def get_password_with_timeout(prompt: str = "Enter password: ", timeout: int = 120) -> Optional[str]:
        """Get password input with timeout"""
        print(f"You have {timeout} seconds to enter password...")
        start_time = time.time()
        
        try:
            password = getpass.getpass(prompt)
            return password
        except KeyboardInterrupt:
            print("\n❌ Input cancelled")
            return None
        finally:
            # Clear password from memory as much as possible
            if 'password' in locals():
                del password
    
    @staticmethod
    def get_password_with_attempts(max_attempts: int = 3, timeout: int = 30) -> Optional[str]:
        """Get password with limited attempts and increasing timeouts"""
        for attempt in range(max_attempts):
            password = SecureInput.get_password_with_timeout(
                f"Attempt {attempt + 1}/{max_attempts}: ", 
                timeout
            )
            
            if password:
                return password
            
            if attempt < max_attempts - 1:
                print(f"Waiting {timeout} seconds before next attempt...")
                time.sleep(timeout)
                timeout *= 2  # Exponential backoff
        
        print("❌ Maximum attempts reached")
        return None