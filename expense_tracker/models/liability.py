from datetime import datetime
from enum import Enum
from typing import Annotated

import reflex as rx
from dateutil.relativedelta import relativedelta
from sqlmodel import Field

from expense_tracker.util.date_time import current_datetime


class LiabilityType(str, Enum):
    LOAN = "Loan"
    EMI = "EMI"
    DEBT = "Debt"


class InterestPeriod(str, Enum):
    MONTHLY = "Per Month"
    YEARLY = "Per Year"


class DebtDirection(str, Enum):
    PAYABLE = "I Owe (Liability)"
    RECEIVABLE = "I am Owed (Asset)"


class Liability(rx.Model, table=True):
    name: Annotated[str, Field(..., min_length=3, index=True, description="Liability Name")]
    type: Annotated[LiabilityType, Field(LiabilityType.DEBT, description="Liability Type")]
    # Financials
    amount: Annotated[float, Field(0.0, description="Principal Amount")]
    interest: Annotated[float, Field(0.0, ge=0.0, le=100.0, description="Interest Rate in %")]
    interest_period: Annotated[InterestPeriod, Field(InterestPeriod.MONTHLY, description="Interest Period")]
    # Dates
    start_date: Annotated[datetime, Field(default_factory=current_datetime, description="Start Date")]
    end_date: Annotated[datetime | None, Field(None, description="End Date")]
    # Tracking
    amount_prepaid: Annotated[float, Field(0.0, ge=0.0, description="Liability amount already prepaid")]
    amount_paid: Annotated[float, Field(0.0, ge=0.0, description="Amount paid")]
    # Direction: Do I owe this money, or is it owed to me?
    direction: Annotated[DebtDirection, Field(DebtDirection.PAYABLE, description="Debt Direction")]
    # Source details
    source_account_id: Annotated[int | None, Field(None, foreign_key="account.id", description="Source account")]
    source_text: Annotated[str | None, Field(None, description="Name of source if not account")]
    # Destination details
    destination_account_id: Annotated[
        int | None, Field(None, foreign_key="account.id", description="Destination account")
    ]
    destination_text: Annotated[str | None, Field(None, description="Name of destination if not account")]

    description: Annotated[str | None, Field(None, description="Liability description")]
    include_in_net_worth: Annotated[bool, Field(False)]

    @property
    def total_months(self) -> int:
        if not self.start_date or not self.end_date:
            return 0
        diff = relativedelta(self.end_date, self.start_date)
        return diff.years * 12 + diff.months

    @property
    def total_amount_with_interest(self) -> float:
        rate = self.interest / 100
        if self.interest_period == InterestPeriod.MONTHLY:
            rate = rate * 12
        years = self.total_months / 12
        interest_amount = self.amount * rate * years
        return self.amount + interest_amount

    @property
    def remaining_amount(self) -> float:
        return max(0.0, self.total_amount_with_interest - self.amount_prepaid - self.amount_paid)

    @property
    def monthly_payment(self) -> float:
        if self.total_months == 0:
            return 0.0
        return self.total_amount_with_interest / self.total_months


class LiabilityView(rx.Model):
    """
    A view model to ensure calculated properties are serialized for the frontend.
    Reflex doesn't automatically serialize @property methods from SQLModel.
    """

    id: int
    name: str
    type: str
    amount: float
    interest: float
    interest_period: str
    start_date: datetime
    end_date: datetime | None = None
    direction: str
    amount_paid: float

    # Calculated fields
    total_amount_with_interest: float = 0.0
    monthly_payment: float = 0.0
    remaining_amount: float = 0.0
    total_months: int = 0
