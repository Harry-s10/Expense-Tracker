import reflex as rx

from expense_tracker.ui.layout import base_layout


def budget_page() -> rx.Component:
    return base_layout(rx.heading("Budget Management", size="6"))
