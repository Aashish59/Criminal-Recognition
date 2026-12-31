import csv

from app.database import add_person, create_tables, get_people
from app.recognition import get_embedding

create_tables()
saved = [person.image_path for person in get_people()]

with open("data/demo_people.csv", newline="") as file:
    for row in csv.DictReader(file):
        if row["image_path"] in saved:
            print("Already saved:", row["name"])
            continue
        embedding = get_embedding(row["image_path"])
        add_person(row["name"], row["details"], row["image_path"], embedding)
        print("Added:", row["name"])

print("Total people:", len(get_people()))
