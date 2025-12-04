import reflex as rx

from expense_tracker.models import Transaction
from expense_tracker.state.account_state import AccountState
from expense_tracker.ui.layout import base_layout


def stat_card(label: str, value: str, help_text: str, icon: str, color_scheme: str):
    """
    A modern stat card with an icon and trend indicator.
    """
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(label, size="2", weight="medium", color_scheme="gray"),
                rx.heading(value, size="7", weight="bold"),
                rx.text(help_text, size="1", color_scheme="gray"),
                align_items="start",
                spacing="1",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(icon, size=24, color=rx.color(color_scheme, 11)),
                width="48px",
                height="48px",
                border_radius="full",
                bg=rx.color(color_scheme, 3),
            ),
            width="100%",
            align_items="center",
        ),
        size="3",
        variant="surface",
    )


def transaction_item(txn: Transaction):
    """
    Renders a single transaction row.
    Uses rx.cond() instead of Python if/else for conditional logic.
    """
    return rx.hstack(
        rx.center(
            # FIX: Use rx.cond to switch icons based on type
            rx.icon(
                rx.cond(txn.type == "Expense", "arrow-down-right", "arrow-up-right"),
                size=18,
                color=rx.cond(txn.type == "Expense", rx.color("red", 11), rx.color("green", 11)),
            ),
            width="36px",
            height="36px",
            border_radius="full",
            # FIX: Use rx.cond for background color
            bg=rx.cond(txn.type == "Expense", rx.color("red", 3), rx.color("green", 3)),
        ),
        rx.vstack(
            rx.text(txn.name, weight="bold", size="2"),
            # Simple date display (convert var to string)
            rx.text(txn.date.to_string(), size="1", color_scheme="gray"),
            spacing="1",
            align_items="start",
        ),
        rx.spacer(),
        rx.hstack(
            # Conditional +/- sign
            rx.text(rx.cond(txn.type == "Expense", "-", "+"), weight="bold", size="3"),
            rx.text(f"${txn.amount}", weight="bold", size="3"),
            spacing="0",
            color_scheme=rx.cond(txn.type == "Expense", "red", "green"),
        ),
        padding="3",
        border_bottom=f"1px solid {rx.color('gray', 4)}",
        width="100%",
        align_items="center",
        _hover={"bg": rx.color("gray", 2)},
    )


def dashboard_content() -> rx.Component:
    return rx.vstack(
        rx.heading("Dashboard", size="8", weight="bold", margin_bottom="2"),
        # Top Stats Row
        rx.grid(
            stat_card("Net Worth", f"${AccountState.net_worth}", "Total Assets - Liabilities", "wallet", "blue"),
            stat_card(
                "Active Subs",
                f"{AccountState.active_subscriptions.length()}",
                "Recurring Payments",
                "calendar-clock",
                "purple",
            ),
            stat_card("Accounts", f"{AccountState.accounts.length()}", "Active Banks & Wallets", "landmark", "teal"),
            columns="3",
            spacing="4",
            width="100%",
        ),
        rx.separator(margin_y="6"),
        rx.grid(
            # Column 1: Recent Transactions
            rx.card(
                rx.vstack(
                    rx.hstack(
                        rx.icon("activity", size=20, color=rx.color("gray", 10)),
                        rx.heading("Recent Activity", size="4"),
                        align_items="center",
                        margin_bottom="2",
                    ),
                    rx.scroll_area(
                        rx.vstack(
                            rx.foreach(AccountState.recent_transactions, transaction_item), width="100%", spacing="0"
                        ),
                        height="350px",
                        type="always",
                        scrollbars="vertical",
                    ),
                    width="100%",
                ),
                variant="surface",
            ),
            # Column 2: Placeholder for Charts/Analysis
            rx.card(
                rx.center(
                    rx.vstack(
                        rx.icon("pie-chart", size=48, color=rx.color("gray", 8)),
                        rx.text("Spending Analysis Coming Soon", color_scheme="gray"),
                        spacing="2",
                        align_items="center",
                    ),
                    height="100%",
                ),
                variant="surface",
                height="100%",
            ),
            columns="2",
            spacing="4",
            width="100%",
        ),
        spacing="4",
        width="100%",
        on_mount=AccountState.load_values,
    )


def dashboard_page() -> rx.Component:
    return base_layout(dashboard_content())
