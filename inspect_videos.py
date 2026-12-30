
from pathlib import Path
import json

BASE = Path("datasets/videos")

VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}

print("========== VIDEO DATASET INSPECTION ==========")
print("Location:", BASE.resolve())

if not BASE.exists():
    print("ERROR: Videos folder not found!")
    exit()

videos = [
    p for p in BASE.rglob("*")
    if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
]

print("\nTotal videos:", len(videos))

print("\nFirst 10 videos:")
for video in videos[:10]:
    print(video.name)

metadata_files = list(BASE.rglob("metadata.json"))

print("\n========== METADATA ==========")

if metadata_files:
    for path in metadata_files:
        print("\nFound:", path)

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        print("Total entries:", len(data))

        if isinstance(data, dict):
            for key, value in list(data.items())[:5]:
                print(key, ":", value)
else:
    print("metadata.json not found!")
