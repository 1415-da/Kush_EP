#!/bin/bash

# Setup script for Face Recognition Attendance System

echo "Setting up Face Recognition Attendance System..."
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed. Please install pip first."
    exit 1
fi

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Check OS and provide dlib installation instructions
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo ""
    echo "macOS detected. If dlib installation fails, try:"
    echo "  brew install cmake"
    echo "  pip3 install dlib"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo ""
    echo "Linux detected. If dlib installation fails, try:"
    echo "  sudo apt-get install cmake"
    echo "  pip3 install dlib"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo ""
    echo "Windows detected. If dlib installation fails, you may need to:"
    echo "  1. Install Visual C++ Build Tools"
    echo "  2. Download dlib wheel from: https://github.com/sachadee/Dlib"
    echo "  3. Or use: pip install dlib"
fi

echo ""
echo "Setup complete!"
echo "Run the application with: python3 attendance_app.py"

