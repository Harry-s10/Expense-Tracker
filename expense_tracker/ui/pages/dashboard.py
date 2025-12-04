import reflex as rx

from expense_tracker.state import State
from expense_tracker.ui.layout import base_layout


def stat_card(label: str, value: str, help_text: str):
    return rx.card(
        rx.vstack(
            rx.text(label, size="2", color_scheme="gray"),
            rx.heading(value, size="6"),
            rx.text(help_text, size="1", color_scheme="gray"),
            spacing="1",
        ),
        size="2",
    )


def dashboard_content() -> rx.Component:
    return rx.vstack(
        rx.heading("Dashboard", size="6"),
        rx.grid(
            stat_card("Net Worth", f"₹{State.net_worth}", "Total Asset"),
            stat_card(
                "Active Subs",
                f"{State.active_subscriptions.length()}",  # pyright: ignore[reportAttributeAccessIssue]
                "Monthly Recurring",
            ),
            stat_card(
                "Accounts",
                f"{State.accounts.length()}",  # pyright: ignore[reportAttributeAccessIssue]
                "Active Bank/Wallets",
            ),
            columns="3",
            spacing="4",
            width="100%",
        ),
        spacing="6",
        width="100%",
        on_mount=State.load_dashboard_data,  # pyright: ignore[reportArgumentType]
    )


def dashboard_page() -> rx.Component:
    return base_layout(dashboard_content())
