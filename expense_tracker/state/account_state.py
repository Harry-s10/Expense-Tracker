import reflex as rx

from expense_tracker.core import AccountService, SubscriptionService, TransactionService
from expense_tracker.models import Account, Subscription, Transaction


class AccountState(rx.State):
    """
    The Global Application State.
    """

    sidebar_items = [
        {"name": "Dashboard", "icon": "layout-dashboard", "url": "/"},
        {"name": "Transactions", "icon": "arrow-right-left", "url": "/transactions"},
        {"name": "Subscriptions", "icon": "calendar-clock", "url": "/subscriptions"},
        {"name": "Budgets", "icon": "piggy-bank", "url": "/budgets"},
        {"name": "Accounts", "icon": "landmark", "url": "/accounts"},
        {"name": "Liabilities", "icon": "credit-card", "url": "/liabilities"},
        {"name": "Categories", "icon": "tag", "url": "/categories"},
        {"name": "Settings", "icon": "settings", "url": "/settings"},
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
