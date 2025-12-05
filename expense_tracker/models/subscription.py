from datetime import datetime
from typing import Annotated

import reflex as rx
from sqlmodel import Field

from expense_tracker.models.transaction import TransactionType
from expense_tracker.util.date_time import current_datetime


class Subscription(rx.Model, table=True):
    name: Annotated[str, Field(..., min_length=3, description="Subscription name")]
    amount: Annotated[float, Field(..., gt=0, description="Amount")]
    type: Annotated[TransactionType, Field(TransactionType.EXPENSE, description="Type")]
    schedule_date: Annotated[datetime, Field(default_factory=current_datetime, description="Scheduled date & time")]
    is_paid: Annotated[bool, Field(False)]
    is_cancelled: Annotated[bool, Field(False)]
    source_account_id: Annotated[int | None, Field(None, foreign_key="account.id")]
    # destination_account_id: Annotated[int | None, Field(None, foreign_key="account.id")]
    category_id: Annotated[int | None, Field(None, foreign_key="category.id")]
    budget_id: Annotated[int | None, Field(None, foreign_key="budget.id")]
