import csv
import io

import reflex as rx
from pydantic import BaseModel

from expense_tracker.models import Account, Budget, Category, Liability, Subscription, Transaction


class MenuItem(BaseModel):
    """A sidebar menu item."""

    name: str
    icon: str
    path: str


class SettingsState(rx.State):
    """State for managing application settings."""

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
    currency: str = "USD ($)"
    theme_mode: str = "System"
    accent_color: str = "teal"  # Default accent color

    # Export/Import State
    is_exporting: bool = False

    def set_theme(self, mode: str):
        self.theme_mode = mode
        # Logic to apply theme globally would go here (Reflex often handles this via color_mode)
        # For now, we simulate saving the preference

    def set_accent_color(self, color: str):
        self.accent_color = color.lower()

    def get_accent_color_class(self, prefix: str = "text") -> str:
        """Helper to generate dynamic Tailwind classes based on accent color."""
        # This is a bit of a hack since Tailwind needs full class names at build time usually.
        # But Reflex can handle dynamic props.
        # Ideally, we map colors to specific shades.
        return f"{prefix}-{self.accent_color}-600"

    def get_hover_bg_class(self) -> str:
        return f"hover:bg-{self.accent_color}-50 dark:hover:bg-{self.accent_color}-900/20"

    def get_border_hover_class(self) -> str:
        return f"hover:border-{self.accent_color}-200 dark:hover:border-{self.accent_color}-800"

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

        target_model = model_map.get(model_name)
        if target_model:
            with rx.session() as session:
                # 1. Fetch Data
                records = session.exec(select(target_model)).all()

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
                # Trigger download logic here (e.g., using rx.download)
                # For now, we just print or toast
                print(f"Exported {len(records)} rows for {model_name}")

        self.is_exporting = False
        return rx.toast.info(f"{model_name} exported successfully!")

    def import_csv_placeholder(self):
        return rx.toast.warning("CSV Import feature coming soon!")

    def generate_report_placeholder(self):
        return rx.toast.info("Generating PDF report... (Feature coming soon)")

    def reset_app_data(self):
        """DANGER: Clears all tables."""
        # Add confirmation logic in UI before calling this
        return rx.toast.error("Reset functionality disabled for safety in demo.")
