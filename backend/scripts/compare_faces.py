from pathlib import Path
from deepface import DeepFace

MODEL_NAME = "Facenet512"
TEST_DIR = Path(__file__).resolve().parent.parent / "data" / "test"

def compare(photo_a, photo_b):
  result= DeepFace.verify(
        img1_path=str(TEST_DIR / photo_a),
        img2_path=str(TEST_DIR / photo_b),
        model_name=MODEL_NAME,
        detector_backend="opencv",
        distance_metric="cosine",
  )
  print(photo_a, "vs", photo_b)
  print("Distance:", round(result["distance"], 3))
  print("Threshold:", result["threshold"])

  if result["verified"]:
      print("Possible Match")
    
  else:
      print("No match")
  

compare("person1_a.jpg","person1_b.jpg")
compare("person1_a.jpg","person2.jpg")
#multiplies two embedding and the highest cosine means the best match