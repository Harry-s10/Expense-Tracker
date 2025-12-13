from datetime import datetime
from enum import Enum
from typing import Annotated

import reflex as rx
from sqlmodel import Field

from expense_tracker.util.date_time import current_datetime


class TransactionType(str, Enum):
    INCOME = "Income"
    EXPENSE = "Expense"
    TRANSFER = "Transfer"


class Transaction(rx.Model, table=True):
    name: Annotated[str, Field(..., min_length=3, description="Transaction name")]
    amount: Annotated[float, Field(..., gt=0, description="Transaction amount")]
    type: Annotated[TransactionType, Field(TransactionType.EXPENSE, description="Transaction type")]
    date: Annotated[datetime, Field(default_factory=current_datetime, description="Transaction Date & time")]
    created_at: Annotated[datetime, Field(default_factory=current_datetime)]
    source_account_id: Annotated[int | None, Field(None, foreign_key="account.id")]
    destination_account_id: Annotated[int | None, Field(None, foreign_key="account.id")]
    category_id: Annotated[int | None, Field(None, foreign_key="category.id")]
    budget_id: Annotated[int | None, Field(None, foreign_key="budget.id")]


class TransactionView(rx.Model):
    """
    A flattened view of a transaction including related names for the UI table.
    """

    id: int
    name: str
    amount: float
    type: str
    date: str
    source_account_name: str = "-"
    destination_account_name: str = "-"
    category_name: str = "-"
    budget_name: str = "-"
