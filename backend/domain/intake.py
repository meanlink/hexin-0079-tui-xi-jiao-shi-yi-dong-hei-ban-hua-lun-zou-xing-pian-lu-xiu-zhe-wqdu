from core.errors import DomainError
from core.jobs import enqueue
from domain import track_assets
from domain.contracts import OrderIn


def queue(conn,item,cycle):
    job=enqueue(conn,"calibrate_chalk_alignment",{"order_id":item,"cycle":cycle})
    conn.execute("UPDATE travel_orders SET job_id=%s WHERE id=%s",(job["id"],item))
    return {"order_id":item,"cycle":cycle,"job_id":job["id"]}


def create(conn,body: OrderIn,actor):
    track_assets.frame(conn,body.frame_code)
    track_assets.track(conn,body.track_code)
    row=conn.execute("INSERT INTO travel_orders(reference,frame_code,track_code,speed,trim_setting,created_by) "
                     "VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
                     (body.reference,body.frame_code,body.track_code,body.speed,body.trim_setting,actor)).fetchone()
    return queue(conn,row["id"],1)


def recenter(conn,row,setting,actor):
    if row["status"]!="witness_hold" or setting==row["trim_setting"] or row["cycle"]>=10:
        raise DomainError(409,"Apply a distinct recenter setting after an out-of-track trial")
    widest=conn.execute(
        "SELECT deviation_mm FROM track_witnesses WHERE order_id=%s AND cycle=%s "
        "ORDER BY abs(deviation_mm) DESC,checkpoint LIMIT 1", (row["id"],row["cycle"]),
    ).fetchone()
    if widest["deviation_mm"]*(setting-row["trim_setting"])<=0:
        raise DomainError(409,"Recenter in the compensating direction for the largest measured deviation")
    cycle=row["cycle"]+1
    conn.execute("INSERT INTO frame_recenters(order_id,cycle,previous_trim,current_trim,recorder) VALUES (%s,%s,%s,%s,%s)",
                 (row["id"],cycle,row["trim_setting"],setting,actor))
    conn.execute("UPDATE travel_orders SET cycle=%s,trim_setting=%s,status='queued' WHERE id=%s",
                 (cycle,setting,row["id"]))
    return queue(conn,row["id"],cycle)
