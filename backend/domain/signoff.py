from core.errors import DomainError
from domain import travel_store


def sign(conn,row,card,actor):
    if row["status"]!="witnessed":
        raise DomainError(409,"Only an in-track witnessed cycle can receive a positioning card")
    shared=conn.execute("SELECT 1 FROM track_witnesses WHERE order_id=%s AND cycle=%s AND recorded_by=%s",
                        (row["id"],row["cycle"],actor)).fetchone()
    if shared:
        raise DomainError(409,"An independent reviewer must sign the positioning card")
    conn.execute("INSERT INTO frame_tracking_cards(order_id,cycle,card_ref,signed_by) VALUES (%s,%s,%s,%s)",
                 (row["id"],row["cycle"],card,actor))
    conn.execute("UPDATE travel_orders SET status='signed' WHERE id=%s",(row["id"],))
    return travel_store.detail(conn,row["id"])
