#!/usr/bin/env python3
import sys
import argparse
from src.collector import run_collector
from src.main import app
import uvicorn


def main():
    parser = argparse.ArgumentParser(description="SysMon - Server Monitoring")
    parser.add_argument("command", choices=["collector", "server"], help="Command to run")
    parser.add_argument("--host", default="0.0.0.0", help="Host for server")
    parser.add_argument("--port", type=int, default=8000, help="Port for server")
    args = parser.parse_args()
    
    if args.command == "collector":
        run_collector()
    else:
        uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()