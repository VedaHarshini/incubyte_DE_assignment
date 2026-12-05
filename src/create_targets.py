
import duckdb

con = duckdb.connect("incubyte.db")

# First, create a table containing only valid members.
con.execute("""
CREATE OR REPLACE TABLE valid_members AS
SELECT s.*
FROM staging_all s
WHERE NOT EXISTS (
    SELECT 1
    FROM rejected_members r
    WHERE r.country = s.country
      AND r.member_id = s.member_id
      AND r.member_name = s.member_name
)
""")

# Split valid members into country-specific target tables.
for country, table_name in [
    ("IND", "target_india"),
    ("USA", "target_usa"),
    ("AUS", "target_australia")
]:
    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM valid_members
        WHERE country = '{country}'
    """)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count} records")

print(
    "\nTotal valid members:",
    con.execute("SELECT COUNT(*) FROM valid_members").fetchone()[0]
)

con.close()
