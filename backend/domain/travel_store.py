from core.errors import DomainError


def order(conn,item,*,lock=False):
    sql="SELECT * FROM travel_orders WHERE id=%s"
    if lock:
        sql+=" FOR UPDATE"
    row=conn.execute(sql,(item,)).fetchone()
    if row is None:
        raise DomainError(404,"Alignment run not found")
    return row


def detail(conn,item):
    row=order(conn,item)
    row["bands"]=conn.execute("SELECT * FROM prediction_bands WHERE order_id=%s ORDER BY cycle",(item,)).fetchall()
    row["witnesses"]=conn.execute("SELECT * FROM track_witnesses WHERE order_id=%s ORDER BY cycle,checkpoint",(item,)).fetchall()
    row["recenters"]=conn.execute("SELECT * FROM frame_recenters WHERE order_id=%s ORDER BY cycle",(item,)).fetchall()
    row["gear_plans"]=conn.execute("SELECT * FROM trial_gear_plans WHERE order_id=%s ORDER BY cycle",(item,)).fetchall()
    row["signed_card"]=conn.execute("SELECT * FROM frame_tracking_cards WHERE order_id=%s",(item,)).fetchone()
    return row
