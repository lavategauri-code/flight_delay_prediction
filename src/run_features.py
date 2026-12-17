import sqlite3
con = sqlite3.connect("data/flights.db")
con.executescript(open("sql/features.sql").read())
con.commit()
print("rows in flight_features:", con.execute("SELECT COUNT(*) FROM flight_features").fetchone()[0])
print("rows with weather:", con.execute("SELECT COUNT(*) FROM flight_features WHERE temp_f IS NOT NULL").fetchone()[0])
print("rows with known previous flight:", con.execute("SELECT SUM(prev_known) FROM flight_features").fetchone()[0])
con.close()