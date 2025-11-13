import re
import math
from typing import Dict, Any, List

class PasswordChecker:
    """Check password strength for encryption"""
    
    @staticmethod
    def check_strength(password: str) -> Dict[str, Any]:
        """Check password strength and return detailed report"""
        if not password:
            return PasswordChecker._create_weak_result("Password cannot be empty")
        
        score = 0
        feedback: List[str] = []
        
        # Length check
        if len(password) >= 12:
            score += 2
        elif len(password) >= 8:
            score += 1
            feedback.append("Consider using at least 12 characters")
        else:
            feedback.append("Password is too short (minimum 8 characters)")
        
        # Character variety checks
        has_lower = bool(re.search(r'[a-z]', password))
        has_upper = bool(re.search(r'[A-Z]', password))
        has_digit = bool(re.search(r'\d', password))
        has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
        
        variety_count = sum([has_lower, has_upper, has_digit, has_special])
        
        if variety_count >= 4:
            score += 2
        elif variety_count >= 3:
            score += 1
            feedback.append("Add more character types (lowercase, uppercase, digits, special)")
        else:
            feedback.append("Use multiple character types (lowercase, uppercase, digits, special)")
        
        # Common patterns to avoid
        weak_patterns = [
            '123456',
            'password',
            'qwerty',
            'admin',
            'welcome',
            '123456789',
            '111111',
        ]
        
        password_lower = password.lower()
        for pattern in weak_patterns:
            if pattern in password_lower:
                score = max(0, score - 2)
                feedback.append(f"Avoid common patterns like '{pattern}'")
                break
        
        # Entropy calculation (simplified)
        char_set_size = 0
        if has_lower: 
            char_set_size += 26
        if has_upper: 
            char_set_size += 26  
        if has_digit: 
            char_set_size += 10
        if has_special: 
            char_set_size += 20
        
        if char_set_size > 0:
            entropy = len(password) * math.log2(char_set_size)
            if entropy > 80:
                score += 2
            elif entropy > 60:
                score += 1
            elif entropy < 40:
                feedback.append("Password entropy is very low")
        
        # Determine strength level
        if score >= 6:
            strength = "strong"
            emoji = "✅"
        elif score >= 4:
            strength = "moderate" 
            emoji = "⚠️"
        else:
            strength = "weak"
            emoji = "❌"
        
        return {
            "strength": strength,
            "score": score,
            "max_score": 6,
            "feedback": feedback,
            "length": len(password),
            "has_lower": has_lower,
            "has_upper": has_upper, 
            "has_digit": has_digit,
            "has_special": has_special,
            "emoji": emoji
        }
    
    @staticmethod
    def _create_weak_result(message: str) -> Dict[str, Any]:
        """Create result for weak/empty password"""
        return {
            "strength": "weak",
            "score": 0,
            "max_score": 6,
            "feedback": [message],
            "length": 0,
            "has_lower": False,
            "has_upper": False, 
            "has_digit": False,
            "has_special": False,
            "emoji": "❌"
        }
    
    @staticmethod
    def print_strength_report(password: str) -> bool:
        """Print a detailed password strength report"""
        result = PasswordChecker.check_strength(password)
        
        print("🔐 Password Strength Analysis")
        print("=" * 40)
        print(f"Strength: {result['emoji']} {result['strength'].upper()} ({result['score']}/{result['max_score']})")
        print(f"Length: {result['length']} characters")
        
        # Show character types used
        char_types = []
        if result['has_lower']:
            char_types.append("lowercase")
        if result['has_upper']:
            char_types.append("uppercase")
        if result['has_digit']:
            char_types.append("digits")
        if result['has_special']:
            char_types.append("special")
        
        if char_types:
            print(f"Contains: {', '.join(char_types)}")
        else:
            print("Contains: No character types detected")
        
        if result['feedback']:
            print("\nRecommendations:")
            for item in result['feedback']:
                print(f"  • {item}")
        else:
            print("\n✅ Great! No recommendations.")
        
        return result['strength'] == "strong"


class SecurityUtils:
    """Additional security utilities"""
    
    @staticmethod
    def generate_strong_password(length: int = 16) -> str:
        """Generate a strong random password"""
        import random
        import string
        
        if length < 8:
            raise ValueError("Password length must be at least 8 characters")
        
        # Character sets
        lowercase = string.ascii_lowercase
        uppercase = string.ascii_uppercase
        digits = string.digits
        special = '!@#$%^&*()_+-=[]{}|;:,.<>?'
        
        # Ensure at least one of each type
        password_chars = [
            random.choice(lowercase),
            random.choice(uppercase),
            random.choice(digits),
            random.choice(special)
        ]
        
        # Fill the rest randomly
        all_chars = lowercase + uppercase + digits + special
        password_chars.extend(random.choice(all_chars) for _ in range(length - 4))
        
        # Shuffle the password
        random.shuffle(password_chars)
        
        return ''.join(password_chars)
    
    @staticmethod
    def is_common_password(password: str) -> bool:
        """Check if password is in common passwords list"""
        common_passwords = {
            'password', '123456', '12345678', '1234', 'qwerty', '12345',
            'dragon', 'baseball', 'football', 'letmein', 'monkey', 'abc123',
            'mustang', 'michael', 'shadow', 'master', 'jennifer', '111111',
            '2000', 'jordan', 'superman', 'harley', '1234567', 'freedom'
        }
        
        return password.lower() in common_passwords
    
    @staticmethod
    def validate_encryption_password(password: str) -> Dict[str, Any]:
        """Validate password specifically for encryption use"""
        strength_result = PasswordChecker.check_strength(password)
        validation_result = {
            **strength_result,
            "is_common": SecurityUtils.is_common_password(password),
            "recommendations": []
        }
        
        # Additional encryption-specific checks
        if validation_result["is_common"]:
            validation_result["recommendations"].append("Avoid common passwords")
        
        if validation_result["length"] < 12:
            validation_result["recommendations"].append("Use at least 12 characters for encryption")
        
        if not validation_result["has_special"]:
            validation_result["recommendations"].append("Include special characters for better security")
        
        return validation_result