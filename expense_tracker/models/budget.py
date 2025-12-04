from typing import Annotated

import reflex as rx
from sqlmodel import Field


class Budget(rx.Model, table=True):
    name: Annotated[str, Field(..., index=True, min_length=3, unique=True, description="Budget name")]
    limit: Annotated[float, Field(0.0, ge=0.0, description="Budget limit")]
    period: Annotated[str, Field("Monthly", description="Budget limit")]
    spent: Annotated[float, Field(0.0, ge=0.0, description="Budget limit used")]

    @property
    def remaining(self) -> float:
        return self.limit - self.spent

    @property
    def within_limit(self) -> bool:
        return self.remaining >= 0

    @property
    def percentage_used(self) -> float:
        if self.limit == 0:
            return 0.0
        return (self.spent / self.limit) * 100
