import sys
import cv2
import fastapi
from deepface import DeepFace

print("Python:", sys.version.split()[0])
print("OpenCV:", cv2.__version__)
print("FastAPI:", fastapi.__version__)
print("DeepFace imported OK")