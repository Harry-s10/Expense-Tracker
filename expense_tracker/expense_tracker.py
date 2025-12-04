"""Welcome to Reflex! This file outlines the steps to create a basic app."""

import reflex as rx

from . import ui


def index() -> rx.Component:
    # Welcome Page (Index)
    return ui.dashboard_page()


app = rx.App(theme=rx.theme(appearance="light", has_background=False, radius="medium", accent_color="indigo"))

app.add_page(index, "/", "Dashboard")
app.add_page(ui.transaction_page(), "/transactions", "Transactions")
app.add_page(ui.account_page(), "/accounts", "Accounts")
app.add_page(ui.liability_page(), "/liabilities", "Liabilities")
app.add_page(ui.subscription_page(), "/subscriptions", "Subscriptions")
app.add_page(ui.category_page(), "/categories", "Categories")
app.add_page(ui.budget_page(), "/budgets", "Budgets")
