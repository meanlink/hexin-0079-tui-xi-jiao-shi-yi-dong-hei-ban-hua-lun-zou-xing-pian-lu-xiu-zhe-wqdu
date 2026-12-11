"""Verify the middle-section gear forecast contract without a database.

Simulates the classroom re-run agreement:
- the 176 seeded trial records fit the Ridge model for every report;
- a workstation's own checkpoint-25 witness anchors its middle forecast;
- 32 re-runs each for a normal workstation and a persistently right-drifting
  workstation must average within 0.2 mm of the forecast, signs kept;
- 32 consecutive two-gear reports must finish well inside 3 seconds.

Run from the backend directory: python -m scripts.verify_gear_forecast
"""

from random import Random
from time import perf_counter

from domain import conformal, demo, gear_plans

LIMIT=4.2   # TRACK-BLUE permitted_mm
BIAS=1.3    # persistent right drift of the affected workstation, mm
RUNS=32


def truth(speed,grade,tread,spacing,trim):
    return (speed*0.118+grade*0.08+0.24*(tread=="nylon")+0.016*spacing
            -1.08*trim+0.012*speed*trim)


def report(fitted,scenario,base,witness_mid,candidates):
    anchor=witness_mid-conformal.center(fitted,{**scenario,"trim_setting":base})
    near,far=sorted(candidates,key=lambda trim:(abs(trim-base),trim))
    forecast={trim:conformal.center(fitted,{**scenario,"trim_setting":trim})+anchor
              for trim in (near,far)}
    chosen=next((trim for trim in (near,far) if abs(forecast[trim])<=LIMIT),None)
    return near,far,forecast,chosen


def reruns(rows,bias,rng,noise=0.0):
    fitted=conformal.fit_model(rows)
    signed,absolute=[],[]
    runs=0
    while runs<RUNS:
        speed=rng.randint(9,58)
        base=round(rng.uniform(-2.5,2.5),3)
        if abs(truth(speed,7,"rubber",42,base)+bias)<=LIMIT:
            continue
        shift=1 if truth(speed,7,"rubber",42,base)+bias>0 else -1
        near=round(base+shift*rng.uniform(0.3,1.1),3)
        far=round(base+shift*rng.uniform(1.2,2.2),3)
        candidates=[trim for trim in (near,far) if -3<=trim<=3 and trim!=base]
        if len(candidates)<2:
            continue
        runs+=1
        scenario={"speed":speed,"grade_milli":7,"spacing_cm":42,"tread":"rubber"}
        witness_mid=truth(speed,7,"rubber",42,base)+bias+rng.uniform(-noise,noise)
        _,_,forecast,chosen=report(fitted,scenario,base,witness_mid,candidates)
        for trim in candidates:
            actual=truth(speed,7,"rubber",42,trim)+bias+rng.uniform(-noise,noise)
            error=forecast[trim]-actual
            signed.append(error)
            absolute.append(abs(error))
    return signed,absolute


class Result:
    def __init__(self,rows):
        self.rows=rows
    def fetchone(self):
        return self.rows[0] if self.rows else None
    def fetchall(self):
        return self.rows


class StubConn:
    """Minimal conn stand-in routing the statements gear_plans.arrange issues."""

    def __init__(self,examples,witnesses,frame,track):
        self.examples=examples
        self.witnesses=witnesses
        self.frame=frame
        self.track=track
        self.plan=None
        self.inserts=0

    def execute(self,sql,params=()):
        if sql.startswith("SELECT * FROM trial_gear_plans"):
            return Result([self.plan] if self.plan else [])
        if "FROM travel_examples" in sql:
            return Result(self.examples)
        if "FROM track_witnesses" in sql:
            return Result(self.witnesses)
        if "FROM board_frames" in sql:
            return Result([self.frame])
        if sql.startswith("SELECT * FROM chalk_tracks"):
            return Result([self.track])
        if sql.startswith("INSERT INTO trial_gear_plans"):
            self.inserts+=1
            keys=("order_id","cycle","base_trim","near_trim","far_trim","near_mid_mm",
                  "far_mid_mm","chosen_trim","reference_digest","created_by")
            self.plan=dict(zip(keys,params))
            return Result([])
        raise AssertionError(f"Unexpected statement: {sql}")


def stub_check(rows):
    order={"id":7,"reference":"RUN-DEMO","frame_code":"FRAME-NORTH","track_code":"TRACK-BLUE",
           "speed":24,"created_by":2,"cycle":1,"trim_setting":1.0,"job_id":3,"status":"witness_hold"}
    frame={"code":"FRAME-NORTH","label":"北窗滚板","caster_pair":"CASTER-R42","tread":"rubber","spacing_cm":42}
    track={"code":"TRACK-BLUE","grade_milli":7,"permitted_mm":LIMIT}
    witnesses=[{"checkpoint":mark,"deviation_mm":truth(24,7,"rubber",42,1.0)+BIAS+mark*0.0}
               for mark in (0,25,50)]
    conn=StubConn(rows,witnesses,frame,track)
    first=gear_plans.arrange(conn,dict(order),[1.7,2.4],2)
    assert conn.inserts==1 and first["chosen_trim"] in (1.7,2.4)
    assert first["base_trim"]==1.0 and first["cycle"]==1
    again=gear_plans.arrange(conn,{**order,"trim_setting":1.0},[2.9,-2.9],5)
    assert again==first and conn.inserts==1,"retry must replay the stored plan unchanged"
    for status in ("queued","planned","witnessed","signed"):
        try:
            gear_plans.arrange(StubConn(rows,witnesses,frame,track),{**order,"status":status},[1.7,2.4],2)
        except Exception as error:
            assert getattr(error,"status",None)==409,status
        else:
            raise AssertionError(f"status {status} must reject gear planning")
    try:
        gear_plans.arrange(StubConn(rows,witnesses,frame,track),dict(order),[1.0,2.4],2)
    except Exception as error:
        assert getattr(error,"status",None)==409
    else:
        raise AssertionError("a candidate equal to the current trim must be rejected")
    print("stub wiring: replay idempotent, one plan per cycle, 409 guards ok")


def main():
    rows=list(demo.examples())
    keys=("reference","caster_pair","track_code","speed","trim_setting","deviation_mm","calibration")
    rows=[dict(zip(keys,row)) for row in rows]
    pairs={"CASTER-R42":("rubber",42),"CASTER-N36":("nylon",36)}
    grades={"TRACK-BLUE":7,"TRACK-STRICT":9}
    for row in rows:
        row["tread"],row["spacing_cm"]=pairs[row["caster_pair"]]
        row["grade_milli"]=grades[row["track_code"]]
    assert len(rows)==176
    stub_check(rows)
    rng=Random(791225)
    for label,bias in (("normal",0.0),("right-drift",BIAS)):
        signed,absolute=reruns(rows,bias,rng)
        mean_signed=sum(signed)/len(signed)
        mean_absolute=sum(absolute)/len(absolute)
        print(f"{label}: {RUNS} re-runs, mean signed {mean_signed:+.4f} mm, "
              f"mean abs {mean_absolute:.4f} mm, max abs {max(absolute):.4f} mm")
        assert abs(mean_signed)<=0.2 and mean_absolute<=0.2,label
    noisy=Random(31117)
    for label,bias in (("normal/noisy",0.0),("right-drift/noisy",BIAS)):
        signed,_=reruns(rows,bias,noisy,noise=0.42)
        mean_signed=sum(signed)/len(signed)
        print(f"{label}: {RUNS} re-runs with +/-0.42 mm read noise, mean signed {mean_signed:+.4f} mm")
        assert abs(mean_signed)<=0.2,label
    start=perf_counter()
    for _ in range(RUNS):
        fitted=conformal.fit_model(rows)
        report(fitted,{"speed":24,"grade_milli":7,"spacing_cm":42,"tread":"rubber"},
               1.0,4.9,[1.7,2.4])
    elapsed=perf_counter()-start
    print(f"32 consecutive two-gear reports (model refit each): {elapsed:.3f}s")
    assert elapsed<3.0
    print("forecast contract holds: <=0.2 mm average error, 32 reports well under 3s")


if __name__=="__main__":
    main()
