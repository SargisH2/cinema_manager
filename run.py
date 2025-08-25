#!/usr/bin/env python3
"""
Startup script for the Cinema Manager application.

This module provides the entry point for running the Cinema Manager web application
using uvicorn ASGI server. It starts the server on localhost:8000 with hot reload
enabled for development purposes.
"""

import uvicorn
from typing import NoReturn


def main() -> NoReturn:
    """Start the Cinema Manager application server."""
    print("Starting Cinema Manager...")
    print("Main application: http://localhost:8000")
    print("Admin panel: http://localhost:8000/admin")
    print("API docs: http://localhost:8000/docs")
    print("Default admin: admin/admin123")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
