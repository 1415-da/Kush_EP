# Quick Start Guide

## Installation (5 minutes)

### Step 1: Install Python
Make sure you have Python 3.7 or higher installed:
```bash
python3 --version
```

### Step 2: Install Dependencies

**On macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

**On Windows:**
```bash
pip install -r requirements.txt
```

**Note**: If `dlib` installation fails:
- **macOS**: `brew install cmake && pip3 install dlib`
- **Linux**: `sudo apt-get install cmake && pip3 install dlib`
- **Windows**: Install Visual C++ Build Tools or download dlib wheel from [here](https://github.com/sachadee/Dlib)

### Step 3: Run the Application
```bash
python3 attendance_app.py
```

## First Time Setup

1. **Register Users**:
   - Click "Register New User"
   - Enter name, user ID, and email (optional)
   - Position face in camera and click OK
   - Wait for confirmation

2. **Mark Attendance**:
   - Click "Mark Attendance"
   - Position face in camera
   - Click "Mark Done"
   - Attendance will be marked automatically

3. **View Records**:
   - Click "View Attendance" to see all records
   - Filter by date if needed

## Troubleshooting

### Camera Issues
- Make sure camera is not being used by another app
- Click "Refresh Camera" button
- Check camera permissions in system settings

### Face Not Detected
- Ensure good lighting
- Face camera directly
- Remove glasses if needed
- Keep face clearly visible

### User Not Recognized
- Re-register with better lighting
- Make sure face is clearly visible
- Check if user is registered in database

## System Requirements

- Python 3.7+
- Webcam/Camera
- 2GB RAM minimum
- Internet connection (for initial package installation)

## Support

For issues or questions, check the main README.md file for detailed documentation.

