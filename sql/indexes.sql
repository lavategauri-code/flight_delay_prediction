CREATE INDEX IF NOT EXISTS idx_clean_tail ON flights_clean(tail_num, sched_dep_ts);
CREATE INDEX IF NOT EXISTS idx_raw_origin ON flights_raw(origin, sched_dep_ts);
CREATE INDEX IF NOT EXISTS idx_hourly ON hourly_departures(origin, hour_key);