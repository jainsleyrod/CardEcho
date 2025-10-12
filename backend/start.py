#!/usr/bin/env python3
"""
Start the FastAPI backend server for CardEcho Dashboard
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
