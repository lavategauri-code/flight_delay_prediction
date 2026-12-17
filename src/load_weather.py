import sqlite3
import pandas as pd

TIMEZONES = {"ATL": "America/New_York", "DFW": "America/Chicago", "DEN": "America/Denver",
             "ORD": "America/Chicago", "CLT": "America/New_York", "PHX": "America/Phoenix",
             "LAX": "America/Los_Angeles", "LAS": "America/Los_Angeles", "MCO": "America/New_York", 
             "LGA": "America/New_York", "SEA": "America/Los_Angeles", "DCA": "America/New_York",
             "BOS": "America/New_York", "EWR": "America/New_York", "SFO": "America/Los_Angeles",
             "MIA": "America/New_York", "DTW": "America/New_York", "JFK": "America/New_York",
             "MSP": "America/Chicago", "SLC": "America/Denver"}

con = sqlite3.connect("data/flights.db")
con.execute("PRAGMA foreign_keys = ON")

con.execute("DROP TABLE IF EXISTS weather")
con.execute("DROP TABLE IF EXISTS airport_info")

con.execute("""CREATE TABLE airport_info (
            airport_code TEXT PRIMARY KEY REFERENCES airports(airport_code),
            station TEXT NOT NULL, 
            timezone TEXT NOT NULL)""")

con.execute("""CREATE TABLE weather (
            airport_code TEXT NOT NULL REFERENCES airports(airport_code),
            obs_hour TEXT NOT NULL, 
            temp_f REAL, 
            wind_kt REAL,
            visibility REAL,
            precip_in REAL CHECK (precip_in IS NULL OR precip_in >= 0),
            PRIMARY KEY (airport_code, obs_hour))""")

for code, tz in TIMEZONES.items():
    con.execute("INSERT INTO airport_info VALUES (?, ?, ?)", (code, code, tz))

    w = pd.read_csv("data/weather/" + code + ".csv", na_values = ["M"])
    w["valid"] = pd.to_datetime(w["valid"], utc = True)
    w["local"] = w["valid"].dt.tz_convert(tz).dt.tz_localize(None)
    w["obs_hour"] = w["local"].dt.floor("h").dt.strftime("%Y-%m-%d %H:%M:%S")

    by_hour = w.groupby("obs_hour")
    hourly = pd.DataFrame({"temp_f": by_hour["tmpf"].mean(),
                           "wind_kt": by_hour["sknt"].mean(),
                           "visibility": by_hour["vsby"].min(),
                           "precip_in": by_hour["p01i"].max()}).reset_index()
    hourly["airport_code"] = code
    hourly = hourly[["airport_code", "obs_hour", "temp_f", "wind_kt", "visibility", "precip_in"]]
    hourly.to_sql("weather", con, if_exists = "append", index = False)
    print(code, len(hourly), "hours of weather")

con.commit()
print("weather rows:", con.execute("SELECT COUNT (*) FROM weather").fetchone()[0])
con.close()