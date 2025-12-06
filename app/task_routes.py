from flask import Blueprint, request, jsonify
from app import db
from app.models import Task, User
from app.auth import token_required
from sqlalchemy.exc import IntegrityError

task_api = Blueprint('task_api', __name__)

# ==================== CREATE TASK (Protected) ====================
@task_api.route('/tasks', methods=['POST'])
@token_required
def create_task(current_user):
    """
    Create a new task for current user
    Request body: { "title": "string", "description": "string", "priority": "low|medium|high" }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'title' not in data:
            return jsonify({'error': 'Title is required'}), 400
        
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        priority = data.get('priority', 'medium').lower()
        status = data.get('status', 'pending').lower()
        
        # Validate inputs
        if not title or len(title) < 3:
            return jsonify({'error': 'Title must be at least 3 characters long'}), 400
        
        if priority not in ['low', 'medium', 'high']:
            return jsonify({'error': 'Priority must be low, medium, or high'}), 400
        
        if status not in ['pending', 'in-progress', 'completed']:
            return jsonify({'error': 'Status must be pending, in-progress, or completed'}), 400
        
        # Create new task
        new_task = Task(
            title=title,
            description=description,
            priority=priority,
            status=status,
            user_id=current_user.id
        )
        
        db.session.add(new_task)
        db.session.commit()
        
        return jsonify({
            'message': 'Task created successfully',
            'task': new_task.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create task', 'message': str(e)}), 500


# ==================== GET ALL TASKS (Protected) ====================
@task_api.route('/tasks', methods=['GET'])
@token_required
def get_tasks(current_user):
    """
    Get all tasks for current user
    Query params: ?status=pending&priority=high (optional filters)
    """
    try:
        # Start with user's tasks
        query = Task.query.filter_by(user_id=current_user.id)
        
        # Apply filters from query parameters
        status = request.args.get('status')
        priority = request.args.get('priority')
        
        if status:
            query = query.filter_by(status=status.lower())
        
        if priority:
            query = query.filter_by(priority=priority.lower())
        
        tasks = query.order_by(Task.created_at.desc()).all()
        
        return jsonify({
            'message': 'Tasks retrieved successfully',
            'count': len(tasks),
            'tasks': [task.to_dict() for task in tasks]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve tasks', 'message': str(e)}), 500


# ==================== GET SINGLE TASK (Protected) ====================
@task_api.route('/tasks/<int:task_id>', methods=['GET'])
@token_required
def get_task(current_user, task_id):
    """
    Get a specific task by ID
    """
    try:
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        
        if not task:
            return jsonify({'error': 'Task not found or access denied'}), 404
        
        return jsonify({
            'message': 'Task retrieved successfully',
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to retrieve task', 'message': str(e)}), 500


# ==================== UPDATE TASK (Protected) ====================
@task_api.route('/tasks/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    """
    Update a specific task
    Request body: { "title": "string", "description": "string", "status": "string", "priority": "string" }
    """
    try:
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        
        if not task:
            return jsonify({'error': 'Task not found or access denied'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided for update'}), 400
        
        # Update title if provided
        if 'title' in data:
            title = data['title'].strip()
            if not title or len(title) < 3:
                return jsonify({'error': 'Title must be at least 3 characters long'}), 400
            task.title = title
        
        # Update description if provided
        if 'description' in data:
            task.description = data['description'].strip()
        
        # Update status if provided
        if 'status' in data:
            status = data['status'].lower()
            if status not in ['pending', 'in-progress', 'completed']:
                return jsonify({'error': 'Status must be pending, in-progress, or completed'}), 400
            task.status = status
        
        # Update priority if provided
        if 'priority' in data:
            priority = data['priority'].lower()
            if priority not in ['low', 'medium', 'high']:
                return jsonify({'error': 'Priority must be low, medium, or high'}), 400
            task.priority = priority
        
        db.session.commit()
        
        return jsonify({
            'message': 'Task updated successfully',
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update task', 'message': str(e)}), 500


# ==================== DELETE TASK (Protected) ====================
@task_api.route('/tasks/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    """
    Delete a specific task
    """
    try:
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        
        if not task:
            return jsonify({'error': 'Task not found or access denied'}), 404
        
        task_title = task.title
        
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({
            'message': f'Task "{task_title}" deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete task', 'message': str(e)}), 500
