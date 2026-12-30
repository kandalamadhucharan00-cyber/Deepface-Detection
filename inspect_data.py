
from pathlib import Path

BASE = Path("datasets/images/8020")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

for split in ["Train", "Valid", "Test"]:
    print(f"\n========== {split} ==========")

    for label in ["Real", "Fake"]:
        folder = BASE / split / label

        if folder.exists():
            count = sum(
                1 for file in folder.rglob("*")
                if file.is_file()
                and file.suffix.lower() in EXTENSIONS
            )
            print(f"{label}: {count} images")
        else:
            print(f"{label}: Folder not found")
