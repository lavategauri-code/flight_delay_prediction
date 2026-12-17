Predicting US Flight Arrival Delays

This project predicts whether a US flight will arrive 15 or more minutes late using predeparture flight data and airport weather data in a SQLite database, prepared with SQL, and then used to train machine learning models in Python.

Results

Trained on January and February 2024, tested on March 2024 (flights from the 20 busiest US airports, 845,151 flights total).

```
Model                                  ROC-AUC  PR-AUC  F1
Baseline: always say delayed           0.500    0.220   0.361
Baseline: average delay rate by hour   0.597    0.272   0.374
Logistic regression                    0.729    0.454   0.478
HistGradientBoosting                   0.777    0.572   0.535
```

Which features helped (HistGradientBoosting, ROC-AUC):
```
Features used	                          ROC-AUC
Scheduled flight information only	      0.644
Schedule + previous flight and airport	0.763
Schedule + weather	                    0.679
All three groups	                      0.777
```

How it works

Data: BTS On-Time Performance data (Jan to Mar 2024, about 1.66 million flights) and hourly airport weather from the Iowa Environmental Mesonet.

Database: Raw flights are never changed. Good flights go into flights_clean, and cancelled or diverted flights go into rejected_flights with a reason. Constraints stop bad rows from entering the clean table.

Features in SQL: The previous flight of each plane (with LAG), how busy the airport is that hour, and the weather from the hour before departure. The previous flight's delay is only used if that plane had already landed before the next flight's scheduled departure, so no information from the future leaks into the model.

Models: Logistic regression and HistGradientBoostingClassifier with balanced class weights, compared against two simple baselines.

Folder layout

```
src/            Python scripts
sql/            schema.sql, split.sql, features.sql, indexes.sql
data/raw/       BTS flight CSV files (not included, see below)
data/weather/   weather CSV files (created by get_weather.py)
data/flights.db the database (created by load_data.py)
plots/          Matplotlib plots (created by analysis.py)
results/        saved printouts from the scripts
```

Setup

- Requires Python 3.
- Run every command from the main project folder (the one that contains src and sql), not from inside src.
- The BTS files are too big for GitHub, so they are not in this repo.
- Run these in order:

```
Step	                            What it does

1	python src/load_data.py	        Builds data/flights.db from the CSVs
2	python src/test_constaints.py	  Tests the constraints
3	python src/get_weather.py	      Downloads weather for the 20 airports into data/weather/
4	python src/load_weather.py	    Creates the airport_info and weather tables
5	python src/run_features.py	    Runs sql/features.sql
6	python src/time_queries.py	    Times two queries with and without indexes and prints the query plans
7	python src/analysis.py	        Cleans the features in Pandas and saves 3 plots in plots/
8	python src/models.py	          Trains and evaluates the models
```

Data sources

- US Department of Transportation, Bureau of Transportation Statistics: Airline On-Time Performance Data. https://www.transtats.bts.gov 
- Iowa Environmental Mesonet: ASOS airport weather observations (NOAA data). https://mesonet.agron.iastate.edu/request/download.phtml 

Tools
Python, SQLite, pandas, scikit-learn, Matplotlib.
