
import duckdb

# Create a connection to our DuckDB database
con = duckdb.connect("incubyte.db")


# --------------------------------------------------
# 1. Load India CSV into Raw Layer
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE raw_india AS
    SELECT *
    FROM read_csv(
        'data/raw/IND(in).csv',
        header = true,
        all_varchar = true
    )
""")

print("\n========== INDIA RAW DATA ==========")

print("\nIndia Records:")
print(con.execute("""
    SELECT * FROM raw_india
""").fetchall())

print("\nIndia Total Records:")
print(con.execute("""
    SELECT COUNT(*) FROM raw_india
""").fetchone())

print("\nIndia Table Structure:")
print(con.execute("""
    DESCRIBE raw_india
""").fetchall())


# --------------------------------------------------
# 2. Load USA CSV into Raw Layer
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE raw_usa AS
    SELECT *
    FROM read_csv(
        'data/raw/USA(in).csv',
        header = true,
        all_varchar = true
    )
""")

print("\n========== USA RAW DATA ==========")

print("\nUSA Records:")
print(con.execute("""
    SELECT * FROM raw_usa
""").fetchall())

print("\nUSA Total Records:")
print(con.execute("""
    SELECT COUNT(*) FROM raw_usa
""").fetchone())

print("\nUSA Table Structure:")
print(con.execute("""
    DESCRIBE raw_usa
""").fetchall())


# --------------------------------------------------
# 3. Load Australia CSV into Raw Layer
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE raw_australia AS
    SELECT *
    FROM read_csv(
        'data/raw/AUS(Sheet1).csv',
        header = true,
        all_varchar = true
    )
""")

print("\n========== AUSTRALIA RAW DATA ==========")

print("\nAustralia Records:")
print(con.execute("""
    SELECT * FROM raw_australia
""").fetchall())

print("\nAustralia Total Records:")
print(con.execute("""
    SELECT COUNT(*) FROM raw_australia
""").fetchone())

print("\nAustralia Table Structure:")
print(con.execute("""
    DESCRIBE raw_australia
""").fetchall())


# --------------------------------------------------
# 4. Close Database Connection
# --------------------------------------------------

con.close()

print("\nRaw data ingestion completed successfully!")
