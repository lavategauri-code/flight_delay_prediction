DROP TABLE IF EXISTS rejected_flights;
DROP TABLE IF EXISTS flights_clean;
DROP TABLE IF EXISTS flights_raw;
DROP TABLE IF EXISTS airports;


CREATE TABLE airports (
    airport_code  TEXT PRIMARY KEY,
    n_departures  INTEGER,
    is_top20      INTEGER DEFAULT 0 CHECK (is_top20 IN (0, 1))
);


CREATE TABLE flights_raw (
    raw_id        INTEGER PRIMARY KEY,
    source_file   TEXT,
    fl_date       TEXT,
    carrier       TEXT,
    tail_num      TEXT,
    flight_num    INTEGER,
    origin        TEXT,
    dest          TEXT,
    crs_dep_time  INTEGER,
    dep_time      REAL,
    crs_arr_time  INTEGER,
    arr_delay     REAL,
    arr_del15     REAL,
    cancelled     REAL,
    diverted      REAL,
    crs_elapsed   REAL,
    distance      REAL,
    sched_dep_ts  TEXT
);


CREATE TABLE flights_clean (
    flight_id     INTEGER PRIMARY KEY,
    raw_id        INTEGER NOT NULL UNIQUE REFERENCES flights_raw(raw_id),
    fl_date       TEXT    NOT NULL,
    carrier       TEXT    NOT NULL,
    tail_num      TEXT,
    flight_num    INTEGER NOT NULL,
    origin        TEXT    NOT NULL REFERENCES airports(airport_code),
    dest          TEXT    NOT NULL,
    crs_dep_time  INTEGER NOT NULL,
    crs_arr_time  INTEGER NOT NULL,
    sched_dep_ts  TEXT    NOT NULL,
    crs_elapsed   INTEGER NOT NULL CHECK (crs_elapsed > 0),
    distance      INTEGER NOT NULL CHECK (distance > 0),
    arr_delay     REAL    NOT NULL,
    arr_del15     INTEGER NOT NULL CHECK (arr_del15 IN (0, 1)),
    cancelled     INTEGER NOT NULL CHECK (cancelled = 0),
    diverted      INTEGER NOT NULL CHECK (diverted = 0),
    CHECK (origin <> dest)
);


CREATE TABLE rejected_flights (
    raw_id  INTEGER PRIMARY KEY REFERENCES flights_raw(raw_id),
    reason  TEXT NOT NULL CHECK (reason IN ('CANCELLED', 'DIVERTED', 'MISSING_DATA'))
);