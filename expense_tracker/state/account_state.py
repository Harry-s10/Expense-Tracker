import calendar
from datetime import datetime

import reflex as rx

from expense_tracker.core import AccountService, TransactionService
from expense_tracker.models import Account, AccountType, TransactionType
from expense_tracker.util import current_datetime


class AccountState(rx.State):
    """State for managing Accounts."""

    accounts: list[Account] = []
    total_balance: float = 0.0
    net_worth: float = 0.0

    # Store monthly transaction totals: {account_id: total_amount}
    monthly_activity: dict[int, float] = {}

    # Dialog State
    is_dialog_open: bool = False
    is_editing: bool = False
    editing_id: int = -1

    # Form Fields
    form_name: str = ""
    form_type: str = AccountType.BANK
    form_balance: str = ""
    form_is_primary: bool = False
    form_include_net_worth: bool = True

    def load(self):
        """Fetch all accounts and calculate totals."""
        with rx.session() as session:
            self.accounts = AccountService.get_all(session)

            # Simple sum of balances
            total = sum(a.balance for a in self.accounts)
            self.total_balance = total

            # Calculate Net Worth
            self.net_worth = sum(a.balance for a in self.accounts if getattr(a, "include_in_net_worth", True))

            # --- Calculate Current Month Transaction Totals per Account ---
            now = current_datetime()
            # Start of current month
            start_date = datetime(now.year, now.month, 1)
            # End of current month (last day)
            last_day = calendar.monthrange(now.year, now.month)[1]
            end_date = datetime(now.year, now.month, last_day, 23, 59, 59)

            # Fetch transactions for this month
            # We need to sum amounts where account is source (Expense/Transfer Out) or destination (Income/Transfer In)
            # This logic mimics the service's balance update but purely for aggregation

            # Initialize map
            activity_map = {a.id: 0.0 for a in self.accounts}

            # Query relevant transactions
            recent_txns = TransactionService.recent_transactions(session, start_date, end_date)

            for txn in recent_txns:
                # If Expense: Source Account gets DEBIT (activity increases in magnitude or we just track volume)
                # Let's track NET FLOW (Income - Expense) or TOTAL VOLUME?
                # "Transaction done" usually implies total activity volume, but "Current Month" often means "Change".
                # Let's show Net Change (Income - Expense) for clarity. Green = Net Positive, Red = Net Negative.

                if txn.type == TransactionType.EXPENSE:
                    if txn.source_account_id in activity_map:
                        activity_map[txn.source_account_id] -= txn.amount

                elif txn.type == TransactionType.INCOME:
                    if txn.destination_account_id in activity_map:
                        activity_map[txn.destination_account_id] += txn.amount

                elif txn.type == TransactionType.TRANSFER:
                    if txn.source_account_id in activity_map:
                        activity_map[txn.source_account_id] -= txn.amount
                    if txn.destination_account_id in activity_map:
                        activity_map[txn.destination_account_id] += txn.amount

            self.monthly_activity = activity_map

    def get_monthly_change(self, account_id: int) -> float:
        """Helper to safely get activity from the dict in UI."""
        return self.monthly_activity.get(account_id, 0.0)

    def open_add_dialog(self):
        self.is_editing = False
        self.editing_id = -1
        self.form_name = ""
        self.form_type = AccountType.BANK
        self.form_balance = ""
        self.form_is_primary = False
        self.form_include_net_worth = True
        self.is_dialog_open = True

    def open_edit_dialog(self, account: Account):
        self.is_editing = True
        self.editing_id = account.id
        self.form_name = account.name
        self.form_type = account.type
        self.form_balance = str(account.balance)
        self.form_is_primary = getattr(account, "is_primary", False)
        self.form_include_net_worth = getattr(account, "include_in_net_worth", True)
        self.is_dialog_open = True

    def close_dialog(self):
        self.is_dialog_open = False

    def save_account(self):
        try:
            balance = float(self.form_balance) if self.form_balance else 0.0
        except ValueError:
            return  # Handle error appropriately

        with rx.session() as session:
            # Logic: If marking as primary, unmark all others first
            if self.form_is_primary:
                existing_accounts = self.accounts
                for acc in existing_accounts:
                    if getattr(acc, "is_primary", False):
                        acc.is_primary = False
                        session.add(acc)

            if self.is_editing:
                account = AccountService.get(session, self.editing_id)
                if account:
                    account.name = self.form_name
                    account.type = self.form_type
                    account.balance = balance
                    # Set extra fields if model supports them
                    if hasattr(account, "is_primary"):
                        account.is_primary = self.form_is_primary
                    if hasattr(account, "include_in_net_worth"):
                        account.include_in_net_worth = self.form_include_net_worth
                    AccountService.update(session, account.id)
            else:
                # Create kwargs dict to handle potential missing model fields during dev
                account_data = {
                    "name": self.form_name,
                    "type": self.form_type,
                    "balance": balance,
                    "is_primary": self.form_is_primary,
                    "include_in_net_worth": self.form_include_net_worth,
                }
                # Filter out keys that might not exist in the model yet if using older models
                # For safety, assuming model is up to date based on request context
                new_account = Account(**account_data)
                AccountService.create(session, new_account)

        self.close_dialog()
        self.load()

    def delete_account(self, account_id: int):
        with rx.session() as session:
            account = session.get(Account, account_id)
            if account:
                session.delete(account)
                session.commit()
        self.load()

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_type(self, value: str):
        self.form_type = value

    def set_form_balance(self, value: str):
        self.form_balance = value

    def set_form_is_primary(self, value: bool):
        self.form_is_primary = value

    def set_form_include_net_worth(self, value: bool):
        self.form_include_net_worth = value

    def set_is_dialog_open(self, value: bool):
        self.is_dialog_open = value
        if not self.is_dialog_open:
            self.is_editing = False
            self.editing_id = -1
            self.form_name = ""
            self.form_type = AccountType.BANK
            self.form_balance = ""
            self.is_dialog_open = False
