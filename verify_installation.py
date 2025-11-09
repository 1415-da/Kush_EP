#!/usr/bin/env python
"""
Verification script to check if all dependencies are installed correctly.
"""
import sys

def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        module = __import__(import_name)
        version = getattr(module, '__version__', 'installed')
        print(f"✅ {package_name}: {version}")
        return True
    except ImportError as e:
        print(f"❌ {package_name}: NOT INSTALLED - {e}")
        return False

def main():
    print("=" * 50)
    print("Face Recognition Attendance System - Installation Check")
    print("=" * 50)
    print(f"\nPython version: {sys.version}\n")
    
    packages = [
        ("numpy", "numpy"),
        ("opencv-python", "cv2"),
        ("dlib", "dlib"),
        ("face_recognition", "face_recognition"),
        ("Pillow", "PIL"),
    ]
    
    all_ok = True
    for package_name, import_name in packages:
        if not check_package(package_name, import_name):
            all_ok = False
    
    print("\n" + "=" * 50)
    if all_ok:
        print("✅ All packages are installed correctly!")
        print("\nYou can now run the application with:")
        print("  conda run -n base python attendance_app.py")
        print("  OR")
        print("  ./run.sh")
    else:
        print("❌ Some packages are missing!")
        print("\nPlease install missing packages using:")
        print("  conda install -c conda-forge dlib face_recognition opencv -y")
        print("  pip install -r requirements.txt")
    print("=" * 50)

if __name__ == "__main__":
    main()

