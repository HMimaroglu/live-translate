#!/usr/bin/env python3
"""Entry point for the Live Translate application."""
import uvicorn
from server.config import Config


def main():
    config = Config()
    print(f"\n  Live Translate")
    print(f"  http://localhost:{config.port}\n")
    uvicorn.run(
        "server.app:app",
        host="0.0.0.0",
        port=config.port,
        reload=config.debug,
    )


if __name__ == "__main__":
    main()
