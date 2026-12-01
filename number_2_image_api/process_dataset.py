
import os
import csv
import cv2

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR.parent / "Number 2_ Image Dataset"
OUTPUT_FILE = BASE_DIR / "image_results.csv"

load_dotenv(BASE_DIR / ".env")

BLUR_THRESHOLD = float(os.getenv("BLUR_THRESHOLD", "100"))

results = []

blur_count = 0
description_unavailable_count = 0

for image_path in sorted(DATASET_DIR.iterdir()):

    if image_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
        continue

    image = cv2.imread(str(image_path))

    if image is None:
        print(f"Failed to read: {image_path.name}")
        continue

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    if blur_score < BLUR_THRESHOLD:
        result = "blur"
        description = ""
        blur_count += 1
    else:
        result = "description_unavailable"
        description = ""
        description_unavailable_count += 1

    results.append({
        "image_name": image_path.name,
        "blur_score": round(float(blur_score), 2),
        "result": result,
        "description": description
    })

    print(f"{image_path.name}: {result} ({blur_score:.2f})")


with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "image_name",
            "blur_score",
            "result",
            "description"
        ]
    )

    writer.writeheader()
    writer.writerows(results)


print("\n===== DATASET SUMMARY =====")
print(f"Total images: {len(results)}")
print(f"Blur images: {blur_count}")
print(f"Description unavailable: {description_unavailable_count}")
print(f"CSV saved: {OUTPUT_FILE}")
