CREATE TABLE track_witnesses (
    order_id bigint NOT NULL,
    cycle integer NOT NULL,
    checkpoint integer NOT NULL CHECK(checkpoint IN (0,25,50)),
    deviation_mm double precision NOT NULL CHECK(deviation_mm BETWEEN -20 AND 20),
    recorded_by bigint NOT NULL REFERENCES users,
    PRIMARY KEY(order_id,cycle,checkpoint),
    FOREIGN KEY(order_id,cycle) REFERENCES prediction_bands
);
CREATE TABLE frame_recenters (
    order_id bigint NOT NULL REFERENCES travel_orders,
    cycle integer NOT NULL CHECK(cycle BETWEEN 2 AND 10),
    previous_trim double precision NOT NULL,
    current_trim double precision NOT NULL CHECK(previous_trim<>current_trim),
    recorder bigint NOT NULL REFERENCES users,
    PRIMARY KEY(order_id,cycle)
);
