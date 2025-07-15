class VertexAIError(Exception):
    """Custom exception for Vertex AI API errors."""

    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


class SignedUrlError(Exception):
    """Custom exception for signed URL generation errors."""

    def __init__(self, message, details=None):
        super().__init__(message)
        self.details = details
