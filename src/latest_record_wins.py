
import duckdb

con = duckdb.connect("incubyte.db")

# Sample history: same member moved from India to USA.
con.execute("""
CREATE OR REPLACE TABLE member_history_demo (
    member_id VARCHAR,
    member_name VARCHAR,
    country VARCHAR,
    source_updated_at TIMESTAMP
)
""")

con.execute("""
INSERT INTO member_history_demo VALUES
    ('101', 'Rahul', 'IND', '2024-01-10 10:00:00'),
    ('101', 'Rahul', 'USA', '2024-02-15 12:00:00'),
    ('102', 'Sam',   'USA', '2024-01-20 09:00:00')
""")

# Select only the latest record for each member.
con.execute("""
CREATE OR REPLACE TABLE latest_members_demo AS
SELECT
    member_id,
    member_name,
    country,
    source_updated_at
FROM (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY member_id
            ORDER BY source_updated_at DESC
        ) AS row_num
    FROM member_history_demo
)
WHERE row_num = 1
""")

print("\n========== LATEST MEMBER RECORDS ==========")

print(con.execute("""
    SELECT * FROM latest_members_demo
    ORDER BY member_id
""").fetchall())

# Split latest records by country.
for country, table_name in [
    ("IND", "demo_target_india"),
    ("USA", "demo_target_usa")
]:
    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM latest_members_demo
        WHERE country = '{country}'
    """)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count} records")

con.close()
