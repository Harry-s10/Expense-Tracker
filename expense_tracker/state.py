import reflex as rx

from expense_tracker.core import AccountService, SubscriptionService, TransactionService
from expense_tracker.models import Account, AccountType, Subscription, Transaction, TransactionType


class State(rx.State):
    """
    The Global Application State.
    """

    net_worth = 0.0
    recent_transactions: list[Transaction] = []
    active_subscriptions: list[Subscription] = []
    accounts = []

    def load_dashboard_data(self):
        with rx.session() as session:
            self.net_worth = AccountService.get_net_worth(session)
            self.accounts = AccountService.get_all(session)
            self.recent_transactions = TransactionService.get_all(session, limit=5)
            self.active_subscriptions = SubscriptionService.get_all(session)

    def add_demo_data(self):
        with rx.session() as session:
            acc = Account(name="Main Bank", balance=5000.0, type=AccountType.BANK, is_primary=True)  # pyright: ignore[reportCallIssue]
            AccountService.create(session, acc)

            txn = Transaction(  # pyright: ignore[reportCallIssue]
                name="Grocery Run",
                amount=150.0,
                category="Food",  # pyright: ignore[reportCallIssue]
                type=TransactionType.EXPENSE,
                source_account_id=acc.id,
            )
            TransactionService.create(session, txn)

        self.load_dashboard_data()
