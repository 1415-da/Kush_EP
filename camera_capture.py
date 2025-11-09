"""
Camera capture module for capturing user images.
"""
import cv2
import numpy as np
from typing import Optional, Tuple

class CameraCapture:
    def __init__(self, camera_index: int = 0):
        """Initialize camera capture."""
        self.camera_index = camera_index
        self.cap = None
    
    def start_camera(self) -> bool:
        """Start camera capture."""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                return False
            # Set camera resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            return True
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def read_frame(self) -> Optional[np.ndarray]:
        """Read a frame from the camera."""
        if self.cap is None:
            return None
        
        ret, frame = self.cap.read()
        if ret:
            return frame
        return None
    
    def stop_camera(self):
        """Stop camera capture."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def is_camera_available(self) -> bool:
        """Check if camera is available."""
        return self.cap is not None and self.cap.isOpened()
    
    def capture_image(self, save_path: str) -> bool:
        """Capture a single image and save it."""
        if not self.is_camera_available():
            return False
        
        frame = self.read_frame()
        if frame is not None:
            cv2.imwrite(save_path, frame)
            return True
        return False

