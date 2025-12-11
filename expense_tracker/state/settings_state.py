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
        CurrencyItem(name="CAD", symbol="C$"),
    ]

    dashboard_menu: list[MenuItem] = [
        MenuItem(name="Overview", icon="layout-dashboard", path="/"),
        MenuItem(name="Transactions", icon="arrow-right-left", path="/transactions"),
        MenuItem(name="Accounts", icon="landmark", path="/accounts"),
    ]

    planning_menu: list[MenuItem] = [
        MenuItem(name="Budget", icon="piggy-bank", path="/budgets"),
        MenuItem(name="Subscriptions", icon="calendar-clock", path="/subscriptions"),
        MenuItem(name="Goals", icon="package_open", path="/goals"),
        MenuItem(name="Liabilities", icon="credit-card", path="/liabilities"),
        MenuItem(name="Categories", icon="tag", path="/categories"),
    ]

    system_menu: list[MenuItem] = [
        MenuItem(name="Settings", icon="settings", path="/settings"),
    ]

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

    # User details
    user_name: str = "Harish Soren"
    user_inital: str = "".join(i[0].upper() for i in user_name.split(" "))

    # User Preferences
    currency: str = rx.LocalStorage(name="currency")

    # Export/Import State
    is_exporting: bool = False
    is_importing: bool = False

    # Import Dialog State
    is_import_dialog_open: bool = False
    import_model: str = "Transactions"  # Default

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

        target_model = self.model_map.get(model_name)
        target_service = self.service_map.get(model_name)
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

    def open_import_dialog(self):
        self.is_import_dialog_open = True

    def close_import_dialog(self):
        self.is_import_dialog_open = False

    def set_import_model(self, model: str):
        self.import_model = model

    async def handle_upload(self, files: list[rx.UploadFile]):
        """
        Handles CSV upload and insertion.
        Determines model based on self.import_model state.
        """
        if not files:
            return

        file = files[0]
        upload_data = await file.read()
        csv_text = upload_data.decode("utf-8")

        target_model = self.model_map.get(self.import_model)
        if not target_model:
            return rx.toast.error("Invalid model selected for import.")

        # Parse CSV
        try:
            csv_reader = csv.DictReader(io.StringIO(csv_text))

            with rx.session() as session:
                count = 0
                for row in csv_reader:
                    # Basic validation: ensure row matches model fields roughly
                    # In a real app, robust validation and type conversion (e.g. strings to floats/dates) is needed here.
                    # For this demo, we assume the CSV format matches the model exactly or use strict defaults.

                    # NOTE: This is a simplified insertion. Real-world usage requires handling
                    # foreign keys (IDs) vs names, date parsing, etc.
                    try:
                        # Filter row keys to only those present in the model
                        valid_keys = {k: v for k, v in row.items() if k in target_model.__fields__}

                        item = target_model(**valid_keys)
                        session.add(item)
                        count += 1
                    except Exception as e:
                        print(f"Skipping row due to error: {e}")
                        continue

                session.commit()
                self.close_import_dialog()
                return rx.toast.success(f"Imported {count} records into {self.import_model}.")

        except Exception as e:
            return rx.toast.error(f"Failed to parse CSV: {str(e)}")

    def generate_report_placeholder(self):
        return rx.toast.info("Generating PDF report... (Feature coming soon)")

    def reset_app_data(self):
        """DANGER: Clears all tables."""
        # Add confirmation logic in UI before calling this
        return rx.toast.error("Reset functionality disabled for safety in demo.")

    def set_currency(self, value: str):
        self.currency = value

    def set_is_import_dialog_open(self, value: bool):
        self.is_import_dialog_open = value
