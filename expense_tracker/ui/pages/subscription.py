import reflex as rx

from expense_tracker.ui.layout import base_layout


def subscription_page() -> rx.Component:
    return base_layout(rx.heading("Subscription Management", size="6"))
