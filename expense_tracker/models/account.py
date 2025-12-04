from enum import Enum
from typing import Annotated, Any

import reflex as rx
from sqlalchemy import Index, text
from sqlmodel import Field


class AccountType(str, Enum):
    BANK = ("Bank Account",)
    CASH = ("Cash Wallet",)
    CREDIT = "Credit Card"


class Account(rx.Model, table=True):
    __table_args__ = (
        Index("idx_only_one_primary_account", "is_primary", unique=True, sqlite_where=text("is_primary")),
    )
    name: Annotated[str, Field(..., min_length=3, index=True, description="Name of the account")]
    type: Annotated[str | None, Field(AccountType.BANK, description="Account type")]
    description: Annotated[str | None, Field(None, description="Account description")]
    balance: Annotated[float, Field(0.0, description="Balance")]
    is_primary: Annotated[bool, Field(False, description="Primary account")]
    is_active: Annotated[bool, Field(True, description="Account status")]
    include_in_net_worth: Annotated[bool, Field(False, description="Include in net worth")]

    def model_post_init(self, __context: Any, /) -> None:
        if self.type == AccountType.CREDIT and self.include_in_net_worth:
            self.include_in_net_worth = False
