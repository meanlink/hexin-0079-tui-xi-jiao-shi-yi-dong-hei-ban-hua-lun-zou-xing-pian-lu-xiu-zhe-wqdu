from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator

Code=Annotated[str,Field(min_length=3,max_length=30,pattern=r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")]
Trim=Annotated[float,Field(ge=-3,le=3,allow_inf_nan=False)]


class OrderIn(BaseModel):
    reference: Code
    frame_code: Code
    track_code: Code
    speed: int=Field(ge=5,le=65)
    trim_setting: Trim


class PointIn(BaseModel):
    checkpoint: Literal[0,25,50]
    deviation_mm: float=Field(ge=-20,le=20,allow_inf_nan=False)


class WitnessIn(BaseModel):
    track_code: Code
    points: list[PointIn]=Field(min_length=3,max_length=3)

    @model_validator(mode="after")
    def complete_line(self):
        if {row.checkpoint for row in self.points}!={0,25,50}:
            raise ValueError("Capture each marked track checkpoint exactly once")
        return self


class RecenterIn(BaseModel):
    trim_setting: Trim


class GearPlanIn(BaseModel):
    candidates: list[Trim]=Field(min_length=2,max_length=2)

    @model_validator(mode="after")
    def distinct(self):
        if self.candidates[0]==self.candidates[1]:
            raise ValueError("Offer two distinct candidate centering trims")
        return self


class SignIn(BaseModel):
    card_ref: Code
