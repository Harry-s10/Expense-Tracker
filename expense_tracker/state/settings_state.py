import csv
import io

import reflex as rx
from pydantic import BaseModel

from expense_tracker.core import (
    AccountService,
    BudgetService,
    CategoryService,
    LiabilityService,
    SubscriptionService,
    TransactionService,
)
from expense_tracker.models import Account, Budget, Category, Liability, Subscription, Transaction


class CurrencyItem(BaseModel):
    """A currency item."""

    name: str
    symbol: str


class MenuItem(BaseModel):
    """A sidebar menu item."""

    name: str
    icon: str
    path: str


class SettingsState(rx.State):
    """State for managing application settings."""

    currencies_items: list[CurrencyItem] = [
        CurrencyItem(name="INR", symbol="₹"),
        CurrencyItem(name="USD", symbol="$"),
        CurrencyItem(name="EUR", symbol="€"),
        CurrencyItem(name="GBP", symbol="£"),
        CurrencyItem(name="JPY", symbol="¥"),
    ]

    dashboard_menu: list[MenuItem] = [
        MenuItem(name="Overview", icon="layout-dashboard", path="/"),
        MenuItem(name="Transactions", icon="arrow-right-left", path="/transactions"),
        MenuItem(name="Accounts", icon="landmark", path="/accounts"),
    ]

    planning_menu: list[MenuItem] = [
        MenuItem(name="Liabilities", icon="credit-card", path="/liabilities"),
        MenuItem(name="Subscriptions", icon="calendar-clock", path="/subscriptions"),
        MenuItem(name="Budget", icon="piggy-bank", path="/budgets"),
        MenuItem(name="Categories", icon="tag", path="/categories"),
    ]

    system_menu: list[MenuItem] = [
        MenuItem(name="Settings", icon="settings", path="/settings"),
    ]

    # User details
    user_name: str = "Harish Soren"
    user_inital: str = "".join(i[0].upper() for i in user_name.split(" "))

    # User Preferences
    currency: str = rx.LocalStorage(name="currency")
    accent_color: str = rx.LocalStorage(name="accent_color")

    # Export/Import State
    is_exporting: bool = False

    def on_load(self):
        if self.currency is None:
            self.currency = self.currencies_items[0].symbol

    @rx.event
    def export_data(self, model_name: str):
        """
        Exports data for a specific model as a CSV.
        In a real app, this would trigger a file download.
        For this demo, we'll simulate the generation.
        """
        self.is_exporting = True

        # Mapping model names to classes
        model_map = {
            "Transactions": Transaction,
            "Categories": Category,
            "Budgets": Budget,
            "Accounts": Account,
            "Subscriptions": Subscription,
            "Liabilities": Liability,
        }
        service_map = {
            "Transactions": TransactionService,
            "Categories": CategoryService,
            "Budgets": BudgetService,
            "Accounts": AccountService,
            "Subscriptions": SubscriptionService,
            "Liabilites": LiabilityService,
        }

        target_model = model_map.get(model_name)
        target_service = service_map.get(model_name)
        csv_data = None
        if target_model:
            with rx.session() as session:
                # 1. Fetch Data
                records = target_service.get_all(session)

                # 2. Convert to CSV string (Simulation)
                output = io.StringIO()
                writer = csv.writer(output)

                if records:
                    # Header
                    headers = [c.name for c in target_model.__table__.columns]
                    writer.writerow(headers)

                    # Rows
                    for record in records:
                        writer.writerow([getattr(record, c) for c in headers])

                csv_data = output.getvalue()

        self.is_exporting = False
        return (
            rx.download(data=csv_data, filename=f"{model_name}.csv")
            if csv_data
            else rx.toast.warning("No data to export")
        )

    def import_csv_placeholder(self):
        return rx.toast.warning("CSV Import feature coming soon!")

    def generate_report_placeholder(self):
        return rx.toast.info("Generating PDF report... (Feature coming soon)")

    def reset_app_data(self):
        """DANGER: Clears all tables."""
        # Add confirmation logic in UI before calling this
        return rx.toast.error("Reset functionality disabled for safety in demo.")

    def set_currency(self, value: str):
        self.currency = value
