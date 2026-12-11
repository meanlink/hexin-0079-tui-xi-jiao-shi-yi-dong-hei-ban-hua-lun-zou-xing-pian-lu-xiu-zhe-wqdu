from core.errors import DomainError
from domain import conformal, track_assets

MIDDLE_CHECKPOINT=25


def arrange(conn,order,candidates,actor):
    plan=conn.execute("SELECT * FROM trial_gear_plans WHERE order_id=%s AND cycle=%s",
                      (order["id"],order["cycle"])).fetchone()
    if plan is not None:
        return plan
    if order["status"]!="witness_hold":
        raise DomainError(409,"Plan candidate centering trims only after an out-of-track trial")
    base=order["trim_setting"]
    if any(candidate==base for candidate in candidates):
        raise DomainError(409,"Candidate trims must differ from the current trim setting")
    points=conn.execute("SELECT checkpoint,deviation_mm FROM track_witnesses WHERE order_id=%s AND cycle=%s",
                        (order["id"],order["cycle"])).fetchall()
    middle=next((row["deviation_mm"] for row in points if row["checkpoint"]==MIDDLE_CHECKPOINT),None)
    if middle is None:
        raise DomainError(409,"Need the three checkpoint witnesses before planning a middle trial")
    frame=track_assets.frame(conn,order["frame_code"])
    track=track_assets.track(conn,order["track_code"])
    fitted=conformal.fit_model(track_assets.history(conn))
    scenario={**frame,**track,**order}
    anchor=middle-conformal.center(fitted,scenario)
    near,far=sorted(candidates,key=lambda trim:(abs(trim-base),trim))
    forecast={trim:conformal.center(fitted,{**scenario,"trim_setting":trim})+anchor for trim in (near,far)}
    limit=track["permitted_mm"]
    chosen=next((trim for trim in (near,far) if abs(forecast[trim])<=limit),None)
    conn.execute("INSERT INTO trial_gear_plans(order_id,cycle,base_trim,near_trim,far_trim,near_mid_mm,far_mid_mm,"
                 "chosen_trim,reference_digest,created_by) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                 (order["id"],order["cycle"],base,near,far,forecast[near],forecast[far],chosen,
                  fitted["digest"],actor))
    return conn.execute("SELECT * FROM trial_gear_plans WHERE order_id=%s AND cycle=%s",
                        (order["id"],order["cycle"])).fetchone()
