from datetime import datetime
from typing import Annotated

import reflex as rx
from sqlmodel import Field

from expense_tracker.util.date_time import current_datetime


class Goal(rx.Model, table=True):
    """
    Represents a financial goal (e.g., "New Laptop", "Vacation").
    """

    name: Annotated[str, Field(..., min_length=3, description="Goal Name")]
    description: Annotated[str | None, Field(None, description="Optional Description")]

    target_amount: Annotated[float, Field(..., gt=0, description="Total amount needed")]
    saved_amount: Annotated[float, Field(0.0, ge=0.0, description="Amount currently saved")]

    timeline_months: Annotated[int, Field(..., gt=0, description="Target timeline in months")]
    start_date: Annotated[datetime, Field(default_factory=current_datetime)]

    # Status flags
    is_completed: Annotated[bool, Field(False)]
    is_cancelled: Annotated[bool, Field(False)]

    # Future feature: Auto-contribution
    auto_contribute: Annotated[bool, Field(False)]

    category_id: Annotated[int | None, Field(None, foreign_key="category.id")]
    budget_id: Annotated[int | None, Field(None, foreign_key="budget.id")]

    @property
    def expected_monthly_contribution(self) -> float:
        """
        Calculates how much needs to be saved per month to hit the target.
        """
        if self.saved_amount >= self.target_amount:
            return 0.0
        return (self.target_amount - self.saved_amount) / self.timeline_months

    @property
    def progress_percentage(self) -> float:
        if self.target_amount == 0:
            return 0.0
        return min(100.0, (self.saved_amount / self.target_amount) * 100)
