
import json
import cv2
from pathlib import Path

BASE = Path("datasets/videos")

with open(BASE / "metadata.json", "r", encoding="utf-8") as f:
    metadata = json.load(f)

def find_video(filename):
    matches = list(BASE.rglob(filename))
    return matches[0] if matches else None

readable = 0
unreadable = []
missing_originals = []

for filename, details in metadata.items():

    video_path = find_video(filename)

    if video_path is None:
        unreadable.append(filename)
        continue

    cap = cv2.VideoCapture(str(video_path))

    success, frame = cap.read()
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)

    if success and frame is not None:
        readable += 1
    else:
        unreadable.append(filename)

    cap.release()

    original = details.get("original")

    if original and find_video(original) is None:
        missing_originals.append(original)

print("\n========== VIDEO QUALITY REPORT ==========")
print("Total videos:", len(metadata))
print("Readable videos:", readable)
print("Unreadable videos:", len(unreadable))
print("Missing original references:", len(set(missing_originals)))

if unreadable:
    print("Unreadable examples:", unreadable[:10])

if missing_originals:
    print("Missing original examples:", missing_originals[:10])
