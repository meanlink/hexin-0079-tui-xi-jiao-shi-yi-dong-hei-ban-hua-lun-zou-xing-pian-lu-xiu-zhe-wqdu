from core.errors import DomainError
from domain import track_assets, travel_store
from domain.contracts import WitnessIn


def record(conn,order,body: WitnessIn,actor):
    if order["status"]!="planned" or body.track_code!=order["track_code"]:
        raise DomainError(409,"Use the planned original chalk guide for all three witness points")
    lane=track_assets.track(conn,order["track_code"])
    within=all(abs(point.deviation_mm)<=lane["permitted_mm"] for point in body.points)
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO track_witnesses(order_id,cycle,checkpoint,deviation_mm,recorded_by) VALUES (%s,%s,%s,%s,%s)",
            [(order["id"],order["cycle"],p.checkpoint,p.deviation_mm,actor) for p in body.points],
        )
    conn.execute("UPDATE travel_orders SET status=%s WHERE id=%s",
                 ("witnessed" if within else "witness_hold",order["id"]))
    return travel_store.detail(conn,order["id"])
