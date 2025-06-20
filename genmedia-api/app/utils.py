from functools import wraps
from flask import request, jsonify

class VertexAIError(Exception):
    """Custom exception for Vertex AI API errors."""
    def __init__(self, message, details):
        super().__init__(message)
        self.details = details

def require_json(f):
    """A decorator to ensure the request contains JSON."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        kwargs['data'] = request.get_json()
        return f(*args, **kwargs)
    return decorated_function
