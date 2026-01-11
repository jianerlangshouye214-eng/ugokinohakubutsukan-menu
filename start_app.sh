#!/bin/bash
echo "Starting Backend..."
./venv/bin/uvicorn backend.main:app --reload &
BACKEND_PID=$!

echo "Backend started with PID $BACKEND_PID"
echo "Opening Frontend..."
open frontend/index.html

echo "Press any key to stop the server..."
read -n 1 -s
kill $BACKEND_PID
echo "Server stopped."
