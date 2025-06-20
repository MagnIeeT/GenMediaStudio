class VertexAIError(Exception):
    """Custom exception for Vertex AI API errors."""
    def __init__(self, message, details):
        super().__init__(message)
        self.details = details
