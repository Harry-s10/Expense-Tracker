from typing import Annotated

import reflex as rx
from sqlmodel import Field


class Category(rx.Model, table=True):
    """
    Lookup table for category (e.g. Food, Rent, Utilities)
    """

    name: Annotated[str, Field(..., min_length=3, index=True, description="Category name")]
    description: Annotated[str | None, Field(None, description="Category description")]
