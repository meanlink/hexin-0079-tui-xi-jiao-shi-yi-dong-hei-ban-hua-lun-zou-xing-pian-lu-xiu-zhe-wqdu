from hashlib import sha256
import json
from math import ceil

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def features(r):
    speed, trim = r["speed"]/30, r["trim_setting"]
    return [speed,r["grade_milli"]/10,r["spacing_cm"]/40,float(r["tread"]=="nylon"),trim,speed*trim]


def fit(rows,scenario):
    train=[row for row in rows if not row["calibration"]]
    calibrate=[row for row in rows if row["calibration"]]
    if len(train)<40 or len(calibrate)<20:
        raise ValueError("Need distinct fit and calibration subsets before conformal prediction")
    model=make_pipeline(StandardScaler(),Ridge(alpha=1.2)).fit(
        [features(r) for r in train],[r["deviation_mm"] for r in train],
    )
    errors=np.abs(model.predict([features(r) for r in calibrate])-[r["deviation_mm"] for r in calibrate])
    n=len(errors)
    radius=float(np.sort(errors)[min(n,ceil((n+1)*0.90))-1])
    center=float(model.predict([features(scenario)])[0])
    digest=sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    return {"center":center,"lower":center-radius,"upper":center+radius,"radius":radius,"digest":digest,
            "fit_count":len(train),"calibration_count":n,"coverage_nominal":0.90}
