import reflex as rx

from expense_tracker.core import AccountService, BudgetService, CategoryService, GoalService
from expense_tracker.models import Account, Budget, Category, Goal


class GoalState(rx.State):
    """
    State management for Goals
    """

    goals: list[Goal] = []
    accounts: list[Account] = []
    categories: list[Category] = []
    budgets: list[Budget] = []

    # Dialog_state
    is_add_dialog_open: bool = False
    is_contribute_dialog_open: bool = False
    is_cancel_dialog_open: bool = False

    # Add Form fields
    form_id: int = 0
    form_name: str = ""
    form_desc: str = ""
    form_target_amount: str = ""
    form_category_id: str = ""
    form_budget_id: str = ""
    form_auto_contribute: bool = False

    # Contribute form fields
    contribute_amount: str = ""
    contribute_source_account_id: str = ""

    # Cancel form fields
    refund_destination_account_id: str = ""

    # Selected goal
    selected_goal: Goal | None = None

    def fetch(self):
        with rx.session() as session:
            self.goals = GoalService.get_all(session)
            self.accounts = AccountService.get_all(session)
            self.categories = CategoryService.get_all(session)
            self.budgets = BudgetService.get_all(session)

    def open_add_dialog(self):
        self.form_id = 0
        self.form_name = ""
        self.form_desc = ""
        self.form_target_amount = ""
        self.form_category_id = ""
        self.form_budget_id = ""
        self.form_auto_contribute = False
        self.is_add_dialog_open = True

    def toggle_add_dialog(self):
        self.set_is_add_dialog_open(not self.is_add_dialog_open)

    def open_contribute_dialog(self, goal: Goal):
        self.selected_goal = goal
        # Calculations
        remaining_amount = goal.target_amount - goal.saved_amount
        value = 0.0 if remaining_amount <= 0 else remaining_amount
        self.contribute_amount = f"{value:,.2f}"
        self.contribute_source_account_id = ""
        self.toggle_contribute_dialog()

    def toggle_contribute_dialog(self):
        self.set_is_contribute_dialog_open(not self.is_contribute_dialog_open)

    def open_cancel_dialog(self, goal: Goal):
        self.selected_goal = goal
        self.refund_destination_account_id = ""
        self.toggle_cancel_dialog()

    def toggle_cancel_dialog(self):
        self.set_is_cancel_dialog_open(not self.is_cancel_dialog_open)

    def save(self):
        # Pre-checks
        if not self.form_name:
            return rx.window_alert("Name is required.")
        if not self.form_target_amount:
            return rx.window_alert("Target amount is required.")
        # Parsing
        try:
            amount = float(self.form_target_amount)
        except ValueError:
            return rx.window_alert("Invalid value provided.")

        category_id = int(self.form_category_id) if self.form_category_id else None
        budget_id = int(self.form_budget_id) if self.form_budget_id else None

        with rx.session() as session:
            new_goal = Goal(
                name=self.form_name,
                description=self.form_desc,
                target_amount=amount,
                category_id=category_id,
                budget_id=budget_id,
            )
            GoalService.create(session, new_goal)
        self.toggle_add_dialog()
        self.fetch()

    def contribute(self):
        if not self.selected_goal:
            return rx.window_alert("Invalid action.")
        id = self.selected_goal.id
        try:
            amount = float(self.contribute_amount)
            account_id = int(self.contribute_source_account_id)
        except ValueError:
            return rx.toast.error("Invalid values provided.")
        with rx.session() as session:
            GoalService.contribute(session, id, amount, account_id)
        self.toggle_contribute_dialog()
        self.fetch()

    def cancel(self):
        if not self.selected_goal:
            return rx.window_alert("Invalid action.")
        id = self.selected_goal.id
        try:
            refund_account_id = int(self.refund_destination_account_id)
        except ValueError:
            return rx.toast.error("Invalid refund account details.")
        with rx.session() as session:
            GoalService.cancel(session, id, refund_account_id)
        self.toggle_cancel_dialog()
        self.fetch()

    def delete(self, id: int):
        with rx.session() as session:
            GoalService.delete(session, id)
        self.fetch()

    def activate(self, id: int):
        with rx.session() as session:
            GoalService.activate(session, id)
        self.fetch()

    def set_is_add_dialog_open(self, value: bool):
        self.is_add_dialog_open = value
        if not value:
            # Reset form on close
            self.form_id = 0
            self.form_name = ""
            self.form_desc = ""
            self.form_target_amount = ""
            # self.form_timeline = ""
            self.form_category_id = ""
            self.form_budget_id = ""
            self.form_auto_contribute = False

    def set_is_contribute_dialog_open(self, value: bool):
        self.is_contribute_dialog_open = value
        if not value:
            self.contribute_amount = ""
            self.contribute_source_account_id = ""

    def set_is_cancel_dialog_open(self, value: bool):
        self.is_cancel_dialog_open = value
        if not value:
            self.refund_destination_account_id = ""

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_desc(self, value: str):
        self.form_desc = value

    def set_form_target_amount(self, value: str):
        self.form_target_amount = value

    def set_form_category_id(self, value: str):
        self.form_category_id = value

    def set_form_budget_id(self, value: str):
        self.form_budget_id = value

    def set_form_auto_contribute(self, value: bool):
        self.form_auto_contribute = value

    def set_contribute_amount(self, value: str):
        self.contribute_amount = value

    def set_contribute_source_account_id(self, value: str):
        self.contribute_source_account_id = value

    def set_refund_destination_account_id(self, value: str):
        self.refund_destination_account_id = value
