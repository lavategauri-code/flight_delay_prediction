import os
import time
import pandas as pd

AIRPORTS = ["ATL", "DFW", "DEN", "ORD", "CLT", "PHX", "LAX", "LAS", "MCO", "LGA",
            "SEA", "DCA", "BOS", "EWR", "SFO", "MIA", "DTW", "JFK", "MSP", "SLC"]
os.makedirs("data/weather", exist_ok = True)

for code in AIRPORTS:
    filename = "data/weather/" + code + ".csv"

    if os.path.exists(filename):
        print(code, "already downloaded, skipping")
        continue

    url = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?"
           "station=" + code + 
           "&data=tmpf&data=sknt&data=vsby&data=p01i"
           "&sts=2024-01-01T00:00:00Z&ets=2024-04-02T00:00:00Z"
           "&format=onlycomma&latlon=no&missing=M&trace=0.0001"
           "&report_type=3&report_type=4")
    
    for attempt in range(5):
        try:
            df = pd.read_csv(url)
            df.to_csv("data/weather/" + code + ".csv", index = False)
            print(code, len(df), "rows")
            break
        except Exception as e:
            print(code, "failed:", e)
            print("waiting", 30 * (attempt + 1), "seconds and trying again")
            time.sleep(30 * (attempt + 1))
    time.sleep(10)
