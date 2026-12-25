"""HTTP request envelopes; persisted entity validation lives in validation.py."""

from typing import Literal

from pydantic import BaseModel, Field, StrictInt, StrictStr


class Login(BaseModel):
    password: str = Field(max_length=500)


class Mutation(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    id: str = Field(min_length=1, max_length=100)
    version: int = Field(ge=0)
    action: str = "save"
    body: dict = Field(default_factory=dict)


class RewardRequestInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    member_id: str
    reward_id: str


class RewardDecisionInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    action: str


class PointAdjustmentInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    member_id: str
    amount: int = Field(strict=True, ge=-100000, le=100000)
    reason: str = Field(default="", max_length=200)


class TimerPenaltyMember(BaseModel):
    member_id: str = Field(max_length=100)
    amount: int = Field(strict=True, ge=0, le=10)


class TimerPenaltyInput(BaseModel):
    timer_id: str = Field(max_length=100)
    points: int = Field(strict=True, ge=1, le=10)
    deductions: list[TimerPenaltyMember] = Field(min_length=1, max_length=100)


class TimerPointMember(BaseModel):
    member_id: str = Field(max_length=100)
    outcome: Literal["yes", "no"]
    amount: int = Field(strict=True, ge=-10, le=10)


class TimerPointsInput(BaseModel):
    timer_id: str = Field(max_length=100)
    points: int = Field(strict=True, ge=1, le=10)
    adjustments: list[TimerPointMember] = Field(min_length=1, max_length=100)


class GamePriceInput(BaseModel):
    price: int = Field(strict=True, ge=1, le=100000)
    version: int = Field(strict=True, ge=0)


class GamePurchaseInput(GamePriceInput):
    request_id: str = Field(min_length=8, max_length=100)
    member_id: str = Field(max_length=100)
    total: int | None = Field(default=None, strict=True, ge=1, le=20)
    difference_count: int | None = Field(default=None, strict=True, ge=5, le=10)
    word_level: int | None = Field(default=None, strict=True, ge=1, le=4)
    memory_pairs: int | None = Field(default=None, strict=True, ge=6, le=10)
    memory_photo_ids: list[str] | None = Field(default=None, min_length=6, max_length=10)


class GameActionInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    version: int = Field(strict=True, ge=1)
    action: str = Field(max_length=20)
    value: StrictInt | StrictStr | None = None


class SavingsGoalInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    version: int = Field(strict=True, ge=0)
    title: str = Field(min_length=1, max_length=80)
    icon: str = Field(min_length=1, max_length=12)
    target: int = Field(strict=True, ge=1, le=100000)


class SavingsContributionInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    member_id: str = Field(max_length=100)
    amount: int = Field(strict=True, ge=1, le=100000)


class SavingsDecisionInput(BaseModel):
    request_id: str = Field(min_length=8, max_length=100)
    version: int = Field(strict=True, ge=1)
    action: Literal["complete", "cancel", "refund"]
    contribution_id: str | None = Field(default=None, max_length=100)
