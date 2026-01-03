# 🧩 Python Data Engineering Pipeline with Excel Output

## 📌 Project Description

This project demonstrates a **complete data engineering pipeline built with Python**, designed to combine data from **SQL databases** and **external APIs**, process it using **Pandas and NumPy**, and produce **clean, structured Excel reports** ready for business use.

The pipeline automates repetitive data preparation tasks by applying **extraction, transformation, validation, and export logic**, ensuring reliable and consistent outputs without manual Excel processing.

---

## 🎯 Project Goals

* Automate data processing workflows using Python
* Integrate data from SQL databases and external APIs
* Eliminate manual Excel transformations
* Ensure data quality and consistency
* Produce business-ready Excel outputs
* Build a reusable and scalable ETL pipeline

---

## 🏗 Architecture Overview

The pipeline follows a classic **ETL (Extract → Transform → Load)** approach, combining **database-driven data** and **API-based data sources**:

1. **Extract** – Load structured data from SQL databases and unstructured/semi-structured data from APIs
2. **Transform** – Clean, normalize, and enrich data
3. **Validate** – Apply schema and logic checks
4. **Load** – Export structured Excel reports

---

## 🔄 Pipeline Workflow

```
SQL Databases + API Endpoints
   ↓
Data Extraction
   ↓
Data Cleaning & Transformation
   ↓
Validation & Quality Checks
   ↓
Excel Report Generation
   ↓
Business-Ready Output
```

---

## 📂 Project Structure

```
data-engineering-pipeline/
│
├── data/
│   ├── raw/              # Raw input files
│   ├── processed/        # Cleaned intermediate data
│   └── output/           # Final Excel reports
│
├── src/
│   ├── extract.py        # Data ingestion logic
│   ├── transform.py     # Cleaning & transformations
│   ├── validate.py      # Data quality checks
│   ├── export_excel.py  # Excel output generation
│   └── pipeline.py      # Pipeline orchestration
│
├── config/
│   └── settings.yaml    # Pipeline configuration
│
├── logs/
│   └── pipeline.log     # Execution logs
│
├── requirements.txt
└── README.md
```

---

## 🧪 Data Processing Logic

### Extraction

* Reads data from SQL databases using queries
* Fetches data from external APIs
* Handles schema differences between sources
* Performs basic validation during ingestion

### Transformation

* Merges SQL and API datasets using Pandas
* Cleans missing and inconsistent values
* Aligns schemas and data types
* Applies business logic and calculations using NumPy
* Creates derived and aggregated fields
* Removes duplicates and resolves conflicts

### Validation

* Schema validation
* Row-level consistency checks
* Logical validations
* Error logging and reporting

---

## 📊 Google Sheets Output Structure

Instead of exporting static Excel files, the pipeline **updates a Google Sheet in real time**, making the data instantly available for collaboration and reporting.

The Google Sheet contains multiple tabs:

* **Merged_Data** – Unified dataset from SQL and API sources
* **Summary** – Aggregated metrics and calculated fields
* **Validation_Report** – Data quality and consistency checks
* **Metadata** – Execution details, source counts, timestamps

Each pipeline run performs an **update or overwrite** operation, ensuring the sheet always reflects the latest processed data.

---

The pipeline generates a **multi-sheet Excel report**:

* **Clean_Data** – Normalized dataset ready for analysis
* **Summary** – Aggregated metrics and totals
* **Validation_Report** – Data quality results
* **Metadata** – Execution details and statistics

---

## 🔐 Environment Configuration (.env)

The project uses an **environment-based configuration** to securely manage credentials for APIs, SQL databases, and Google Sheets.

All sensitive information is stored in a `.env` file and is **never hardcoded** in the source code.

### Example `.env` file

```
# SQL Database
SQL_HOST=localhost
SQL_PORT=5432
SQL_DATABASE=analytics_db
SQL_USER=db_user
SQL_PASSWORD=secure_password

# External API
API_BASE_URL=https://api.example.com
API_KEY=your_api_key_here

# Google Sheets
GOOGLE_SHEET_ID=your_google_sheet_id
GOOGLE_SERVICE_ACCOUNT_FILE=service_account.json
```

The pipeline loads environment variables at runtime to establish secure connections and maintain separation between code and credentials.

---

## 🛠 Technologies Used

* Python
* Pandas
* NumPy
* openpyxl / xlsxwriter
* Logging module
* YAML-based configuration

---

## 🚀 How to Run the Project

1. Create a `.env` file with API, SQL, and Google Sheets credentials

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Place SQL queries and API configurations in the config directory

4. Run the pipeline:

```bash
python src/pipeline.py
```

5. View the updated data directly in Google Sheets

---

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Place input files into:

```
data/raw/
```

3. Run the pipeline:

```bash
python src/pipeline.py
```

4. Find the Excel output in:

```
data/output/
```

---

## 💼 Business Value

* Secure credential management using environment variables
* Automated integration of SQL and API data sources
* Real-time updates to Google Sheets (no manual Excel uploads)
* Improved collaboration through shared, always-updated reports
* Reduced operational overhead and human error

---

* Saves time by automating Excel workflows
* Reduces human error
* Improves data reliability and consistency
* Enables repeatable reporting processes
* Scales easily with new data sources

---

## 🔮 Possible Extensions

* Scheduled execution
* Incremental data processing
* Database integration
* Excel templates and styling
* BI tool integration

---

## ✅ Project Outcome

This project demonstrates strong **Python data engineering skills**, practical **ETL architecture design**, and the ability to deliver **business-friendly Excel outputs** through automation and data quality control.
