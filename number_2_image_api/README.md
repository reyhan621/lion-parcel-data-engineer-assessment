# Lion Parcel - Image Processing API

## Project Overview

This project is an image-processing API built with **FastAPI** and **OpenCV** for detecting whether an image is blurry.

The API accepts an image URL through `POST /predict`, downloads the image, and calculates its blur score using the variance of the Laplacian method.

> **Assessment status:** Blur detection and dataset processing are implemented. The OpenAI image-description integration is not implemented because no OpenAI API key was provided and this project is intentionally not configured to use a paid API. For a non-blurry image, the API currently returns HTTP `503` rather than generating a description.

## Project Structure

```text
DataEngineer/
├── Number 2_ Image Dataset/
│   ├── Gambar1.jpg
│   ├── Gambar2.jpg
│   └── ...
└── number_2_image_api/
    ├── venv/
    ├── .env
    ├── .gitignore
    ├── main.py
    ├── process_dataset.py
    └── image_results.csv
```

The dataset folder must be located next to `number_2_image_api`, as shown above.

## Requirements

- Python 3.12 (tested with Python 3.12.10)
- The image dataset supplied for the assessment
- Python packages listed below

## Installation

Open PowerShell in the `number_2_image_api` directory.

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --no-cache-dir fastapi uvicorn opencv-python-headless numpy requests python-dotenv openai
```

The `openai` package is installed, but the OpenAI description integration is not currently implemented or configured.

## Configuration

Create a `.env` file in the `number_2_image_api` directory:

```env
BLUR_THRESHOLD=100
```

`BLUR_THRESHOLD` is the initial threshold used by the current implementation. An image with a blur score below this value is classified as `blur`; otherwise, it is treated as non-blurry.

The threshold should be validated against the assessment dataset before being treated as a general-purpose value.

Do not commit `.env` or any API credentials to Git.

## Run the API

Start the FastAPI server:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Open the interactive API documentation:

- http://127.0.0.1:8000/docs

Health-check endpoint:

```http
GET /
```

Example response:

```json
{
  "message": "Lion Parcel Image Processing API is running"
}
```

## Predict Endpoint

Endpoint:

```http
POST /predict
Content-Type: application/json
```

Request body:

```json
{
  "image_url": "https://example.com/image.jpg"
}
```

The image URL must be reachable by the machine running the API.

### Current response behavior

**When the image is classified as blurry** (blur score below the configured threshold):

```json
{
  "result": "blur"
}
```

**When the image is not blurry:**

The current implementation returns HTTP `503` because the required image-description integration is not configured:

```json
{
  "detail": "Image is not blurred, but OpenAI API is not configured."
}
```

This is an explicit limitation of the current implementation. It does not return a generated image description.

## Blur Detection Method

The API:

1. Downloads the image from the supplied URL.
2. Decodes the image using OpenCV.
3. Converts the image to grayscale.
4. Calculates the variance of the Laplacian.
5. Compares the score with `BLUR_THRESHOLD`.

A lower score generally indicates fewer sharp edges and may indicate blur. The threshold is dataset- and image-dependent.

## Process the Local Dataset and Export CSV

The dataset processor reads image files from the sibling folder `Number 2_ Image Dataset`.

Run from the `number_2_image_api` directory:

```powershell
python process_dataset.py
```

The script processes supported `.jpg`, `.jpeg`, and `.png` files and writes:

```text
image_results.csv
```

CSV columns:

| Column | Description |
|---|---|
| `image_name` | Image filename |
| `blur_score` | Variance of the Laplacian |
| `result` | `blur` or `description_unavailable` |
| `description` | Empty because image description is not implemented |

For the 11-image dataset tested during development, the observed results were:

- Total images processed: 11
- Images classified as blur: 4
- Images marked `description_unavailable`: 7

These counts describe the tested dataset and are not guaranteed for other datasets.

## Git Ignore

Use a `.gitignore` file to exclude the virtual environment, environment variables, and generated temporary files:

```gitignore
venv/
.env
__pycache__/
*.pyc
*.log
```

## Known Limitations

- OpenAI image description is not implemented.
- No OpenAI API key or paid API service is used by this project.
- `POST /predict` returns HTTP `503` for non-blurry images until an image-description integration is configured.
- The blur threshold is currently `100` and should be validated for other image sources and conditions.
- The dataset CSV records `description_unavailable` for non-blurry images; it does not contain AI-generated descriptions.

## Next Steps

1. Configure an approved image-description service if access and budget become available.
2. Implement the description integration for non-blurry images.
3. Update `POST /predict` to return the generated description in the required response format.
4. Re-run the endpoint and dataset tests after the integration is added.
