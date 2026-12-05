
import duckdb

con = duckdb.connect("incubyte.db")


# 1. MANDATORY FIELD VALIDATION
# Member Name, Member ID and Enrollment Date are mandatory.
# Flight Date is optional.

print("\n========== MANDATORY FIELD VALIDATION ==========")

mandatory_checks = [
    ("member_name", "Member Name"),
    ("member_id", "Member ID"),
    ("enrollment_date", "Enrollment Date")
]

for column, label in mandatory_checks:
    result = con.execute(f"""
        SELECT country, member_id, member_name
        FROM staging_all
        WHERE {column} IS NULL
           OR TRIM(CAST({column} AS VARCHAR)) = ''
    """).fetchall()

    print(f"\nMissing {label}:")
    print(result if result else "No issues found")


# 2. KEY COLUMN UNIQUENESS
# The assessment identifies Member Name as the key column.

print("\n========== MEMBER NAME DUPLICATES ==========")

duplicates = con.execute("""
    SELECT
        member_name,
        COUNT(*) AS record_count
    FROM staging_all
    GROUP BY member_name
    HAVING COUNT(*) > 1
""").fetchall()

print(duplicates if duplicates else "No duplicate member names found")


# 3. ADDITIONAL MEMBER ID DUPLICATE CHECK
# Diagnostic check within each country.

print("\n========== MEMBER ID DUPLICATES ==========")

id_duplicates = con.execute("""
    SELECT
        country,
        member_id,
        COUNT(*) AS record_count
    FROM staging_all
    GROUP BY country, member_id
    HAVING COUNT(*) > 1
""").fetchall()

print(id_duplicates if id_duplicates else "No duplicate IDs within countries")


# 4. INVALID AUSTRALIA ENROLLMENT DATE

print("\n========== INVALID AUSTRALIA DATES ==========")

invalid_dates = con.execute("""
    SELECT
        "Unique ID",
        "Member Name",
        "Date of Enrollment"
    FROM raw_australia
    WHERE NULLIF(TRIM("Date of Enrollment"), '') IS NOT NULL
      AND TRY_CAST(TRIM("Date of Enrollment") AS DATE) IS NULL
""").fetchall()

print(invalid_dates if invalid_dates else "No invalid dates found")


# 5. CREATE REJECTED MEMBERS TABLE
# Retain records that fail mandatory-field validation.

con.execute("""
    CREATE OR REPLACE TABLE rejected_members AS
    SELECT
        *,
        CASE
            WHEN member_name IS NULL OR TRIM(member_name) = ''
                THEN 'Missing Member Name'
            WHEN member_id IS NULL OR TRIM(member_id) = ''
                THEN 'Missing Member ID'
            WHEN enrollment_date IS NULL
                THEN 'Missing or Invalid Enrollment Date'
        END AS reject_reason
    FROM staging_all
    WHERE member_name IS NULL OR TRIM(member_name) = ''
       OR member_id IS NULL OR TRIM(member_id) = ''
       OR enrollment_date IS NULL
""")

print("\n========== REJECTED MEMBERS ==========")

print(con.execute("""
    SELECT country, member_id, member_name, reject_reason
    FROM rejected_members
""").fetchall())

print(
    "\nTotal rejected members:",
    con.execute("SELECT COUNT(*) FROM rejected_members").fetchone()[0]
)

con.close()

print("\nData validation completed!")
