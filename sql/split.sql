INSERT INTO airports(airport_code, n_departures)
SELECT origin, COUNT(*) FROM flights_raw GROUP BY origin;

UPDATE airports SET is_top20 = 1
WHERE airport_code IN (
    SELECT origin FROM flights_raw GROUP BY origin ORDER BY COUNT(*) DESC LIMIT 20
);

INSERT INTO rejected_flights (raw_id, reason)
SELECT raw_id,
       CASE WHEN cancelled = 1 THEN 'CANCELLED'
            WHEN diverted = 1 THEN 'DIVERTED'
            ELSE 'MISSING_DATA' END
FROM flights_raw
WHERE cancelled = 1 OR diverted = 1 OR arr_delay IS NULL OR arr_del15 IS NULL;

INSERT INTO flights_clean (raw_id, fl_date, carrier, tail_num, flight_num, origin, dest,
                           crs_dep_time, crs_arr_time, sched_dep_ts, crs_elapsed, distance,
                           arr_delay, arr_del15, cancelled, diverted)
SELECT raw_id, fl_date, carrier, tail_num, flight_num, origin, dest,
       crs_dep_time, crs_arr_time, sched_dep_ts,
       CAST(crs_elapsed AS INTEGER), CAST(distance AS INTEGER),
       arr_delay, CAST(arr_del15 AS INTEGER), CAST(cancelled AS INTEGER), CAST(diverted AS INTEGER)
FROM flights_raw
WHERE raw_id NOT IN (SELECT raw_id FROM rejected_flights);

