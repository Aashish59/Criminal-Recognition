import cv2
import numpy as np
from fastapi import FastAPI, HTTPException, UploadFile
from app.database import create_tables, get_people, unpack_embedding, get_person
from pathlib import Path

from fastapi.responses import FileResponse

from app.recognition import THRESHOLD, cosine_distance, get_embedding


BACKEND_DIR = Path(__file__).resolve().parent.parent

app= FastAPI(title="Face Match Api")
create_tables()



def read_image(file):
  data =file.file.read()#the file's contents as bytes (raw data)
  if not data:
    raise HTTPException(status_code=400, detail="The file is empty")

  pixels = np.frombuffer(data, dtype=np.uint8)#OpenCv needs a numpy array,so this puts bytes into one. uint8 means whole numbers from 0 to 255.Despite the name pixels, these aren't real pixels yet; they're still the compressed JPG data.
  image= cv2.imdecode(pixels, cv2.IMREAD_COLOR)#A JPG file doesn't store the pixels directly. It stores them compressed, squeezed into a kind of code to save space. Decoding means unpacking that code to get the actual pixels back.This decodes the data into a real grid of pixels. IMREAD_COLOR means load it in colour (BGR). If the file isn't an image, you get None, which means "nothing".

  if image is None:
    raise HTTPException(status_code=400, detail="The file is not a valid image")
  
  

  return(image)

def embed_upload(file):
  image = read_image(file)
  try:
    return get_embedding(image)
  except ValueError:
    raise HTTPException(
      status_code=422,
      detail="Please use a clear photo with exactly one face"
    )
@app.get("/health")
def health():
  return{"status": "ok"}

@app.post("/compare")
def compare(photo_a: UploadFile, photo_b: UploadFile):
  embedding_a= embed_upload(photo_a)
  embedding_b= embed_upload(photo_b)
  distance = cosine_distance(embedding_a,embedding_b)
  

  return{
    "distance":round(distance, 3),
    "threshold": THRESHOLD, 
    "possible_match": distance<=THRESHOLD
  }

@app.post("/identify")
def identify(photo: UploadFile):
    embedding = embed_upload(photo)

    best_person = None
    best_distance = None
    for person in get_people():
        distance = cosine_distance(embedding, unpack_embedding(person))
        if best_distance is None or distance < best_distance:
          best_person=person
          best_distance=distance

    if best_person is None:
        raise HTTPException(status_code=404, detail="No people saved yet")

    if best_distance > THRESHOLD:
        return {
          "filename": photo.filename,
          "possible_match": False, "distance": round(best_distance, 3)}

    return {
        "possible_match": True,
        "distance": round(best_distance, 3),
        "person": {
            "id": best_person.id,
            "name":best_person.name,
            "details":best_person.details,
            "image_path": best_person.image_path,
        },
    }

@app.get("/people/{person_id}/photo")
def person_photo(person_id: int):
    person = get_person(person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    photo_file = BACKEND_DIR / person.image_path
    if not photo_file.is_file():
        raise HTTPException(status_code=404, detail="Photo not found")
    return FileResponse(photo_file)
