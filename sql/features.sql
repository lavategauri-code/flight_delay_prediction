DROP TABLE IF EXISTS hourly_departure;
DROP TABLE IF EXISTS hourly_departures;
DROP TABLE IF EXISTS prev_flights;
DROP TABLE IF EXISTS flight_features;

CREATE TABLE hourly_departures AS 
SELECT origin, substr(sched_dep_ts, 1, 13) AS hour_key, COUNT(*) AS n_sched
FROM flights_raw 
GROUP BY origin, substr(sched_dep_ts, 1, 13);

CREATE TABLE prev_flights AS 
SELECT flight_id, fl_date, carrier, origin, dest, crs_dep_time, crs_elapsed, distance, arr_del15,
    LAG(arr_delay) OVER (PARTITION BY tail_num ORDER BY sched_dep_ts) AS prev_arr_delay,
    LAG(fl_date) OVER (PARTITION BY tail_num ORDER BY sched_dep_ts) AS prev_fl_date,
    LAG(crs_arr_time) OVER (PARTITION BY tail_num ORDER BY sched_dep_ts) AS prev_crs_arr,
    LAG(crs_dep_time) OVER (PARTITION BY tail_num ORDER BY sched_dep_ts) AS prev_crs_dep
FROM flights_clean;

ALTER TABLE prev_flights ADD COLUMN gap_minutes REAL;

UPDATE prev_flights
SET gap_minutes = 
    (julianday(fl_date) * 1440 + (crs_dep_time / 100) * 60 + (crs_dep_time % 100))
  - (julianday(prev_fl_date) * 1440 + (prev_crs_arr / 100) * 60 + (prev_crs_arr % 100)
    + CASE WHEN prev_crs_arr < prev_crs_dep THEN 1440 ELSE 0 END 
    + prev_arr_delay)
WHERE prev_fl_date IS NOT NULL;

CREATE TABLE flight_features AS 
SELECT p.flight_id, 
    CAST(substr(p.fl_date, 6, 2) AS INTEGER) AS month,
    p.carrier, p.origin, p.dest, 
    p.crs_dep_time / 100 AS dep_hour,
    CAST(strftime('%w', p.fl_date) AS INTEGER) AS dow, 
    p.distance, p.crs_elapsed,
    CASE WHEN p.gap_minutes BETWEEN 0 AND 720 THEN p.prev_arr_delay END AS prev_arr_delay,
    CASE WHEN p.gap_minutes BETWEEN 0 AND 720 THEN 1 ELSE 0 END AS prev_known, 
    h.n_sched AS hour_departures, 
    w.temp_f, w.wind_kt, w.visibility, w.precip_in, 
    p.arr_del15
FROM prev_flights p
JOIN airports a ON a.airport_code = p.origin AND a.is_top20 = 1
JOIN flights_clean f ON f.flight_id = p.flight_id
LEFT JOIN hourly_departures h 
    ON h.origin = p.origin AND h.hour_key = substr(f.sched_dep_ts, 1, 13)
LEFT JOIN weather w 
    ON w.airport_code = p.origin AND w.obs_hour = strftime('%Y-%m-%d %H:00:00', f.sched_dep_ts, '-1 hour');