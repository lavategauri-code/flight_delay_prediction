import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("plots", exist_ok = True)

con = sqlite3.connect("data/flights.db")
df = pd.read_sql("SELECT * FROM flight_features", con)
con.close()
print("rows:", len(df))
print(df.isna().sum())

df = df.drop_duplicates(subset = "flight_id")

train = df[df["month"] <= 2]
df["prev_arr_delay"] = df["prev_arr_delay"].fillna(0)
for col in ["temp_f", "wind_kt", "visibility", "precip_in", "hour_departures"]:
    df[col] = df[col].fillna(train[col].median())

df.to_pickle("data/model_data.pkl")

carrier_rate = df.groupby("carrier")["arr_del15"].mean().sort_values()
plt.figure(figsize = (8,5))
carrier_rate.plot(kind = "barh")
plt.xlabel("Share of flights delayed 15+ minutes")
plt.title("Delay rate by airline")
plt.tight_layout()
plt.savefig("plots/delay_by_airline.png")
plt.close()

hour_rate = df.groupby("dep_hour")["arr_del15"].mean()
plt.figure(figsize = (8,5))
plt.plot(hour_rate.index, hour_rate.values, marker = "o")
plt.xlabel("Schedules departure hour")
plt.ylabel("Share of flights delayed 15+ minutes")
plt.title("Delay rate by departure hour")
plt.tight_layout()
plt.savefig("plots/delay_by_hour.png")
plt.close()

airport_rate = df.groupby("origin")["arr_del15"].mean().sort_values()
plt.figure(figsize = (8,6))
airport_rate.plot(kind = "barh")
plt.xlabel("Share of flights delayed 15+ minutes")
plt.title("Delay rate by departure airport")
plt.tight_layout()
plt.savefig("plots/delay_by_airport.png")
plt.close()

print("saved model_date.pkl and 3 plots")
