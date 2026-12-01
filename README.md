# Lion Parcel – Data Engineer Technical Assessment

This repository contains my technical assessment submission for the **Data Engineer position at Lion Parcel**. It consists of two projects covering data engineering, ETL pipeline development, image processing, and API development.

## Projects Overview

### 1. Retail Transaction ETL Pipeline

An incremental ETL pipeline designed to process retail transaction data from a PostgreSQL source database into a PostgreSQL data warehouse.

**Key Features**
- Extracts transaction data from PostgreSQL.
- Performs incremental data loading using an `updated_at` watermark.
- Applies a 5-minute overlap window to capture updated records.
- Transforms and loads data into the data warehouse.
- Uses UPSERT operations to synchronize records.
- Handles soft-deleted records.
- Implements logging and scheduled execution using Windows Task Scheduler.

**Technologies**
- Python
- PostgreSQL
- SQL
- Psycopg2
- Python-dotenv
- Windows Task Scheduler

[View Number 1 – Retail ETL Pipeline](./number_1_etl/README.md)

---

### 2. Image Processing API

A REST API that receives an image URL and determines whether the image is blurry using OpenCV's Laplacian Variance method.

**Key Features**
- Accepts image URLs through an HTTP POST request.
- Downloads and processes images.
- Detects image blur using Laplacian Variance.
- Returns a JSON response indicating whether an image is blurry.
- Processes a dataset of 11 images.
- Exports image processing results into a CSV file.

**Technologies**
- Python
- FastAPI
- OpenCV
- NumPy
- Requests
- Uvicorn

**API Endpoint**
- `GET /` – API health check.
- `POST /predict` – Image blur detection.
- `GET /docs` – Interactive API documentation.

**Current Limitation**

The OpenAI image description integration for non-blurry images has not been implemented because an API key was not provided. Currently, the API returns HTTP 503 for non-blurry images instead of generating an image description. This limitation is also documented in the project README.

[View Number 2 – Image Processing API](./number_2_image_api/README.md)

---

## Repository Structure

```text
lion-parcel-data-engineer-assessment/
│
├── Number 2_ Image Dataset/
│   ├── Gambar1.jpg
│   ├── Gambar2.jpg
│   └── ... Gambar11.jpg
│
├── number_1_etl/
│   ├── script/
│   ├── etl_pipeline.py
│   ├── run_etl.bat
│   ├── .env.example
│   ├── .gitignore
│   └── README.md
│
├── number_2_image_api/
│   ├── main.py
│   ├── process_dataset.py
│   ├── image_results.csv
│   ├── requirements.txt
│   ├── .gitignore
│   └── README.md
│
└── README.md
```

## Getting Started

Each project has its own README containing installation instructions, configuration details, and execution steps.

Please refer to the individual project documentation:

1. [Number 1 – Retail Transaction ETL Pipeline](./number_1_etl/README.md)
2. [Number 2 – Image Processing API](./number_2_image_api/README.md)

## Author

**Reyhan Muhammad Fauzan**

GitHub: [@reyhan621](https://github.com/reyhan621)

---

*Submitted as part of the Lion Parcel Data Engineer Technical Assessment.*
