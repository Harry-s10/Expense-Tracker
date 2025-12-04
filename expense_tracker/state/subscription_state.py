from datetime import datetime

import reflex as rx

from expense_tracker.core import AccountService, BudgetService, CategoryService, SubscriptionService
from expense_tracker.models import Account, Budget, Category, Subscription, TransactionType


class SubscriptionState(rx.State):
    """
    State for managing Subscriptions.
    """

    subscriptions: list[Subscription] = []
    categories: list[Category] = []
    budgets: list[Budget] = []
    accounts: list[Account] = []
    is_sub_dialog_open: bool = False

    # Form Fields
    sub_form_id: int = 0
    sub_form_name: str = ""
    sub_form_amount: str = ""
    # We store date as string YYYY-MM-DD for the date picker
    sub_form_date: str = datetime.now().strftime("%Y-%m-%d")
    sub_form_category_id: str = ""
    sub_form_budget_id: str = ""
    sub_form_source_account_id: str = ""
    sub_form_destination_account_id: str = ""

    def load_subscriptions(self):
        with rx.session() as session:
            self.subscriptions = SubscriptionService.get_all(session)
            self.categories = CategoryService.get_all(session)
            self.budgets = BudgetService.get_all(session)
            self.accounts = AccountService.get_all(session)

    def set_is_sub_dialog_open(self, value: bool):
        self.is_sub_dialog_open = value
        if not value:
            # Reset form on close
            self.sub_form_id = 0
            self.sub_form_name = ""
            self.sub_form_amount = ""
            self.sub_form_date = datetime.now().strftime("%Y-%m-%d")
            self.sub_form_category_id = ""
            self.sub_form_budget_id = ""
            self.sub_form_source_account_id = ""
            self.sub_form_destination_account_id = ""

    def open_add_sub_dialog(self):
        self.sub_form_id = 0
        self.sub_form_name = ""
        self.sub_form_amount = ""
        self.sub_form_date = datetime.now().strftime("%Y-%m-%d")
        self.sub_form_category_id = ""
        self.sub_form_budget_id = ""
        self.sub_form_source_account_id = ""
        self.sub_form_destination_account_id = ""
        self.is_sub_dialog_open = True

    def open_edit_sub_dialog(self, sub: Subscription):
        self.sub_form_id = sub.id
        self.sub_form_name = sub.name
        self.sub_form_amount = str(sub.amount)
        # Handle datetime conversion safely
        self.sub_form_date = sub.schedule_date
        self.sub_form_category_id = str(sub.category_id) if sub.category_id else ""
        self.sub_form_budget_id = str(sub.budget_id) if sub.budget_id else ""
        self.sub_form_source_account_id = str(sub.source_account_id) if sub.source_account_id else ""
        self.sub_form_destination_account_id = str(sub.destination_account_id) if sub.destination_account_id else ""
        self.is_sub_dialog_open = True

    def save_subscription(self):
        if not self.sub_form_name:
            return rx.window_alert("Name is required.")
        if not self.sub_form_amount:
            return rx.window_alert("Amount is required.")

        try:
            amount_val = float(self.sub_form_amount)
        except ValueError:
            return rx.window_alert("Invalid amount.")

        # Convert string date back to datetime
        try:
            date_val = datetime.strptime(self.sub_form_date, "%Y-%m-%d")
        except ValueError:
            date_val = datetime.now()

        # Handle optional IDs (convert empty string to None)
        cat_id = int(self.sub_form_category_id) if self.sub_form_category_id else None
        budget_id = int(self.sub_form_budget_id) if self.sub_form_budget_id else None
        source_acc_id = int(self.sub_form_source_account_id) if self.sub_form_source_account_id else None
        dest_acc_id = int(self.sub_form_destination_account_id) if self.sub_form_destination_account_id else None

        with rx.session() as session:
            if self.sub_form_id == 0:
                # Create New
                new_sub = Subscription(
                    name=self.sub_form_name,
                    amount=amount_val,
                    schedule_date=date_val,
                    type=TransactionType.EXPENSE,
                    category_id=cat_id,
                    budget_id=budget_id,
                    source_account_id=source_acc_id,
                    destination_account_id=dest_acc_id,
                )
                SubscriptionService.create(session, new_sub)
            else:
                # Update Existing
                SubscriptionService.update(
                    session,
                    self.sub_form_id,
                    name=self.sub_form_name,
                    amount=amount_val,
                    schedule_date=date_val,
                    category_id=cat_id,
                    budget_id=budget_id,
                    source_account_id=source_acc_id,
                    destination_account_id=dest_acc_id,
                )

        self.is_sub_dialog_open = False
        self.load_subscriptions()

    def pay_subscription(self, sub_id: int):
        """
        Marks the subscription as paid for this month:
        1. Creates a transaction.
        2. Bumps the next due date by 1 month.
        """
        with rx.session() as session:
            SubscriptionService.mark_as_paid(session, sub_id)
            rx.window_alert("Payment recorded! Next due date updated.")
        self.load_subscriptions()

    def cancel_subscription(self, sub_id: int):
        """Soft delete the subscription."""
        with rx.session() as session:
            SubscriptionService.cancel(session, sub_id)
        self.load_subscriptions()

    def toggle_sub_dialog(self):
        self.set_is_sub_dialog_open(not self.is_sub_dialog_open)
