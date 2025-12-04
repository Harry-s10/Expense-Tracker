import reflex as rx

from expense_tracker.ui.layout import base_layout


def transaction_page() -> rx.Component:
    return base_layout(rx.heading("Transaction Management", size="6"))
