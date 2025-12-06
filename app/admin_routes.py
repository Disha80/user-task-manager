from flask import Blueprint, request, jsonify
from app import db
from app.models import User, Task
from app.auth import admin_required
from sqlalchemy.exc import IntegrityError

admin_api = Blueprint('admin_api', __name__)

# ==================== GET ALL USERS (Admin Only) ====================
@admin_api.route('/users', methods=['GET'])
@admin_required
def get_all_users(current_user):
    """
    Get all users in the system (Admin only)
    Query params: ?role=admin (optional filter)
    """
    try:
        # Apply role filter if provided
        role = request.args.get('role')
        
        if role:
            users = User.query.filter_by(role=role.lower()).order_by(User.created_at.desc()).all()
        else:
            users = User.query.order_by(User.created_at.desc()).all()
        
        return jsonify({
            'message': 'Users retrieved successfully',
            'count': len(users),
            'users': [user.to_dict() for user in users]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve users', 'message': str(e)}), 500


# ==================== GET USER BY ID (Admin Only) ====================
@admin_api.route('/users/<int:user_id>', methods=['GET'])
@admin_required
def get_user_by_id(current_user, user_id):
    """
    Get specific user details by ID (Admin only)
    """
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get user's tasks count
        tasks_count = Task.query.filter_by(user_id=user.id).count()
        
        user_data = user.to_dict()
        user_data['tasks_count'] = tasks_count
        
        return jsonify({
            'message': 'User retrieved successfully',
            'user': user_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve user', 'message': str(e)}), 500


# ==================== UPDATE USER ROLE (Admin Only) ====================
@admin_api.route('/users/<int:user_id>/role', methods=['PUT'])
@admin_required
def update_user_role(current_user, user_id):
    """
    Update user role (Admin only)
    Request body: { "role": "user|admin" }
    """
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data or 'role' not in data:
            return jsonify({'error': 'Role is required'}), 400
        
        role = data['role'].lower()
        
        if role not in ['user', 'admin']:
            return jsonify({'error': 'Role must be user or admin'}), 400
        
        user.role = role
        db.session.commit()
        
        return jsonify({
            'message': f'User role updated to {role}',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update user role', 'message': str(e)}), 500


# ==================== DELETE ANY USER (Admin Only) ====================
@admin_api.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(current_user, user_id):
    """
    Delete any user account (Admin only)
    Note: Cannot delete yourself
    """
    try:
        if user_id == current_user.id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_email = user.email
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'message': f'User {user_email} deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete user', 'message': str(e)}), 500


# ==================== GET ALL TASKS (Admin Only) ====================
@admin_api.route('/tasks', methods=['GET'])
@admin_required
def get_all_tasks(current_user):
    """
    Get all tasks from all users (Admin only)
    Query params: ?status=pending&priority=high&user_id=5 (optional filters)
    """
    try:
        query = Task.query
        
        # Apply filters
        status = request.args.get('status')
        priority = request.args.get('priority')
        user_id = request.args.get('user_id')
        
        if status:
            query = query.filter_by(status=status.lower())
        
        if priority:
            query = query.filter_by(priority=priority.lower())
        
        if user_id:
            query = query.filter_by(user_id=int(user_id))
        
        tasks = query.order_by(Task.created_at.desc()).all()
        
        return jsonify({
            'message': 'Tasks retrieved successfully',
            'count': len(tasks),
            'tasks': [task.to_dict() for task in tasks]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve tasks', 'message': str(e)}), 500


# ==================== GET SYSTEM STATISTICS (Admin Only) ====================
@admin_api.route('/stats', methods=['GET'])
@admin_required
def get_stats(current_user):
    """
    Get system statistics (Admin only)
    """
    try:
        total_users = User.query.count()
        total_admins = User.query.filter_by(role='admin').count()
        total_tasks = Task.query.count()
        pending_tasks = Task.query.filter_by(status='pending').count()
        in_progress_tasks = Task.query.filter_by(status='in-progress').count()
        completed_tasks = Task.query.filter_by(status='completed').count()
        
        return jsonify({
            'message': 'Statistics retrieved successfully',
            'stats': {
                'users': {
                    'total': total_users,
                    'admins': total_admins,
                    'regular_users': total_users - total_admins
                },
                'tasks': {
                    'total': total_tasks,
                    'pending': pending_tasks,
                    'in_progress': in_progress_tasks,
                    'completed': completed_tasks
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve statistics', 'message': str(e)}), 500
