#!/bin/bash

# Try to activate conda environment
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
    conda activate fastgromacs 2>/dev/null || true
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
    conda activate fastgromacs 2>/dev/null || true
fi

# Ensure dependencies are installed in the active environment
if ! command -v uvicorn &> /dev/null; then
    echo "Installing dependencies..."
    pip install .
fi

# Start Backend
echo "Starting Backend Server..."
uvicorn fastgromacs.server.main:app --reload --port 8000 &
BACKEND_PID=$!

# Start Frontend
echo "Starting Frontend..."
cd ui
npm run dev &
FRONTEND_PID=$!

# Handle shutdown
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT

echo "FastGROMACS UI is running!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"

wait
