from app.database import add_person, create_tables, get_people, unpack_embedding
from app.recognition import get_embedding

PEOPLE = [
    ("Test Person A", "Fictional demo record", "data/reference/person_a.jpg"),
    ("Test Person B", "Fictional demo record", "data/reference/person_b.jpg"),
]

create_tables()
saved = [person.image_path for person in get_people()]

for name, details, image_path in PEOPLE:
    if image_path in saved:
        print("Already saved:", name)
        continue
    embedding = get_embedding(image_path)
    add_person(name, details, image_path, embedding)
    print("Added:", name)

for person in get_people():
    print(person.id, person.name, len(unpack_embedding(person)))