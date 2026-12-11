from domain import conformal, track_assets, travel_store


def plan(conn,item,cycle):
    order=travel_store.order(conn,item,lock=True)
    if order["status"]!="queued" or order["cycle"]!=cycle:
        return {"state":order["status"],"processed":False}
    frame=track_assets.frame(conn,order["frame_code"])
    track=track_assets.track(conn,order["track_code"])
    data=track_assets.history(conn)
    scope=[row["speed"] for row in data if row["caster_pair"]==frame["caster_pair"] and row["track_code"]==track["code"]]
    if len(scope)<15 or not min(scope)<=order["speed"]<=max(scope):
        return hold(conn,item,"Requested speed lies outside the calibrated caster and track envelope")
    try:
        model=conformal.fit(data,{**frame,**track,**order})
    except ValueError as error:
        return hold(conn,item,str(error))
    bounds=(model["lower"],model["upper"])
    state="planned" if max(map(abs,bounds))<=track["permitted_mm"] else "model_hold"
    conn.execute("INSERT INTO prediction_bands(order_id,cycle,center_mm,lower_mm,upper_mm,reference_digest) "
                 "VALUES (%s,%s,%s,%s,%s,%s)",(item,cycle,model["center"],*bounds,model["digest"]))
    conn.execute("UPDATE travel_orders SET status=%s WHERE id=%s",(state,item))
    return {"state":state,"method":"Split conformal Ridge","limit_mm":track["permitted_mm"],"cycle":cycle,**model}


def hold(conn,item,reason):
    conn.execute("UPDATE travel_orders SET status='model_hold' WHERE id=%s",(item,))
    return {"state":"model_hold","reason":reason}
