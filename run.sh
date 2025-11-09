#!/bin/bash

# Run script for Face Recognition Attendance System
# This script ensures the application uses conda Python with all dependencies

echo "Starting Face Recognition Attendance System..."
echo ""

# Check if conda is available
if command -v conda &> /dev/null; then
    echo "Using conda Python environment..."
    conda run -n base python attendance_app.py
else
    echo "Conda not found. Using system Python..."
    echo "Warning: Make sure all dependencies are installed!"
    python3 attendance_app.py
fi

