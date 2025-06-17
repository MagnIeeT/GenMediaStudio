from flask import Flask, request, jsonify
from .agent import invoke_agent # Updated import

app = Flask(__name__)

# The ADK agent and its tools are initialized in agent.py when it's imported.
# load_dotenv() is also called in agent.py

@app.route('/')
def home():
    return "Welcome to the GenMedia API!"

@app.route('/interact', methods=['POST'])
def interact_with_agent():
    """
    Endpoint to interact with the ADK agent.
    Expects JSON data in the request body.
    """
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    data = request.get_json()
    
    # Validate incoming data (optional, but recommended)
    if not data or 'query' not in data:
        return jsonify({"error": "Missing 'query' in request data"}), 400

    try:
        # Process the request using the ADK agent
        agent_response = invoke_agent(data) # Call the imported invoke_agent function
        return jsonify(agent_response), 200
    except Exception as e:
        # Log the exception for debugging
        app.logger.error(f"Error interacting with ADK agent: {str(e)}")
        return jsonify({"error": "Failed to process request with ADK agent", "details": str(e)}), 500

if __name__ == '__main__':
    # Note: For development only. Use a production WSGI server (e.g., Gunicorn) for deployment.
    app.run(debug=True, port=5001)
