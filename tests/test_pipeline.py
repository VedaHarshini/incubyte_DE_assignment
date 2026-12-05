
import unittest
import duckdb


class TestDataPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Connect to the database once for all tests.
        cls.con = duckdb.connect("incubyte.db")

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_raw_record_count(self):
        # Each source file should contain 3 records.
        for table in ["raw_india", "raw_usa", "raw_australia"]:
            count = self.con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            self.assertEqual(count, 3)

    def test_staging_record_count(self):
        count = self.con.execute(
            "SELECT COUNT(*) FROM staging_all"
        ).fetchone()[0]

        self.assertEqual(count, 9)

    def test_rejected_record_count(self):
        count = self.con.execute(
            "SELECT COUNT(*) FROM rejected_members"
        ).fetchone()[0]

        self.assertEqual(count, 1)

    def test_target_record_counts(self):
        expected_counts = {
            "target_india": 3,
            "target_usa": 3,
            "target_australia": 2
        }

        for table, expected in expected_counts.items():
            actual = self.con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            self.assertEqual(actual, expected)

    def test_rejected_members_not_loaded(self):
        count = self.con.execute("""
            SELECT COUNT(*)
            FROM valid_members v
            INNER JOIN rejected_members r
                ON v.country = r.country
               AND v.member_id = r.member_id
               AND v.member_name = r.member_name
        """).fetchone()[0]

        self.assertEqual(count, 0)
    

    def test_latest_record_wins(self):
        result = self.con.execute("""
            SELECT country
            FROM latest_members_demo
            WHERE member_id = '101'
        """).fetchone()[0]

        self.assertEqual(result, "USA")



if __name__ == "__main__":
    unittest.main()
