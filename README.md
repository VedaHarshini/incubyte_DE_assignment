
# SkyPoints – Data Engineering Assessment

## 1. Project Overview

SkyPoints is a global airline loyalty program that allows members to access partner lounges, redeem miles, and track their membership tier status.

The objective of this project is to build an ETL pipeline that processes two daily data feeds:

1. **Member Profile Feed:** A flat-file feed containing member information such as member name, member ID, enrollment date, last flight date, tier code, country, and date of birth.
2. **Redemption Feed:** A semi-structured JSON feed containing mileage redemption transactions from partner airlines.

The pipeline processes these feeds, performs data transformations and validations, and makes the data available in queryable tables.

## 2. Key Objectives

- Load incoming source files into raw/landing tables.
- Transform and standardize member profile data in staging tables.
- Derive member age from date of birth.
- Identify stale members whose last flight was more than 90 days ago.
- Separate member records into country-specific target tables.
- Demonstrate the latest-record-wins approach when a member moves between countries.
- Parse and flatten JSON redemption transactions into a queryable table.
- Join redemption transactions with member profile data.
- Perform data-quality validations, including mandatory-field checks and key-column uniqueness.
- Consider scalability and reliability for processing billions of records daily.

## 3. Technology Stack

- **Programming Language:** Python
- **Database / SQL Engine:** DuckDB
- **Data Processing:** SQL and Python
- **Source Formats:** CSV and JSON
- **Development Environment:** GitHub Codespaces
- **Version Control:** Git and GitHub
- **Testing:** Python unittest

## 4. Project Architecture

The pipeline follows a layered ETL architecture.

```text
                 SOURCE FILES
                      |
          +-----------+-----------+
          |                       |
     Member CSV Files        Redemption JSON
          |                       |
          v                       v
      RAW LAYER                JSON PARSING
          |                       |
   +------+------+                v
   |      |      |       REDEMPTION TRANSACTIONS
 India   USA   Australia          |
   |      |      |                |
   +------+------+                |
          |                       |
          v                       |
     STAGING LAYER                |
          |                       |
   Data Cleaning                  |
   Date Standardization           |
   Age Calculation                |
   Stale Member Flag              |
   Data Validations               |
          |                       |
          v                       |
    CONSOLIDATED STAGING          |
          |                       |
          v                       |
   COUNTRY TARGET TABLES          |
   India / USA / Australia        |
          |                       |
          +-----------+-----------+
                      |
                      v
             MEMBER-REDEMPTION
                    JOIN
```

### Processing Layers

1. **Raw Layer:** Stores original source records with minimal transformation.
2. **Staging Layer:** Standardizes source columns, parses dates, and derives additional fields.
3. **Consolidated Staging:** Combines records from all country staging tables into a common structure.
4. **Target Layer:** Separates valid member records into country-specific tables.
5. **Redemption Layer:** Converts nested JSON redemption data into individual transaction records.

## 5. Project Structure

```text
incubyte_DE_assignment/
│
├── README.md
│
├── data/
│   ├── raw/
│   │   ├── IND(in).csv
│   │   ├── USA(in).csv
│   │   ├── AUS(Sheet1).csv
│   │   └── redemptions.json
│   │
│   └── processed/
│
├── docs/
│   └── schema.sql
│
├── src/
│   ├── inspect_sources.py
│   ├── load_raw.py
│   ├── create_staging.py
│   ├── validate_data.py
│   ├── consolidate_staging.py
│   ├── create_targets.py
│   ├── flatten_redemptions.py
│   ├── join_redemptions.py
│   └── latest_record_wins.py
│
├── tests/
│   └── test_pipeline.py
│
└── .gitignore
```

**Note:** `incubyte.db` is generated when the scripts execute and is excluded from Git using `.gitignore`.

## 6. Execution Flow

The project is divided into Python scripts, with each script handling a specific pipeline responsibility.

| Script | Responsibility |
|---|---|
| `inspect_sources.py` | Inspects source CSV files and their structures. |
| `load_raw.py` | Loads original CSV records into raw DuckDB tables. |
| `create_staging.py` | Standardizes source columns, parses dates, and derives Age and Stale_Member. |
| `validate_data.py` | Checks mandatory fields, invalid dates, and duplicate values. Creates a rejected-members table. |
| `consolidate_staging.py` | Combines country staging tables into one consolidated staging table. |
| `create_targets.py` | Splits valid records into country-specific target tables. |
| `flatten_redemptions.py` | Parses the JSON feed and creates individual redemption transaction records. |
| `join_redemptions.py` | Demonstrates joining redemption transactions with member profiles. |
| `latest_record_wins.py` | Demonstrates latest-record-wins logic using sample member records and timestamps. |

### Database Tables Created

**Raw Layer**
- `raw_india`
- `raw_usa`
- `raw_australia`

**Staging Layer**
- `staging_india`
- `staging_usa`
- `staging_australia`
- `staging_all`

**Target Layer**
- `target_india`
- `target_usa`
- `target_australia`

**Redemption Layer**
- `redemption_transactions`

**Data Quality**
- `rejected_members`

**Latest Record Wins Demonstration**
- `member_history_demo`
- `latest_members_demo`
- `demo_target_india`
- `demo_target_usa`

## 7. Data Transformation Logic

### 7.1 Raw Data Ingestion

The original CSV files are loaded into DuckDB raw tables.

The source columns are initially preserved as VARCHAR to avoid premature conversion failures caused by inconsistent date formats and invalid source values.

### 7.2 Staging Transformations

The staging layer standardizes the source data into a common structure.

Common columns include:

- `member_id`
- `member_name`
- `dob`
- `tier_code`
- `enrollment_date`
- `member_type`
- `flight_date`
- `country`
- `age`
- `stale_member`

Country-specific transformations are applied based on the source file format.

### 7.3 Age Calculation

Age is derived using the member's date of birth and the current processing date.

The calculation considers whether the member's birthday has occurred in the current year.

If DOB is unavailable or invalid, Age is set to NULL.

### 7.4 Stale Member Calculation

A member is considered stale when the number of days since their last flight is greater than 90 days.

```sql
CASE
    WHEN flight_date IS NULL THEN NULL
    WHEN CURRENT_DATE - flight_date > 90 THEN TRUE
    ELSE FALSE
END AS stale_member
```

A missing flight date does not automatically make a member record invalid because Last Flight Date is optional.

### 7.5 Country-wise Target Loading

The consolidated staging table is used to populate country-specific target tables.

The current prototype creates:

- `target_india`
- `target_usa`
- `target_australia`

Records with invalid or missing mandatory enrollment dates are excluded from the current target tables.

The latest-record-wins requirement is demonstrated separately because the supplied data does not provide sufficient information to implement reliable global deduplication.

### 7.6 Latest Record Wins Logic

The assessment requires the latest member record to determine the country-specific target table when a member moves between countries.

The demonstration uses:

- `ROW_NUMBER()` with `PARTITION BY member_id`.
- `ORDER BY source_updated_at DESC` to rank records.
- Only the latest record (`row_num = 1`) is retained.
- Separate demonstration target tables are created based on the latest country.

A demonstration is available in `src/latest_record_wins.py`.

**Limitation:** The supplied CSV files do not contain a globally unique member identifier or a source profile update timestamp. Therefore, the demonstration uses synthetic member records and timestamps. The latest-record-wins logic is not integrated into the actual country target tables.

**Production requirement:** The source system must provide a confirmed global member identifier and reliable profile update timestamp before this logic can be implemented correctly.

## 8. Data Quality Findings and Design Assumptions

During source-data inspection and transformation, the following issues were identified.

### 8.1 Source Data Issues

| Source | Issue Identified | Handling |
|---|---|---|
| India CSV | DOB, enrollment date, and flight date use M/D/YYYY format. | Standardized into DATE columns. |
| USA CSV | Dates use compact numeric formats such as 6152022. | Left-padded to eight digits and parsed using MMDDYYYY. |
| Australia CSV | Mike has DOB recorded as NULL. | Converted to NULL in staging. |
| Australia CSV | Jonnathan has an invalid enrollment date: 2021-13-13. | Converted to NULL using safe date parsing and excluded from the current target table. |
| USA CSV | DOB column is not provided. | DOB and derived Age remain NULL. |
| India CSV | Contains an additional Individual or Corporate column. | Preserved as an optional member_type field in staging. |
| USA and Australia CSVs | Member name Mike appears in both countries. | Flagged as a duplicate key value. No automatic deletion because the records have different IDs and may represent different members. |

### 8.2 Mandatory Field Validation

The assessment specifies the following fields as mandatory:

- Member Name
- Member ID
- Enrollment Date

Last Flight Date is optional and should not cause a record to fail mandatory-field validation.

The validation implementation checks the three mandatory fields.

### 8.3 Key Uniqueness

The assessment's source specification identifies Member Name as the key column and Member ID as a mandatory, non-key field.

The prototype checks Member Name duplicates across the consolidated staging table.

It also checks Member ID duplicates within each country as an additional diagnostic.

The validation identified Mike as a duplicate Member Name across USA and Australia.

The prototype does not automatically deduplicate these records because the available data does not establish whether they represent the same person.

The actual business key should be confirmed with the source-system team before implementing global deduplication.

### 8.4 Invalid Date Handling

The Australia source contains an invalid enrollment date:

`2021-13-13`

Safe date conversion using `TRY_CAST` returns NULL instead of failing the entire transformation.

The mandatory-field validation identifies the affected record.

The record is retained in the `rejected_members` table with the reason:

`Missing or Invalid Enrollment Date`

### 8.5 Rejected Records

A separate `rejected_members` table is created to retain records that fail mandatory-field validation.

This approach helps preserve source data and makes it possible to investigate and correct data-quality issues.

### 8.6 Latest-Record-Wins Limitation

The requirement states that when a member moves from one country to another, the latest record should determine the member's country-specific target table.

However, the supplied CSV files contain IDs 1, 2, and 3 independently in each country.

The data does not provide a confirmed globally unique member identifier or a profile update timestamp.

Therefore, the current prototype performs country-wise splitting but does not claim to implement reliable latest-record-wins processing.

These fields should be clarified with the source-system team before implementing production deduplication logic.

### 8.7 Redemption and Profile Join Limitation

The supplied JSON sample contains member ID `223457`, while the uploaded country CSV files contain IDs `1`, `2`, and `3`.

Consequently, the demonstration LEFT JOIN retains the redemption transactions but returns NULL for member name and country.

In production, the redemption feed should be joined using the confirmed global member identifier.

### 8.8 Additional Source Specification Gap

The assessment's field specification includes Post Code, but the supplied CSV files do not contain a corresponding column.

This field requires clarification before it can be included in the implemented source-to-target mapping.

## 9. JSON Redemption Processing

The partner airline sends a semi-structured JSON feed containing member information and an array of redemption transactions.

The JSON feed is processed using DuckDB JSON functions.

The `json_each()` function expands the redemption array into individual transaction rows.

The resulting `redemption_transactions` table contains:

| Column | Description |
|---|---|
| member_id | Member identifier |
| feed_date | Date on which the feed was generated |
| txn_id | Unique redemption transaction identifier |
| txn_date | Transaction date |
| partner | Partner airline or organization |
| miles_redeemed | Number of miles redeemed |
| status | Transaction status |

### Sample Processing Result

One JSON document containing two redemption entries produces two relational records.

| Member ID | Transaction ID | Partner | Miles Redeemed | Status |
|---|---|---|---:|---|
| 223457 | RX10091 | AeroLink | 12000 | COMPLETED |
| 223457 | RX10092 | SkyPoints | 5000 | PENDING |

### Joining with Member Profiles

The redemption table can be joined with the consolidated member profile table using the confirmed global member identifier.

```sql
SELECT
    r.member_id,
    p.member_name,
    p.country,
    r.txn_id,
    r.txn_date,
    r.partner,
    r.miles_redeemed,
    r.status
FROM redemption_transactions r
LEFT JOIN staging_all p
    ON r.member_id = p.member_id;
```

A LEFT JOIN retains redemption transactions even when a matching member profile is unavailable.

This also helps identify orphan transactions that require investigation.

## 10. Current Prototype Results

The prototype has processed the supplied source files successfully.

| Processing Component | Result |
|---|---:|
| India raw records | 3 |
| USA raw records | 3 |
| Australia raw records | 3 |
| Total member records in staging | 9 |
| India target records | 3 |
| USA target records | 3 |
| Australia target records | 2 |
| Total target records | 8 |
| Flattened redemption transactions | 2 |
| Rejected member records | 1 |

The rejected member is Jonnathan from the Australia source due to an invalid enrollment date.

The redemption-to-profile join returns two transactions, but the member profile fields are NULL because the supplied sample IDs do not match.

The separate latest-record-wins demonstration successfully identifies the latest country for its synthetic sample records.

The automated test suite contains six tests covering raw record counts, staging, rejected records, target counts, and latest-record-wins demonstration logic.

## 11. Scalability and Production Considerations

The assessment expects the process to support billions of records daily.

DuckDB is used here as a lightweight local SQL engine for demonstrating the transformation logic on the supplied sample data. It is not being presented as the production platform for the stated scale.

For production, the architecture should use distributed data processing and scalable storage.

Potential production design considerations include:

- Distributed ingestion of daily flat files and JSON feeds.
- Cloud object storage or a data lake for raw data retention.
- Distributed processing using Apache Spark.
- Partitioning data by processing date and other suitable query dimensions.
- Incremental processing instead of repeatedly processing all historical data.
- Deduplication using a confirmed global member key and source update timestamp.
- Idempotent processing to prevent duplicate records during retries.
- Data-quality checks and rejected-record handling.
- Logging, monitoring, audit tracking, and failure recovery.
- Schema evolution and handling of changing source formats.

A production implementation could use a platform such as Snowflake or a Spark-based data lakehouse, depending on the organization's infrastructure and requirements.

## 12. Running the Project

### Prerequisites

- Python
- DuckDB Python package

Install DuckDB:

```bash
python -m pip install duckdb
```

### Execute the Pipeline

Run the scripts from the project root directory.

```bash
python src/inspect_sources.py

python src/load_raw.py

python src/create_staging.py

python src/consolidate_staging.py

python src/validate_data.py

python src/create_targets.py

python src/flatten_redemptions.py

python src/join_redemptions.py

python src/latest_record_wins.py
```

### Run Automated Tests

Execute the test suite from the project root directory:

```bash
python -m unittest discover -s tests -v
```

The scripts use the DuckDB database file `incubyte.db` to store the intermediate and final tables.

## 13. Future Improvements

- Confirm the globally unique member identifier and source update timestamp.
- Integrate reliable latest-record-wins logic into actual country target loading.
- Align target loading with the rejected-records table.
- Add automated unit and integration tests.
- Add transaction-level and profile-level data-quality checks.
- Add audit columns such as ingestion timestamp, source filename, and processing status.
- Implement incremental and restartable processing.
- Add production monitoring and alerting.
- Add a Snowflake or Spark-based implementation for large-scale processing.

---

**Project:** SkyPoints Data Engineering Assessment  
**Purpose:** Demonstrate an end-to-end ETL pipeline for member profile and redemption data.
