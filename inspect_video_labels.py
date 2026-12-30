
import json
from pathlib import Path
from collections import Counter

BASE = Path("datasets/videos")

metadata_path = BASE / "metadata.json"

with open(metadata_path, "r", encoding="utf-8") as f:
    metadata = json.load(f)

labels = Counter()
splits = Counter()
missing_files = []
fake_originals = 0

for filename, details in metadata.items():
    label = details.get("label", "UNKNOWN").upper()
    split = details.get("split", "UNKNOWN")

    labels[label] += 1
    splits[split] += 1

    if label == "FAKE" and details.get("original"):
        fake_originals += 1

    if not (BASE / "test_videos" / filename).exists():
        # Also check other folders under videos
        matches = list(BASE.rglob(filename))
        if not matches:
            missing_files.append(filename)

print("========== VIDEO LABEL SUMMARY ==========")
print("Total metadata entries:", len(metadata))
print("REAL videos:", labels["REAL"])
print("FAKE videos:", labels["FAKE"])
print("Other labels:", {
    k: v for k, v in labels.items()
    if k not in ["REAL", "FAKE"]
})

print("\n========== SPLIT SUMMARY ==========")
for name, count in splits.items():
    print(name, ":", count)

print("\nFake videos with original references:", fake_originals)
print("Missing video files:", len(missing_files))

if missing_files:
    print("Examples:", missing_files[:10])
