from dotenv import load_dotenv
import os
import uvicorn
from app import create_app
# from app.mcp.main import mount_mcp_app

load_dotenv()

app = create_app()

# Mount the MCP application
# mount_mcp_app(app)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    uvicorn.run(app, host="0.0.0.0", port=port)
