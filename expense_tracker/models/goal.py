from typing import Annotated

import reflex as rx
from sqlmodel import Field


class Goal(rx.Model, table=True):
    """
    Represents a financial goal (e.g., "New Laptop", "Vacation").
    """

    name: Annotated[str, Field(..., min_length=3, description="Goal Name")]
    description: Annotated[str | None, Field(None, description="Optional Description")]

    target_amount: Annotated[float, Field(..., gt=0, description="Total amount needed")]
    saved_amount: Annotated[float, Field(0.0, ge=0.0, description="Amount currently saved")]

    # Status flags
    is_completed: Annotated[bool, Field(False)]
    is_cancelled: Annotated[bool, Field(False)]

    category_id: Annotated[int | None, Field(None, foreign_key="category.id")]
    budget_id: Annotated[int | None, Field(None, foreign_key="budget.id")]
