# Employee Attendance System - Face Recognition

A professional, enterprise-grade Python-based attendance system that uses face recognition to automatically mark employee attendance. Built for companies to efficiently manage employee attendance with a modern, user-friendly interface.

## 🎯 Key Features

### 📊 Dashboard & Analytics
- **Real-time Dashboard**: Live statistics including total employees, today's attendance, departments, and weekly attendance
- **Recent Activity Feed**: View the latest attendance markings
- **Statistics Cards**: Visual representation of key metrics

### 👥 Employee Management
- **Comprehensive Registration**: Register employees with full details (ID, Name, Email, Phone, Department, Position)
- **Employee Search**: Quick search by name, ID, department, or email
- **Employee Editing**: Update employee information
- **Employee Status**: Track active/inactive employees
- **Department Management**: Organize employees by departments

### ✅ Attendance Marking
- **Real-time Face Recognition**: Automatic employee recognition with visual feedback
- **Live Camera Preview**: See yourself with face detection indicators
- **Auto-Recognition Mode**: Automatically detect and recognize employees
- **One-Click Marking**: Simple attendance marking with a single button
- **Duplicate Prevention**: Prevents marking attendance twice in the same day

### 📋 Records & Reports
- **Attendance Records**: View all attendance records with filtering
- **Date Filtering**: Filter records by specific dates
- **Department Filtering**: Filter by department
- **CSV Export**: Export attendance records to CSV for further analysis
- **Attendance Reports**: Generate comprehensive reports with statistics
- **Date Range Reports**: Generate reports for custom date ranges

### 🎨 Professional UI
- **Modern Design**: Clean, professional interface with modern color scheme
- **Tabbed Navigation**: Organized tabs for different features
- **Responsive Layout**: Well-organized layout with proper spacing
- **Professional Styling**: Company-ready interface design

## Requirements

- Python 3.7 or higher
- Webcam/Camera
- Required Python packages (see `requirements.txt`)

## Installation

### Option 1: Using Conda (Recommended for macOS, especially with Python 3.13)

1. **Clone or download this repository**

2. **Install dependencies using conda**:
```bash
conda install -c conda-forge dlib face_recognition opencv -y
```

3. **Install remaining Python packages**:
```bash
pip install -r requirements.txt
```

### Option 2: Using pip only

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

**Note**: On some systems, you may need to install `dlib` separately:
- **Windows**: Download dlib wheel from [here](https://github.com/sachadee/Dlib) or use:
  ```bash
  pip install dlib
  ```
- **macOS**: 
  ```bash
  brew install cmake
  conda install -c conda-forge dlib  # Recommended: use conda instead of pip
  # OR
  pip install dlib  # May fail on Python 3.13+
  ```
- **Linux**:
  ```bash
  sudo apt-get install cmake
  pip install dlib
  ```

**Important**: If you're using Python 3.13 or later, we strongly recommend using conda to install `dlib` and `face_recognition` as pip may have compilation issues.

3. **Run the application**:
```bash
# If using conda (recommended), use conda's Python:
conda run -n base python attendance_app.py

# OR activate conda environment first:
conda activate base
python attendance_app.py

# If using system Python:
python3 attendance_app.py
```

**Note**: If you installed packages via conda, make sure to run the application using conda's Python (see `INSTALLATION_NOTES.md` for details).

## 🚀 Usage Guide

### 1. Register New Employee

1. Go to the **"Employees"** tab
2. Click **"Add Employee"** button
3. Fill in employee details:
   - Employee ID (required)
   - Full Name (required)
   - Email (optional)
   - Phone (optional)
   - Department (optional)
   - Position (optional)
4. Position the employee's face in the camera frame
5. Click **"Capture & Register"** button
6. The system will encode the face and save employee to database

### 2. Mark Attendance

1. Go to the **"Mark Attendance"** tab
2. Position your face in the camera frame
3. Wait for face recognition (green box will appear when recognized)
4. Employee information will be displayed automatically
5. Click **"Mark Attendance"** button
6. Attendance will be marked and confirmation shown

**Note**: 
- Attendance can only be marked once per day per employee
- Enable "Auto-Recognition" for automatic face detection
- Make sure face is clearly visible and well-lit

### 3. View Attendance Records

1. Go to the **"Records"** tab
2. Select date filter (optional)
3. Select department filter (optional)
4. Click **"Filter"** to view filtered records
5. Click **"Export CSV"** to export records to CSV file

### 4. Generate Reports

1. Go to the **"Reports"** tab
2. Select date range (From and To dates)
3. Click **"Generate Report"**
4. View comprehensive attendance statistics and analytics

### 5. Manage Employees

1. Go to the **"Employees"** tab
2. **Search**: Use the search box to find employees
3. **Edit**: Select an employee and click "Edit Employee"
4. **Delete**: Select an employee and click "Delete Employee"
5. **View**: All employees are displayed in the table

## Project Structure

```
.
├── attendance_app.py          # Main application with GUI
├── database.py                # Database management module
├── face_recognition_system.py # Face recognition module
├── camera_capture.py          # Camera capture module
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── attendance.db              # SQLite database (created automatically)
├── user_images/               # User profile images (created automatically)
└── encodings/                 # Face encodings (created automatically)
```

## Database Schema

### Users Table
- `id`: Primary key
- `name`: User name
- `user_id`: Unique user identifier
- `email`: User email (optional)
- `image_path`: Path to user's profile image
- `encoding_path`: Path to face encoding file
- `created_at`: Registration timestamp

### Attendance Table
- `id`: Primary key
- `user_id`: Foreign key to users table
- `name`: User name (for quick reference)
- `date`: Attendance date
- `time`: Attendance time
- `timestamp`: Full timestamp

## How It Works

1. **Face Encoding**: When a user registers, their face is encoded using the `face_recognition` library, which creates a 128-dimensional face encoding vector.

2. **Face Recognition**: When marking attendance, the system:
   - Captures the current camera frame
   - Detects faces in the frame
   - Encodes the detected face
   - Compares it with all registered face encodings
   - Identifies the user if a match is found (within tolerance)

3. **Attendance Marking**: Once a user is recognized, their attendance is marked in the database with the current date and time. The system prevents duplicate attendance entries for the same day.

## Troubleshooting

### Camera not working
- Make sure your camera is connected and not being used by another application
- Try clicking "Refresh Camera" button
- Check camera permissions in your system settings

### Face not detected
- Ensure good lighting conditions
- Face the camera directly
- Make sure your face is clearly visible in the frame
- Remove glasses or adjust lighting if needed

### User not recognized
- Make sure the user is registered
- Try registering again with better lighting
- Check if face is clearly visible in the camera
- The system uses a tolerance of 0.6 - faces that are too different may not be recognized

### Installation issues with dlib
- Follow the installation instructions for your operating system
- On Windows, you may need to install Visual C++ Build Tools
- On Linux, install cmake and other build dependencies

## Future Enhancements

- Export attendance records to CSV/Excel
- Add attendance reports and statistics
- Support for multiple cameras
- Email notifications for attendance
- Admin authentication
- Attendance analytics dashboard
- Batch user registration from images
- Face mask detection

## License

This project is open source and available for educational purposes.

## Acknowledgments

- Uses [face_recognition](https://github.com/ageitgey/face_recognition) library by Adam Geitgey
- Uses OpenCV for camera capture and image processing
- Uses SQLite for database storage
- Uses tkinter for GUI

