import sys
import os
import uvicorn

# Add backend to path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, "backend")
sys.path.insert(0, backend_dir)

print("Starting WisdomSQL Backend Server...")
print("Server URL: http://localhost:8001")
print("API Docs: http://localhost:8001/docs")
print("Press Ctrl+C to stop")
print("-" * 50)

if __name__ == "__main__":
    try:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8001,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nServer stopped")