import sqlite3 
import time

con = sqlite3.connect("data/flights.db")

tails = [r[0] for r in con.execute("SELECT DISTINCT tail_num FROM flights_clean LIMIT 200")]

q1 = "SELECT sched_dep_ts, arr_delay FROM flights_clean WHERE tail_num = ? ORDER BY sched_dep_ts"
q2 = ("SELECT COUNT (*) FROM flights_raw WHERE origin = 'ATL' "
"AND sched_dep_ts BETWEEN '2024-02-14 08:00:00' AND '2024-02-14 08:59:59'")

def run_tests(label):
    print("=====", label, "=====")
    for row in con.execute("EXPLAIN QUERY PLAN " + q1, (tails[0],)):
        print("plan q1:", row[3])
    start = time.time()
    for t in tails:
        con.execute(q1, (t,)).fetchall()
    print("q1 (200 planes):", round(time.time() - start, 3), "seconds")

    for row in con.execute("EXPLAIN QUERY PLAN " + q2):
        print("plan q2:", row[3])
    start = time.time()
    for i in range(20):
        con.execute(q2).fetchall()
    print("q2 (20 times):", round(time.time() - start, 3), "seconds")

con.execute("DROP INDEX IF EXISTS idx_clean_tail")
con.execute("DROP INDEX IF EXISTS idx_raw_origin")
run_tests("WITHOUT indexes")

con.executescript(open("sql/indexes.sql").read())
run_tests("WITH indexes")

con.commit()
con.close()

