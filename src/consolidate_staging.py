
import duckdb

con = duckdb.connect("incubyte.db")


# ==================================================
# 1. COMBINE ALL COUNTRY STAGING TABLES
# ==================================================

con.execute("""
    CREATE OR REPLACE TABLE staging_all AS

    SELECT * FROM staging_india

    UNION ALL

    SELECT * FROM staging_usa

    UNION ALL

    SELECT * FROM staging_australia
""")


# ==================================================
# 2. DISPLAY CONSOLIDATED DATA
# ==================================================

print("\n========== CONSOLIDATED STAGING DATA ==========")

print(con.execute("""
    SELECT * FROM staging_all
    ORDER BY country, member_id
""").fetchall())


# ==================================================
# 3. TOTAL RECORD COUNT
# ==================================================

print("\n========== TOTAL RECORD COUNT ==========")

print(con.execute("""
    SELECT COUNT(*) FROM staging_all
""").fetchone())


# ==================================================
# 4. COUNTRY-WISE RECORD COUNT
# ==================================================

print("\n========== COUNTRY-WISE RECORD COUNT ==========")

print(con.execute("""
    SELECT
        country,
        COUNT(*) AS total_records
    FROM staging_all
    GROUP BY country
    ORDER BY country
""").fetchall())


con.close()

print("\nStaging consolidation completed successfully!")
