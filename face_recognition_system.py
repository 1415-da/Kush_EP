"""
Face recognition system for user identification.
"""
import face_recognition
import cv2
import numpy as np
import os
import pickle
from typing import List, Tuple, Optional

class FaceRecognitionSystem:
    def __init__(self, encodings_dir: str = "encodings"):
        """Initialize face recognition system."""
        self.encodings_dir = encodings_dir
        os.makedirs(encodings_dir, exist_ok=True)
        self.known_encodings = []
        self.known_user_ids = []
        self.load_encodings()
    
    def load_encodings(self):
        """Load all face encodings from the encodings directory."""
        self.known_encodings = []
        self.known_user_ids = []
        
        if not os.path.exists(self.encodings_dir):
            return
        
        for filename in os.listdir(self.encodings_dir):
            if filename.endswith('.pkl'):
                user_id = filename.replace('.pkl', '')
                encoding_path = os.path.join(self.encodings_dir, filename)
                
                try:
                    with open(encoding_path, 'rb') as f:
                        encoding = pickle.load(f)
                    if encoding and len(encoding) > 0:
                        self.known_encodings.append(encoding[0])
                        self.known_user_ids.append(user_id)
                except Exception as e:
                    print(f"Error loading encoding for {user_id}: {e}")
    
    def encode_face(self, image_path: str) -> Optional[np.ndarray]:
        """Encode a face from an image file."""
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            
            if len(encodings) > 0:
                return encodings[0]
            else:
                print(f"No face found in image: {image_path}")
                return None
        except Exception as e:
            print(f"Error encoding face: {e}")
            return None
    
    def encode_face_from_frame(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """Encode a face from a video frame (BGR format)."""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(rgb_frame)
            
            if len(encodings) > 0:
                return encodings[0]
            else:
                return None
        except Exception as e:
            print(f"Error encoding face from frame: {e}")
            return None
    
    def save_encoding(self, user_id: str, encoding: np.ndarray) -> bool:
        """Save face encoding to file."""
        try:
            encoding_path = os.path.join(self.encodings_dir, f"{user_id}.pkl")
            with open(encoding_path, 'wb') as f:
                pickle.dump([encoding], f)
            
            # Reload encodings to include the new one
            self.load_encodings()
            return True
        except Exception as e:
            print(f"Error saving encoding: {e}")
            return False
    
    def recognize_face(self, frame: np.ndarray, tolerance: float = 0.6) -> Optional[Tuple[str, float]]:
        """
        Recognize a face in the frame.
        Returns (user_id, distance) if match found, None otherwise.
        """
        if len(self.known_encodings) == 0:
            return None
        
        # Encode face from frame
        face_encoding = self.encode_face_from_frame(frame)
        
        if face_encoding is None:
            return None
        
        # Compare with known encodings
        distances = face_recognition.face_distance(self.known_encodings, face_encoding)
        min_distance_idx = np.argmin(distances)
        min_distance = distances[min_distance_idx]
        
        # Check if distance is below tolerance threshold
        if min_distance <= tolerance:
            user_id = self.known_user_ids[min_distance_idx]
            return (user_id, min_distance)
        
        return None
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect all faces in the frame. Returns list of (top, right, bottom, left) coordinates."""
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            return face_locations
        except Exception as e:
            print(f"Error detecting faces: {e}")
            return []

