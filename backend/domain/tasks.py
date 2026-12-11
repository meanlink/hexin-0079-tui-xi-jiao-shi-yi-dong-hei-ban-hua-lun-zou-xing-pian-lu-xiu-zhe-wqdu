from core.errors import DomainError
from domain.planning import plan


def run(conn,kind,payload):
    if kind=="calibrate_chalk_alignment":
        return plan(conn,payload["order_id"],payload["cycle"])
    raise DomainError(400,"Unknown worker calculation")
