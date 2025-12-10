import reflex as rx
from pydantic import BaseModel

from expense_tracker.core import AccountService, SubscriptionService, TransactionService
from expense_tracker.models import Account, Subscription, Transaction


class MenuItem(BaseModel):
    """A sidebar menu item."""

    name: str
    icon: str
    path: str


class DashboardState(rx.State):
    """
    The Global Application State.
    """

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
    active_page: str = "Dashboard"
    user_name: str = "Harish Soren"
    net_worth: float = 0.0
    recent_transactions: list[Transaction] = []
    active_subscriptions: list[Subscription] = []
    accounts: list[Account] = []

    def load_values(self):
        with rx.session() as session:
            self.net_worth = AccountService.get_net_worth(session)
            self.accounts = AccountService.get_all(session)
            self.recent_transactions = TransactionService.get_all(session, limit=5)
            self.active_subscriptions = SubscriptionService.get_all(session)

    @rx.event
    def set_active_page(self, page_name: str):
        """Set the currently active page in the sidebar."""
        self.active_page = page_name
