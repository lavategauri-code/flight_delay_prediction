import sqlite3

con = sqlite3.connect("data/flights.db")
con.execute("PRAGMA foreign_keys = ON")

rejected_ids = [r[0] for r in con.execute("SELECT raw_id FROM rejected_flights LIMIT 1")]
raw_id = rejected_ids[0]

good = {
    "raw_id": raw_id, "fl_date": "2024-01-01", "carrier": "AA", "tail_num": "N123AA",
    "flight_num": 99999, "origin": "ATL", "dest": "LAX", "crs_dep_time": 800, "crs_arr_time": 1000,
    "sched_dep_ts": "2024-01-01 08:00:00", "crs_elapsed": 240, "distance": 1946,
    "arr_delay": 5.0, "arr_del15": 0, "cancelled": 0, "diverted": 0,
}

bad_tests = [
    ("cancelled flight",        {"cancelled": 1}),
    ("diverted flight",         {"diverted": 1}),
    ("arr_del15 is 7",          {"arr_del15": 7}),
    ("negative distance",       {"distance": -50}),
    ("zero scheduled duration", {"crs_elapsed": 0}),
    ("origin same as dest",     {"dest": "ATL"}),
    ("missing arr_delay",       {"arr_delay": None}),
    ("unknown origin airport",  {"origin": "ZZZ"}),
]

def try_insert(row):
    columns = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    con.execute("INSERT INTO flights_clean (" + columns + ") VALUES (" + marks + ")", list(row.values()))

try:
    try_insert(good)
    print("OK    good row was accepted")
except sqlite3.IntegrityError as e:
    print("PROBLEM good row was rejected:", e)
con.rollback()

for name, change in bad_tests:
    row = dict(good)
    row.update(change)
    try:
        try_insert(row)
        print("PROBLEM bad row was accepted:", name)
    except sqlite3.IntegrityError as e:
        print("OK    rejected:", name, "->", e)
    con.rollback()

con.close()