CREATE TABLE frame_tracking_cards (
    order_id bigint PRIMARY KEY REFERENCES travel_orders,
    cycle integer NOT NULL,
    card_ref text NOT NULL UNIQUE,
    signed_by bigint NOT NULL REFERENCES users,
    signed_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (order_id,cycle) REFERENCES prediction_bands
);
