import hashlib
import re

class AuthManager:
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_phone(self, phone):
        """Validate Nepali phone number format"""
        # Nepali phone numbers: +977-XXXXXXXXX or 98XXXXXXXX or 01-XXXXXXX
        patterns = [
            r'^\+977-[0-9]{10}$',  # +977-9841234567
            r'^98[0-9]{8}$',       # 9841234567
            r'^01-[0-9]{7}$',      # 01-4567890
            r'^[0-9]{10}$'         # 9841234567
        ]
        return any(re.match(pattern, phone) for pattern in patterns)
    
    def validate_password(self, password):
        """Validate password strength"""
        # Minimum 6 characters for simplicity in Nepali context
        return len(password) >= 6
    
    def register_user(self, name, email, phone, location, password):
        """Register new user with validation"""
        # Validate inputs
        if not self.validate_email(email):
            return False
        
        if not self.validate_phone(phone):
            return False
        
        if not self.validate_password(password):
            return False
        
        if len(name.strip()) < 2:
            return False
        
        if len(location.strip()) < 2:
            return False
        
        # Hash password and create user
        password_hash = self.hash_password(password)
        user_id = self.db_manager.create_user(name.strip(), email.lower(), phone, location.strip(), password_hash)
        
        return user_id is not None
    
    def authenticate_user(self, email, password):
        """Authenticate user login"""
        if not email or not password:
            return None
        
        user = self.db_manager.get_user_by_email(email.lower())
        if not user:
            return None
        
        # Check password
        password_hash = self.hash_password(password)
        if user['password_hash'] == password_hash:
            # Return user info without password hash
            return {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'phone': user['phone'],
                'location': user['location'],
                'role': user['role'],
                'created_at': user['created_at']
            }
        
        return None
    
    def change_password(self, user_id, old_password, new_password):
        """Change user password"""
        user = self.db_manager.get_user_by_id(user_id)
        if not user:
            return False
        
        # Verify old password
        old_password_hash = self.hash_password(old_password)
        if user['password_hash'] != old_password_hash:
            return False
        
        # Validate new password
        if not self.validate_password(new_password):
            return False
        
        # Update password
        new_password_hash = self.hash_password(new_password)
        return self.db_manager.update_user_password(user_id, new_password_hash)
