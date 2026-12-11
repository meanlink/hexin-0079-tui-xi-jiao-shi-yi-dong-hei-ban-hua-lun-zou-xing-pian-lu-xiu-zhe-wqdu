from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import track_assets

router=APIRouter(tags=["Caster frame and chalk guides"])


@router.get("/frames/{code}")
def frame(code: str,_=Depends(allow())):
    with transaction() as conn:
        return track_assets.frame(conn,code)


@router.get("/tracks/{code}")
def track(code: str,_=Depends(allow())):
    with transaction() as conn:
        return track_assets.track(conn,code)
