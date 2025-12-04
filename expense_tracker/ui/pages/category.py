import reflex as rx

from expense_tracker.ui.layout import base_layout


def category_page() -> rx.Component:
    return base_layout(rx.heading("Category Management", size="6"))

def category_content() -> rx.Component:
