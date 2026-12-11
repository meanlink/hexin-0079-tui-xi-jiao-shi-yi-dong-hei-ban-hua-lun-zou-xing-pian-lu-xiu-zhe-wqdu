CREATE TABLE caster_pairs (
    code text PRIMARY KEY,
    tread text NOT NULL CHECK(tread IN ('rubber','nylon')),
    spacing_cm integer NOT NULL CHECK(spacing_cm BETWEEN 18 AND 100)
);
CREATE TABLE board_frames (
    code text PRIMARY KEY,
    label text NOT NULL,
    caster_pair text NOT NULL REFERENCES caster_pairs
);
CREATE TABLE chalk_tracks (
    code text PRIMARY KEY,
    grade_milli integer NOT NULL CHECK(grade_milli BETWEEN -20 AND 20),
    permitted_mm double precision NOT NULL CHECK(permitted_mm BETWEEN 0.5 AND 10)
);
CREATE TABLE travel_examples (
    reference text PRIMARY KEY,
    caster_pair text NOT NULL REFERENCES caster_pairs,
    track_code text NOT NULL REFERENCES chalk_tracks,
    speed integer NOT NULL CHECK(speed BETWEEN 5 AND 65),
    trim_setting double precision NOT NULL CHECK(trim_setting BETWEEN -3 AND 3),
    deviation_mm double precision NOT NULL CHECK(deviation_mm BETWEEN -20 AND 20),
    calibration boolean NOT NULL
);
