CREATE TABLE trial_gear_plans (
    order_id bigint NOT NULL REFERENCES travel_orders,
    cycle integer NOT NULL,
    base_trim double precision NOT NULL,
    near_trim double precision NOT NULL,
    far_trim double precision NOT NULL,
    near_mid_mm double precision NOT NULL,
    far_mid_mm double precision NOT NULL,
    chosen_trim double precision,
    reference_digest text NOT NULL,
    created_by bigint NOT NULL REFERENCES users,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(order_id,cycle),
    CHECK(near_trim<>far_trim),
    CHECK(chosen_trim IS NULL OR chosen_trim IN (near_trim,far_trim)),
    FOREIGN KEY(order_id,cycle) REFERENCES prediction_bands
);
