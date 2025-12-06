from flask import Blueprint, request, jsonify
from app import db, bcrypt
from app.models import User
from app.auth import token_required
from flask_jwt_extended import create_access_token
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import IntegrityError

api = Blueprint('api', __name__)

# ==================== USER REGISTRATION ====================
@api.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
            - password
          properties:
            name:
              type: string
              example: "John Doe"
            email:
              type: string
              format: email
              example: "john@example.com"
            password:
              type: string
              format: password
              minLength: 6
              example: "password123"
            role:
              type: string
              enum: [user, admin]
              default: user
              example: "user"
    responses:
      201:
        description: User registered successfully
        schema:
          type: object
          properties:
            message:
              type: string
            user:
              $ref: '#/definitions/User'
      400:
        description: Invalid input
        schema:
          $ref: '#/definitions/Error'
      409:
        description: Email already registered
        schema:
          $ref: '#/definitions/Error'
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ('name', 'email', 'password')):
            return jsonify({'error': 'Missing required fields: name, email, password'}), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password')
        role = data.get('role', 'user').lower()  # Default to 'user' role
        
        # Validate inputs
        if not name or len(name) < 2:
            return jsonify({'error': 'Name must be at least 2 characters long'}), 400
        
        if not password or len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters long'}), 400
        
        # Validate role
        if role not in ['user', 'admin']:
            return jsonify({'error': 'Role must be user or admin'}), 400
        
        # Validate email format
        try:
            valid = validate_email(email)
            email = valid.email
        except EmailNotValidError as e:
            return jsonify({'error': f'Invalid email format: {str(e)}'}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409
        
        # Hash password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create new user
        new_user = User(
            name=name,
            email=email,
            password=hashed_password,
            role=role
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': new_user.to_dict()
        }), 201
        
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Email already registered'}), 409
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed', 'message': str(e)}), 500


# ==================== USER LOGIN ====================
@api.route('/login', methods=['POST'])
def login():
    """
    Login user and return JWT token
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              format: email
              example: "john@example.com"
            password:
              type: string
              format: password
              example: "password123"
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            message:
              type: string
            token:
              type: string
              example: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            user:
              $ref: '#/definitions/User'
      401:
        description: Invalid credentials
        schema:
          $ref: '#/definitions/Error'
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ('email', 'password')):
            return jsonify({'error': 'Missing required fields: email, password'}), 400
        
        email = data.get('email', '').strip().lower()
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        # Verify user exists and password is correct
        if not user or not bcrypt.check_password_hash(user.password, password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate JWT token
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Login failed', 'message': str(e)}), 500


# ==================== GET USER DETAILS (Protected) ====================
@api.route('/user', methods=['GET'])
@token_required
def get_user(current_user):
    """
    Get current user details (requires valid JWT token)
    Headers: { "Authorization": "Bearer <token>" }
    """
    try:
        return jsonify({
            'message': 'User details retrieved successfully',
            'user': current_user.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve user details', 'message': str(e)}), 500


# ==================== UPDATE USER DETAILS (Protected) ====================
@api.route('/user', methods=['PUT'])
@token_required
def update_user(current_user):
    """
    Update current user details (requires valid JWT token)
    Request body: { "name": "string", "email": "string" } (both optional)
    Headers: { "Authorization": "Bearer <token>" }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided for update'}), 400
        
        # Update name if provided
        if 'name' in data:
            name = data['name'].strip()
            if not name or len(name) < 2:
                return jsonify({'error': 'Name must be at least 2 characters long'}), 400
            current_user.name = name
        
        # Update email if provided
        if 'email' in data:
            email = data['email'].strip().lower()
            
            # Validate email format
            try:
                valid = validate_email(email)
                email = valid.email
            except EmailNotValidError as e:
                return jsonify({'error': f'Invalid email format: {str(e)}'}), 400
            
            # Check if new email is already taken by another user
            if email != current_user.email:
                existing_user = User.query.filter_by(email=email).first()
                if existing_user:
                    return jsonify({'error': 'Email already in use'}), 409
                current_user.email = email
        
        # Commit changes
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': current_user.to_dict()
        }), 200
        
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Email already in use'}), 409
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Update failed', 'message': str(e)}), 500


# ==================== DELETE USER ACCOUNT (Protected) ====================
@api.route('/user', methods=['DELETE'])
@token_required
def delete_user(current_user):
    """
    Delete current user account (requires valid JWT token)
    Headers: { "Authorization": "Bearer <token>" }
    """
    try:
        user_email = current_user.email
        
        # Delete user from database
        db.session.delete(current_user)
        db.session.commit()
        
        return jsonify({
            'message': f'User account {user_email} deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete user', 'message': str(e)}), 500


# ==================== HEALTH CHECK ====================
@api.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    ---
    tags:
      - System
    responses:
      200:
        description: API is healthy
        schema:
          type: object
          properties:
            status:
              type: string
              example: "healthy"
            message:
              type: string
              example: "API is running"
    """
    return jsonify({'status': 'healthy', 'message': 'API is running'}), 200
