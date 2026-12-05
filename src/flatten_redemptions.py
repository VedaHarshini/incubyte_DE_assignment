
import duckdb

con = duckdb.connect("incubyte.db")

con.execute("""
    CREATE OR REPLACE TABLE redemption_transactions AS

    SELECT
        json_extract_string(source.data, '$.member_id')
            AS member_id,

        TRY_STRPTIME(
            json_extract_string(source.data, '$.feed_date'),
            '%Y%m%d'
        )::DATE AS feed_date,

        json_extract_string(r.value, '$.txn_id')
            AS txn_id,

        TRY_STRPTIME(
            json_extract_string(r.value, '$.txn_date'),
            '%Y%m%d'
        )::DATE AS txn_date,

        json_extract_string(r.value, '$.partner')
            AS partner,

        TRY_CAST(
            json_extract_string(r.value, '$.miles_redeemed')
            AS INTEGER
        ) AS miles_redeemed,

        json_extract_string(r.value, '$.status')
            AS status

    FROM (
        SELECT content::JSON AS data
        FROM read_text('data/raw/redemptions.json')
    ) AS source,

    LATERAL json_each(source.data, '$.redemptions') AS r
""")

print("\n========== REDEMPTION TRANSACTIONS ==========")

print(con.execute("""
    SELECT *
    FROM redemption_transactions
    ORDER BY txn_id
""").fetchall())

print("\nTotal transactions:",
      con.execute("SELECT COUNT(*) FROM redemption_transactions").fetchone()[0])

con.close()

print("\nJSON flattening completed successfully!")
