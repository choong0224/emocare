"""
User Authentication Module
Handles user registration, login, and session management
"""
import bcrypt
from database import db, User


class AuthModule:
    """Handles user authentication operations"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify a password against its hash"""
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            password_hash.encode('utf-8')
        )
    
    @staticmethod
    def register(username: str, email: str, password: str) -> dict:
        """
        Register a new user
        
        Args:
            username: User's chosen username
            email: User's email address
            password: User's password (will be hashed)
            
        Returns:
            dict with success status and message
        """
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            return {'success': False, 'message': 'Username already exists'}
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return {'success': False, 'message': 'Email already registered'}
        
        # Validate email format
        if '@' not in email or '.' not in email:
            return {'success': False, 'message': 'Invalid email format'}
        
        # Create new user
        try:
            password_hash = AuthModule.hash_password(password)
            new_user = User(
                username=username,
                email=email,
                password_hash=password_hash
            )
            db.session.add(new_user)
            db.session.commit()
            
            return {
                'success': True, 
                'message': 'Registration successful',
                'user': new_user.to_dict()
            }
        except Exception as e:
            db.session.rollback()
            return {'success': False, 'message': f'Registration failed: {str(e)}'}
    
    @staticmethod
    def login(email: str, password: str) -> dict:
        """
        Authenticate a user
        
        Args:
            email: User's email
            password: User's password
            
        Returns:
            dict with success status, message, and user data if successful
        """
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return {'success': False, 'message': 'Email not found'}
        
        if not AuthModule.verify_password(password, user.password_hash):
            return {'success': False, 'message': 'Incorrect password'}
        
        return {
            'success': True,
            'message': 'Login successful',
            'user': user.to_dict()
        }
    
    @staticmethod
    def get_user_by_id(user_id: int) -> User:
        """Get user by ID"""
        return User.query.get(user_id)
