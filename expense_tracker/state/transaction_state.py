from datetime import datetime

import reflex as rx

from expense_tracker.core import AccountService, BudgetService, CategoryService, TransactionService
from expense_tracker.models import Account, Budget, Category, Transaction, TransactionType, TransactionView
from expense_tracker.util import current_datetime


class TransactionState(rx.State):
    """State for managing Transactions."""

    # Data for UI
    transactions: list[TransactionView] = []

    # Lookup lists for Dropdowns
    accounts: list[Account] = []
    categories: list[Category] = []
    budgets: list[Budget] = []

    # Dialog State
    is_dialog_open: bool = False
    is_editing: bool = False
    editing_id: int = -1

    # Form Fields
    form_name: str = ""
    form_amount: str = ""
    form_type: str = TransactionType.EXPENSE.value
    form_date: str = current_datetime().strftime("%Y-%m-%d")
    form_source_account_id: str = ""
    form_destination_account_id: str = ""
    form_category_id: str = ""
    form_budget_id: str = ""

    def fetch_data(self):
        """
        Fetches all transactions and related entities, then flattens them for the UI.
        """
        with rx.session() as session:
            # 1. Fetch Related Entities for lookups/dropdowns
            self.accounts = AccountService.get_all(session)
            self.categories = CategoryService.get_all(session)
            self.budgets = BudgetService.get_all(session)

            # Create lookup dicts for fast name retrieval
            acc_map = {a.id: a.name for a in self.accounts}
            cat_map = {c.id: c.name for c in self.categories}
            bud_map = {b.id: b.name for b in self.budgets}

            # 2. Fetch Transactions
            raw_txns = TransactionService.get_all(session, limit=500)  # Limit for performance

            # 3. Transform to View Model
            self.transactions = []
            for txn in raw_txns:
                self.transactions.append(
                    TransactionView(
                        id=txn.id,
                        name=txn.name,
                        amount=txn.amount,
                        type=txn.type.value,
                        date=txn.date.strftime("%Y-%m-%d"),
                        source_account_name=acc_map.get(txn.source_account_id, "-") if txn.source_account_id else "-",
                        destination_account_name=acc_map.get(txn.destination_account_id, "-")
                        if txn.destination_account_id
                        else "-",
                        category_name=cat_map.get(txn.category_id, "-") if txn.category_id else "-",
                        budget_name=bud_map.get(txn.budget_id, "-") if txn.budget_id else "-",
                    )
                )

    def open_add_dialog(self):
        self.is_editing = False
        self.editing_id = -1
        self.form_name = ""
        self.form_amount = ""
        self.form_type = TransactionType.EXPENSE.value
        self.form_date = current_datetime().strftime("%Y-%m-%d")
        self.form_source_account_id = ""
        self.form_destination_account_id = ""
        self.form_category_id = ""
        self.form_budget_id = ""
        self.is_dialog_open = True

    def open_edit_dialog(self, txn: TransactionView):
        # We need to fetch the raw transaction to get IDs since View only has names
        with rx.session() as session:
            raw_txn = TransactionService.get(session, txn.id)
            if raw_txn:
                self.is_editing = True
                self.editing_id = raw_txn.id
                self.form_name = raw_txn.name
                self.form_amount = str(raw_txn.amount)
                self.form_type = raw_txn.type.value
                self.form_date = raw_txn.date.strftime("%Y-%m-%d")
                self.form_source_account_id = str(raw_txn.source_account_id) if raw_txn.source_account_id else ""
                self.form_destination_account_id = (
                    str(raw_txn.destination_account_id) if raw_txn.destination_account_id else ""
                )
                self.form_category_id = str(raw_txn.category_id) if raw_txn.category_id else ""
                self.form_budget_id = str(raw_txn.budget_id) if raw_txn.budget_id else ""
                self.is_dialog_open = True

    def close_dialog(self):
        self.is_dialog_open = False

    def save_transaction(self):
        try:
            amount = float(self.form_amount) if self.form_amount else 0.0
            date_obj = datetime.strptime(self.form_date, "%Y-%m-%d")

            # Helper to convert empty strings to None for optional IDs
            def get_id(val: str):
                return int(val) if val and val.isdigit() else None

            txn_data = {
                "name": self.form_name,
                "amount": amount,
                "type": self.form_type,
                "date": date_obj,
                "source_account_id": get_id(self.form_source_account_id),
                "destination_account_id": get_id(self.form_destination_account_id),
                "category_id": get_id(self.form_category_id),
                "budget_id": get_id(self.form_budget_id),
            }

        except ValueError:
            return  # Basic error handling

        with rx.session() as session:
            if self.is_editing:
                TransactionService.update(session, self.editing_id, **txn_data)
            else:
                new_txn = Transaction(**txn_data)
                TransactionService.create(session, new_txn)

        self.close_dialog()
        self.fetch_data()

    def delete_transaction(self, txn_id: int):
        with rx.session() as session:
            TransactionService.delete(session, txn_id)
        self.fetch_data()

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_amount(self, value: str):
        self.form_amount = value

    def set_form_type(self, value: str):
        self.form_type = value

    def set_form_date(self, value: str):
        self.form_date = value

    def set_form_source_account_id(self, value: str):
        self.form_source_account_id = value

    def set_form_destination_account_id(self, value: str):
        self.form_destination_account_id = value

    def set_form_category_id(self, value: str):
        self.form_category_id = value

    def set_form_budget_id(self, value: str):
        self.form_budget_id = value

    def set_is_dialog_open(self, value: bool):
        self.is_dialog_open = value
        if not value:
            self.is_editing = False
            self.editing_id = -1
            self.form_name = ""
            self.form_amount = ""
            self.form_type = TransactionType.EXPENSE.value
            self.form_date = current_datetime().strftime("%Y-%m-%d")
            self.form_source_account_id = ""
            self.form_destination_account_id = ""
            self.form_category_id = ""
            self.form_budget_id = ""
            self.is_dialog_open = False
