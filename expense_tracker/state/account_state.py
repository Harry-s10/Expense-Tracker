import reflex as rx

from expense_tracker.core import AccountService
from expense_tracker.models import Account, AccountType


class AccountState(rx.State):
    """State for managing Accounts."""

    accounts: list[Account] = []
    total_balance: float = 0.0
    net_worth: float = 0.0  # Placeholder if you want to track assets vs debts later

    # Dialog Statet
    is_dialog_open: bool = False
    is_editing: bool = False
    editing_id: int = -1

    # Form Fields
    form_name: str = ""
    form_type: str = AccountType.BANK
    form_balance: str = ""

    def fetch_data(self):
        """Fetch all accounts and calculate totals."""
        with rx.session() as session:
            self.accounts = AccountService.get_all(session)

            # Simple sum of balances
            total = sum(a.balance for a in self.accounts)
            self.total_balance = total
            self.net_worth = total  # In a full app, subtract liabilities here

    def open_add_dialog(self):
        self.is_editing = False
        self.editing_id = -1
        self.form_name = ""
        self.form_type = AccountType.BANK
        self.form_balance = ""
        self.is_dialog_open = True

    def open_edit_dialog(self, account: Account):
        self.is_editing = True
        self.editing_id = account.id
        self.form_name = account.name
        self.form_type = account.type
        self.form_balance = str(account.balance)
        self.is_dialog_open = True

    def close_dialog(self):
        self.is_dialog_open = False

    def save_account(self):
        try:
            balance = float(self.form_balance) if self.form_balance else 0.0
        except ValueError:
            return  # Handle error appropriately

        with rx.session() as session:
            if self.is_editing:
                account = AccountService.get(session, self.editing_id)
                if account:
                    account.name = self.form_name
                    account.type = self.form_type
                    account.balance = balance
                    session.add(account)
                    session.commit()
            else:
                new_account = Account(name=self.form_name, type=self.form_type, balance=balance)
                session.add(new_account)
                session.commit()

        self.close_dialog()
        self.fetch_data()

    def delete_account(self, account_id: int):
        with rx.session() as session:
            account = session.get(Account, account_id)
            if account:
                session.delete(account)
                session.commit()
        self.fetch_data()

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_type(self, value: str):
        self.form_type = value

    def set_form_balance(self, value: str):
        self.form_balance = value

    def set_is_dialog_open(self, value: bool):
        self.is_dialog_open = value
        if not self.is_dialog_open:
            self.is_editing = False
            self.editing_id = -1
            self.form_name = ""
            self.form_type = AccountType.BANK
            self.form_balance = ""
            self.is_dialog_open = False
