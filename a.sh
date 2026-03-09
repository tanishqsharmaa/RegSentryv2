#!/bin/bash

echo "Starting backend..."

cd backend || exit

# activate venv (cross-platform)
source virt/Scripts/activate 2>/dev/null || source virt/bin/activate || source venv/Scripts/activate 2>/dev/null || source venv/bin/activate

# IMPORTANT: run from backend root
uvicorn app.main:app --reload &

BACKEND_PID=$!
echo "Backend running with PID $BACKEND_PID"

cd ..

echo "Starting frontend..."

cd frontend || exit
npm run dev &

FRONTEND_PID=$!
echo "Frontend running with PID $FRONTEND_PID"

echo "Both servers started successfully."
wait