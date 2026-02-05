from src.main import app

# This file exists to expose the app instance for uvicorn
# The actual application is in src/main.py

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
