"""Swagger/OpenAPI Configuration"""

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/api/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "User Management & Task API",
        "description": "RESTful API for user management with role-based access control and task management system. Built with Flask, MySQL, and JWT authentication.",
        "contact": {
            "name": "API Support",
            "email": "support@example.com"
        },
        "version": "1.0.0"
    },
    "host": "127.0.0.1:5000",
    "basePath": "/api/v1",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header using the Bearer scheme. Example: \"Authorization: Bearer {token}\""
        }
    },
    "tags": [
        {
            "name": "Authentication",
            "description": "User authentication and registration endpoints"
        },
        {
            "name": "User",
            "description": "User profile management endpoints (requires authentication)"
        },
        {
            "name": "Tasks",
            "description": "Task management endpoints (requires authentication)"
        },
        {
            "name": "Admin",
            "description": "Admin-only endpoints (requires admin role)"
        },
        {
            "name": "System",
            "description": "System health and monitoring endpoints"
        }
    ],
    "definitions": {
        "User": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "name": {"type": "string", "example": "John Doe"},
                "email": {"type": "string", "example": "john@example.com"},
                "role": {"type": "string", "enum": ["user", "admin"], "example": "user"},
                "created_at": {"type": "string", "format": "date-time"},
                "updated_at": {"type": "string", "format": "date-time"}
            }
        },
        "Task": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "title": {"type": "string", "example": "Complete project documentation"},
                "description": {"type": "string", "example": "Write comprehensive API documentation"},
                "status": {"type": "string", "enum": ["pending", "in-progress", "completed"], "example": "pending"},
                "priority": {"type": "string", "enum": ["low", "medium", "high"], "example": "high"},
                "user_id": {"type": "integer", "example": 1},
                "created_at": {"type": "string", "format": "date-time"},
                "updated_at": {"type": "string", "format": "date-time"}
            }
        },
        "Error": {
            "type": "object",
            "properties": {
                "error": {"type": "string", "example": "Error message"}
            }
        }
    }
}
