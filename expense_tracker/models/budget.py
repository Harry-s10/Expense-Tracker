from typing import Annotated

import reflex as rx
from sqlmodel import Field


class Budget(rx.Model, table=True):
    name: Annotated[str, Field(..., index=True, min_length=3, unique=True, description="Budget name")]
    limit: Annotated[float, Field(0.0, ge=0.0, description="Budget limit")]
    period: Annotated[str, Field("Monthly", description="Budget limit")]
    used_limit: Annotated[float, Field(0.0, ge=0.0, description="Budget limit used")]

    @property
    def remaining_limit(self) -> float:
        return self.limit - self.used_limit

    @property
    def within_limit(self) -> bool:
        return self.remaining_limit >= 0
