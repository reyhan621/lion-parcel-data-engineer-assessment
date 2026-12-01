# Lion Parcel Retail Transactions ETL

## 1. Project Overview

This project implements an incremental ETL (Extract, Transform, Load)
pipeline for retail transaction data. It extracts transaction records
from a PostgreSQL source database, transforms the data, and loads it
into a PostgreSQL Data Warehouse (DWH).

The pipeline supports periodic data synchronization, captures
transaction updates, and handles soft-deleted records while preserving
transaction history in the Data Warehouse.

## 2. Architecture

``` text
PostgreSQL Source Database
        |
        | Extract
        v
Incremental Data Extraction
        |
        | Transform
        v
Data Transformation
        |
        | Load / UPSERT
        v
PostgreSQL Data Warehouse
        |
        v
ETL Watermark Tracking

Windows Task Scheduler
        |
        v
Runs ETL Pipeline Every Hour
```

## 3. Technologies Used

-   **Python** -- ETL development and data processing.
-   **PostgreSQL** -- Source database and Data Warehouse.
-   **Psycopg2** -- PostgreSQL database connectivity.
-   **Python-dotenv** -- Environment variable management.
-   **Windows Task Scheduler** -- Automated hourly execution.

## 4. Database Structure

### Source Database: `retail_db`

  Column              Description
  ------------------- --------------------------------
  `id`                Unique transaction identifier
  `customer_id`       Customer identifier
  `last_status`       Latest transaction status
  `pos_origin`        Origin location
  `pos_destination`   Destination location
  `created_at`        Transaction creation timestamp
  `updated_at`        Last modification timestamp
  `deleted_at`        Soft-delete timestamp

  : `retail_transactions`

### Data Warehouse: `retail_dwh`

**Table: `fact_retail_transactions`**

Stores transaction records synchronized from the source database,
including their latest status and soft-delete information.

Additional column:

-   `dw_loaded_at`: Timestamp indicating when the record was loaded into
    the Data Warehouse.

**Table: `etl_watermarks`**

Stores ETL execution information, including:

-   `pipeline_name`
-   `last_successful_updated_at`
-   `last_run_at`

## 5. ETL Process

### Extract

-   Retrieves records from the PostgreSQL source database.
-   Uses `updated_at` as the incremental extraction reference.
-   Applies a five-minute overlap window to reduce the risk of missing
    updates.

### Transform

-   Processes extracted transaction records.
-   Prepares records for loading into the Data Warehouse.

### Load

-   Uses PostgreSQL UPSERT (`INSERT ... ON CONFLICT DO UPDATE`).
-   Updates existing records when newer source data is available.
-   Prevents duplicate transaction records using the transaction ID as
    the conflict key.

### Watermark Management

-   Tracks the latest successfully processed source timestamp.
-   Updates the watermark after successful loading.
-   Supports subsequent incremental executions.

### Soft Delete Handling

-   Uses the `deleted_at` column to identify soft-deleted transactions.
-   Preserves deleted records in the Data Warehouse.
-   Synchronizes the deletion timestamp without physically removing the
    transaction record.

## 6. Project Structure

``` text
number_1_etl/
│
├── venv/
├── .env
├── .gitignore
├── etl_pipeline.py
├── run_etl.bat
└── etl_pipeline.log
```

> The virtual environment, environment file, and generated log files
> should not be committed to a public GitHub repository.

## 7. Configuration

Create a `.env` file in the project root directory:

``` env
# Source Database
SOURCE_DB_HOST=localhost
SOURCE_DB_PORT=5432
SOURCE_DB_NAME=retail_db
SOURCE_DB_USER=postgres
SOURCE_DB_PASSWORD=your_password

# Data Warehouse
DWH_DB_HOST=localhost
DWH_DB_PORT=5432
DWH_DB_NAME=retail_dwh
DWH_DB_USER=postgres
DWH_DB_PASSWORD=your_password

# ETL Configuration
ETL_OVERLAP_MINUTES=5
```

Replace the database credentials with your local PostgreSQL
configuration.

**Important:** Never upload the actual `.env` file or database
credentials to a public repository.

## 8. Installation and Execution

### Prerequisites

-   Python 3.x
-   PostgreSQL
-   pip

### Install Dependencies

Activate the virtual environment and install the required packages:

``` bash
pip install psycopg2-binary python-dotenv
```

### Run the ETL Pipeline

Execute the following command:

``` bash
python etl_pipeline.py
```

Alternatively, execute the batch file:

``` bash
run_etl.bat
```

## 9. Automated Scheduling

The pipeline is configured to run automatically using Windows Task
Scheduler.

**Schedule configuration:**

-   Trigger: Daily
-   Repeat task every: 1 hour
-   Duration: Indefinitely
-   Action: Execute `run_etl.bat`

This allows the ETL pipeline to perform periodic incremental
synchronization without requiring manual execution.

## 10. Testing and Validation

The following scenarios are used to validate the ETL pipeline:

  -----------------------------------------------------------------------
  Test Scenario                       Expected Result
  ----------------------------------- -----------------------------------
  Initial data extraction             Source records are loaded into the
                                      DWH

  Incremental extraction              New or modified records are
                                      processed

  Transaction status update           Updated status is synchronized

  Soft delete                         Record remains in the DWH with
                                      `deleted_at` populated

  Repeated execution                  Existing records are updated
                                      instead of duplicated

  Watermark tracking                  Successful processing timestamp is
                                      recorded
  -----------------------------------------------------------------------

## 11. Logging and Monitoring

The pipeline generates execution logs in `etl_pipeline.log`.

The logs provide information about:

-   ETL execution start and completion.
-   Number of extracted records.
-   Number of transformed records.
-   Data loading status.
-   Watermark updates.
-   Execution errors.

## 12. Key Features

-   Incremental data extraction.
-   PostgreSQL-to-PostgreSQL data integration.
-   UPSERT-based loading.
-   Duplicate prevention through transaction ID conflict handling.
-   Soft-delete handling with record preservation.
-   Watermark-based incremental processing.
-   Automated hourly execution.
-   Execution logging and monitoring.

------------------------------------------------------------------------

**Project:** Lion Parcel Retail Transactions ETL\
**Category:** Data Engineering / ETL Pipeline\
**Status:** Implementation completed for assessment purposes.
