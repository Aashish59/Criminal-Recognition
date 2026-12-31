import numpy as np
from deepface import DeepFace

MODEL_NAME = "Facenet512"
THRESHOLD=0.30

def get_embedding(image):
  faces =DeepFace.represent(
    img_path=image,
    model_name=MODEL_NAME,
    detector_backend="retinaface"
  )
  if len(faces) > 1:
    raise ValueError("More than one face found")
  return np.array(faces[0]["embedding"])

def cosine_distance(a,b):
  similarity =np.dot(a,b)/(np.linalg.norm(a) * np.linalg.norm(b))
  return float(1-similarity)

  #so cosine caluclates the distance between two by two arrows. suppose [3, 4] means "go 3 right and 4 up". Draw a line from the start to that point, and you have an arrow. [6, 8] points the same way but is twice as long.

  #here to calculate the length we use pythagoras theorem= 3^2+4^2=25 and root over 25 which would be 5. so the length of a is 5 and the length of b would be 10

  #This is all what np.liang.norm does.

  #then it multiplies two lenghts

  #then it divides the dot product(a*b)=50 with the result of multiplying two lengths. This is the similarity

  #now to calculate the distance it subtracts it from 1

  #in conclusion cosine is using an arrow for a and b and the higher distance means low similarity chance and lower distance means lower distance 


# Cosine compares the direction of two arrows, not their length.
# [3, 4] means "go 3 right and 4 up". [6, 8] points the same way
# but is twice as long.
#
# 1. np.dot(a, b): multiply matching numbers and add them up
#    (3*6) + (4*8) = 50
# 2. np.linalg.norm: find each length using Pythagoras
#    a = sqrt(3^2 + 4^2) = 5,  b = sqrt(6^2 + 8^2) = 10
# 3. Multiply the two lengths: 5 * 10 = 50
# 4. similarity = dot product / lengths multiplied = 50 / 50 = 1
# 5. distance = 1 - similarity = 0
#
# Low distance = high similarity = possible match
# High distance = low similarity = no match
  