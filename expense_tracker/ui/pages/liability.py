import reflex as rx

from expense_tracker.ui.layout import base_layout


def liability_page() -> rx.Component:
    return base_layout(rx.heading("Liability Management", size="6"))
