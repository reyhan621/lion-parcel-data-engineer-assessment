
import os
import requests
import cv2
import numpy as np

from io import BytesIO
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

BLUR_THRESHOLD = float(os.getenv("BLUR_THRESHOLD", "100"))

app = FastAPI(
    title="Lion Parcel Image Processing API",
    description="API for image blur detection",
    version="1.0.0"
)


class ImageRequest(BaseModel):
    image_url: str


def download_image(image_url: str):
    try:
        response = requests.get(
            image_url,
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        image_array = np.frombuffer(response.content, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            raise ValueError("Invalid image format")

        return image

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to download image: {str(error)}"
        )


def calculate_blur_score(image):
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    blur_score = cv2.Laplacian(
        gray_image,
        cv2.CV_64F
    ).var()

    return float(blur_score)


@app.get("/")
def home():
    return {
        "message": "Lion Parcel Image Processing API is running"
    }



@app.post("/predict")
def predict(request: ImageRequest):
    image = download_image(request.image_url)

    blur_score = calculate_blur_score(image)

    # Return blur result immediately
    if blur_score < BLUR_THRESHOLD:
        return {
            "result": "blur"
        }

    # OpenAI integration is not configured
    raise HTTPException(
        status_code=503,
        detail="Image is not blurred, but OpenAI API is not configured."
    )
