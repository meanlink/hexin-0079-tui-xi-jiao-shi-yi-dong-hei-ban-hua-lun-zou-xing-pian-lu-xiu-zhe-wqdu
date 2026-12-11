CREATE TABLE travel_orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reference text NOT NULL UNIQUE,
    frame_code text NOT NULL REFERENCES board_frames,
    track_code text NOT NULL REFERENCES chalk_tracks,
    speed integer NOT NULL CHECK(speed BETWEEN 5 AND 65),
    created_by bigint NOT NULL REFERENCES users,
    cycle integer NOT NULL DEFAULT 1 CHECK(cycle BETWEEN 1 AND 10),
    trim_setting double precision NOT NULL CHECK(trim_setting BETWEEN -3 AND 3),
    job_id bigint UNIQUE REFERENCES jobs,
    status text NOT NULL DEFAULT 'queued'
       CHECK(status IN ('queued','planned','model_hold','witness_hold','witnessed','signed'))
);
CREATE UNIQUE INDEX one_active_frame_track ON travel_orders(frame_code)
    WHERE status IN ('queued','planned','witness_hold','witnessed');
CREATE TABLE prediction_bands (
    order_id bigint NOT NULL REFERENCES travel_orders,
    cycle integer NOT NULL,
    center_mm double precision NOT NULL,
    lower_mm double precision NOT NULL,
    upper_mm double precision NOT NULL CHECK(upper_mm>=lower_mm),
    reference_digest text NOT NULL,
    PRIMARY KEY(order_id,cycle)
);
