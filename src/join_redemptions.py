
import duckdb

con = duckdb.connect("incubyte.db")

result = con.execute("""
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
        ON r.member_id = p.member_id
""").fetchall()

print("\n========== REDEMPTIONS WITH MEMBER PROFILE ==========")

for row in result:
    print(row)

con.close()
