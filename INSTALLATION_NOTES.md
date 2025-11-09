# Installation Notes

## Important: Python Environment

This project uses `dlib` and `face_recognition` which can be difficult to install with pip, especially on macOS with Python 3.13+.

## Recommended Installation Method (macOS with Python 3.13+)

Since you're using Python 3.13, we recommend using **conda** to install the critical packages:

```bash
# Install dlib, face_recognition, and opencv via conda
conda install -c conda-forge dlib face_recognition opencv -y

# Install remaining packages via pip
pip install -r requirements.txt
```

## Running the Application

**Important**: Make sure you're using the conda Python environment:

```bash
# Option 1: Activate conda environment first
conda activate base
python attendance_app.py

# Option 2: Use conda run to ensure conda Python is used
conda run -n base python attendance_app.py

# Option 3: Use conda's Python directly
/Users/gaurav/miniconda3/bin/python attendance_app.py
```

## Verify Installation

To verify all packages are installed correctly:

```bash
conda run python -c "import face_recognition; import cv2; import dlib; print('All packages imported successfully!')"
```

## Troubleshooting

### Package not found errors
If you get `ModuleNotFoundError`, make sure you're using the conda Python:
- Check which Python: `which python3`
- Use conda Python: `conda run python attendance_app.py`

### Camera not working
- Make sure your camera is not being used by another application
- Check camera permissions in System Settings
- Try clicking "Refresh Camera" in the app

### Face recognition issues
- Ensure good lighting when capturing faces
- Face the camera directly
- Make sure your face is clearly visible
- Remove glasses if they cause issues

