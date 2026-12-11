from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import gear_plans, intake, signoff, travel_store, witnesses
from domain.contracts import GearPlanIn, OrderIn, RecenterIn, SignIn, WitnessIn

router=APIRouter(prefix="/travel-orders",tags=["Conformal lane fits and positioning witness"])


@router.post("",status_code=202)
def create(body: OrderIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return intake.create(conn,body,user["id"])


@router.get("/{item}")
def detail(item: int,_=Depends(allow())):
    with transaction() as conn:
        return travel_store.detail(conn,item)


@router.post("/{item}/witness")
def witness(item: int,body: WitnessIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return witnesses.record(conn,travel_store.order(conn,item,lock=True),body,user["id"])


@router.post("/{item}/recenter",status_code=202)
def recenter(item: int,body: RecenterIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return intake.recenter(conn,travel_store.order(conn,item,lock=True),body.trim_setting,user["id"])


@router.post("/{item}/gear-plan")
def gear_plan(item: int,body: GearPlanIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return gear_plans.arrange(conn,travel_store.order(conn,item,lock=True),body.candidates,user["id"])


@router.post("/{item}/sign")
def file_card(item: int,body: SignIn,user=Depends(allow("admin"))):
    with transaction() as conn:
        return signoff.sign(conn,travel_store.order(conn,item,lock=True),body.card_ref,user["id"])
