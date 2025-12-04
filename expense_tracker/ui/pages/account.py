import reflex as rx

from expense_tracker.ui.layout import base_layout


def account_page() -> rx.Component:
    return base_layout(rx.heading("Account Management", size="6"))
