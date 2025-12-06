from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models import User

def token_required(f):
    """
    Decorator to protect routes with JWT authentication.
    Verifies the JWT token and ensures the user exists in the database.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            # Verify JWT token is present and valid
            verify_jwt_in_request()
            
            # Get user identity from token
            current_user_id = int(get_jwt_identity())
            
            # Check if user still exists in database
            user = User.query.get(current_user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Pass user to the decorated function
            return f(current_user=user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({'error': 'Invalid or expired token', 'message': str(e)}), 401
    
    return decorated


def admin_required(f):
    """
    Decorator to protect routes with admin-only access.
    Requires valid JWT token and admin role.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            # Verify JWT token is present and valid
            verify_jwt_in_request()
            
            # Get user identity from token
            current_user_id = int(get_jwt_identity())
            
            # Check if user exists in database
            user = User.query.get(current_user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Check if user has admin role
            if user.role != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
            
            # Pass user to the decorated function
            return f(current_user=user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({'error': 'Invalid or expired token', 'message': str(e)}), 401
    
    return decorated
