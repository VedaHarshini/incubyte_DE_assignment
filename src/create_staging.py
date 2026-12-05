
import duckdb

# Create a connection to our DuckDB database
con = duckdb.connect("incubyte.db")


# ==================================================
# 1. INDIA STAGING TABLE
# ==================================================

con.execute("""
    CREATE OR REPLACE TABLE staging_india AS
    SELECT
        CAST(ID AS VARCHAR) AS member_id,
        TRIM(Name) AS member_name,

        TRY_STRPTIME(DOB, '%m/%d/%Y')::DATE AS dob,

        TRIM(TierCode) AS tier_code,

        TRY_STRPTIME(EnrollmentDate, '%m/%d/%Y')::DATE
            AS enrollment_date,

        TRIM("Individual or Corporate") AS member_type,

        TRY_STRPTIME("Flight Date", '%m/%d/%Y')::DATE
            AS flight_date,

        'IND' AS country,

        CASE
            WHEN TRY_STRPTIME(DOB, '%m/%d/%Y') IS NULL
                THEN NULL
            ELSE
                DATE_DIFF(
                    'year',
                    TRY_STRPTIME(DOB, '%m/%d/%Y')::DATE,
                    CURRENT_DATE
                )
                -
                CASE
                    WHEN STRFTIME(CURRENT_DATE, '%m-%d')
                         < STRFTIME(
                             TRY_STRPTIME(DOB, '%m/%d/%Y')::DATE,
                             '%m-%d'
                         )
                    THEN 1
                    ELSE 0
                END
        END AS age,

        CASE
            WHEN TRY_STRPTIME("Flight Date", '%m/%d/%Y') IS NULL
                THEN NULL
            WHEN CURRENT_DATE -
                 TRY_STRPTIME("Flight Date", '%m/%d/%Y')::DATE > 90
                THEN TRUE
            ELSE FALSE
        END AS stale_member

    FROM raw_india
""")


# Display India staging records
print("\n========== INDIA STAGING DATA ==========")

print(con.execute("""
    SELECT * FROM staging_india
""").fetchall())


# ==================================================
# 2. USA STAGING TABLE
# ==================================================

con.execute("""
    CREATE OR REPLACE TABLE staging_usa AS
    SELECT
        CAST(ID AS VARCHAR) AS member_id,
        TRIM(Name) AS member_name,

        NULL::DATE AS dob,

        TRIM(TierCode) AS tier_code,

        TRY_STRPTIME(
            LPAD(EnrollmentDate, 8, '0'),
            '%m%d%Y'
        )::DATE AS enrollment_date,

        NULL::VARCHAR AS member_type,

        TRY_STRPTIME(
            LPAD(FlightDate, 8, '0'),
            '%m%d%Y'
        )::DATE AS flight_date,

        'USA' AS country,

        NULL::INTEGER AS age,

        CASE
            WHEN TRY_STRPTIME(
                LPAD(FlightDate, 8, '0'),
                '%m%d%Y'
            ) IS NULL
                THEN NULL
            WHEN CURRENT_DATE -
                 TRY_STRPTIME(
                     LPAD(FlightDate, 8, '0'),
                     '%m%d%Y'
                 )::DATE > 90
                THEN TRUE
            ELSE FALSE
        END AS stale_member

    FROM raw_usa
""")


# Display USA staging records
print("\n========== USA STAGING DATA ==========")

print(con.execute("""
    SELECT * FROM staging_usa
""").fetchall())


# ==================================================
# 3. AUSTRALIA STAGING TABLE
# ==================================================

con.execute("""
    CREATE OR REPLACE TABLE staging_australia AS
    SELECT
        CAST("Unique ID" AS VARCHAR) AS member_id,

        TRIM("Member Name") AS member_name,

        TRY_CAST(
            NULLIF(TRIM("Date of Birth"), 'NULL')
            AS DATE
        ) AS dob,

        TRIM("Tier Type") AS tier_code,

        TRY_CAST(
            TRIM("Date of Enrollment")
            AS DATE
        ) AS enrollment_date,

        NULL::VARCHAR AS member_type,

        TRY_CAST(
            TRIM("Date of Flight")
            AS DATE
        ) AS flight_date,

        'AUS' AS country,

        CASE
            WHEN TRY_CAST(
                NULLIF(TRIM("Date of Birth"), 'NULL')
                AS DATE
            ) IS NULL
                THEN NULL
            ELSE
                DATE_DIFF(
                    'year',
                    TRY_CAST(
                        NULLIF(TRIM("Date of Birth"), 'NULL')
                        AS DATE
                    ),
                    CURRENT_DATE
                )
                -
                CASE
                    WHEN STRFTIME(CURRENT_DATE, '%m-%d')
                         < STRFTIME(
                             TRY_CAST(
                                 NULLIF(TRIM("Date of Birth"), 'NULL')
                                 AS DATE
                             ),
                             '%m-%d'
                         )
                    THEN 1
                    ELSE 0
                END
        END AS age,

        CASE
            WHEN TRY_CAST(
                TRIM("Date of Flight")
                AS DATE
            ) IS NULL
                THEN NULL
            WHEN CURRENT_DATE -
                 TRY_CAST(
                     TRIM("Date of Flight")
                     AS DATE
                 ) > 90
                THEN TRUE
            ELSE FALSE
        END AS stale_member

    FROM raw_australia
""")


# Display Australia staging records
print("\n========== AUSTRALIA STAGING DATA ==========")

print(con.execute("""
    SELECT * FROM staging_australia
""").fetchall())


# ==================================================
# 4. CLOSE DATABASE CONNECTION
# ==================================================

con.close()

print("\nIndia, USA and Australia staging completed successfully!")
