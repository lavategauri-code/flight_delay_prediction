import glob
import os
import sqlite3
import pandas as pd

DB_PATH = "data/flights.db"

COLUMNS = { "FL_DATE": "fl_date", "OP_UNIQUE_CARRIER": "carrier", "TAIL_NUM": "tail_num",
    "OP_CARRIER_FL_NUM": "flight_num", "ORIGIN": "origin", "DEST": "dest",
    "CRS_DEP_TIME": "crs_dep_time", "DEP_TIME": "dep_time",
    "CRS_ARR_TIME": "crs_arr_time", "ARR_DELAY": "arr_delay",
    "ARR_DEL15": "arr_del15", "CANCELLED": "cancelled", "DIVERTED": "diverted",
    "CRS_ELAPSED_TIME": "crs_elapsed", "DISTANCE": "distance",}

frames = []
for path in sorted(glob.glob("data/raw/*.csv")):
    df = pd.read_csv(path, low_memory = False)
    df = df[list(COLUMNS)].rename(columns = COLUMNS)
    df["source_file"] = os.path.basename(path)
    print("Read", len(df), "rows from", os.path.basename(path))
    frames.append(df)
flights = pd.concat(frames, ignore_index=True)
print("Total rows in CSV files:", len(flights))

flights["fl_date"] = pd.to_datetime(flights["fl_date"], format="%m/%d/%Y %I:%M:%S %p")
hour = flights["crs_dep_time"] // 100
minute = flights["crs_dep_time"] % 100
flights["sched_dep_ts"] = flights["fl_date"] + pd.to_timedelta(hour, unit="h") + pd.to_timedelta(minute, unit="m")
flights["sched_dep_ts"] = flights["sched_dep_ts"].dt.strftime("%Y-%m-%d %H:%M:%S")
flights["fl_date"] = flights["fl_date"].dt.strftime("%Y-%m-%d")

before = len(flights)
flights = flights.drop_duplicates(subset=["fl_date", "carrier", "flight_num", "origin", "dest", "crs_dep_time"])
print("Duplicates removed:", before - len(flights))

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")   # needed so the foreign keys are enforced
con.executescript(open("sql/schema.sql").read())
flights.to_sql("flights_raw", con, if_exists="append", index=False, chunksize=50000)

con.executescript(open("sql/split.sql").read())
con.commit()

n_raw = con.execute("SELECT COUNT(*) FROM flights_raw").fetchone()[0]
n_clean = con.execute("SELECT COUNT(*) FROM flights_clean").fetchone()[0]
n_rej = con.execute("SELECT COUNT(*) FROM rejected_flights").fetchone()[0]
print("\nraw:", n_raw, " clean:", n_clean, " rejected:", n_rej)
print("raw == clean + rejected ?", n_raw == n_clean + n_rej)
print("\nRejected by reason:")
for row in con.execute("SELECT reason, COUNT(*) FROM rejected_flights GROUP BY reason"):
    print("  ", row)
print("\nTop 20 airports:")
print([r[0] for r in con.execute("SELECT airport_code FROM airports WHERE is_top20 = 1 ORDER BY n_departures DESC")])
con.close()