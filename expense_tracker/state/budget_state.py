import reflex as rx

from expense_tracker.core import BudgetService
from expense_tracker.models import Budget


class BudgetState(rx.State):
    """
    State for managing Budgets.
    """

    budgets: list[Budget] = []
    is_budget_dialog_open: bool = False

    # Form Fields
    budget_form_id: int = 0
    budget_form_name: str = ""
    budget_form_limit: str = ""
    budget_form_period: str = "Monthly"

    def load_budgets(self):
        with rx.session() as session:
            self.budgets = BudgetService.get_all(session)

    def set_is_budget_dialog_open(self, value: bool):
        self.is_budget_dialog_open = value
        if not value:
            self.budget_form_id = 0
            self.budget_form_name = ""
            self.budget_form_limit = ""
            self.budget_form_period = "Monthly"

    def open_add_budget_dialog(self):
        self.budget_form_id = 0
        self.budget_form_name = ""
        self.budget_form_limit = ""
        self.budget_form_period = "Monthly"
        self.is_budget_dialog_open = True

    def open_edit_budget_dialog(self, budget: Budget):
        self.budget_form_id = budget.id
        self.budget_form_name = budget.name
        self.budget_form_limit = str(budget.limit)
        self.budget_form_period = budget.period
        self.is_budget_dialog_open = True

    def save_budget(self):
        if not self.budget_form_name:
            return rx.window_alert("Category is required.")
        if not self.budget_form_limit:
            return rx.window_alert("Limit amount is required.")

        try:
            limit_val = float(self.budget_form_limit)
        except ValueError:
            return rx.window_alert("Limit must be a valid number.")

        with rx.session() as session:
            if self.budget_form_id == 0:
                # Create New
                new_budget = Budget(name=self.budget_form_name, limit=limit_val, period=self.budget_form_period)
                try:
                    BudgetService.create(session, new_budget)
                except ValueError as e:
                    return rx.window_alert(str(e))
            else:
                # Update Existing
                BudgetService.update(
                    session,
                    self.budget_form_id,
                    name=self.budget_form_name,
                    limit=limit_val,
                    period=self.budget_form_period,
                )

        self.is_budget_dialog_open = False
        self.load_budgets()

    def delete_budget(self, budget_id: int):
        with rx.session() as session:
            BudgetService.delete(session, budget_id)
        self.load_budgets()

    def toggle_budget_dialog(self):
        self.set_is_budget_dialog_open(not self.is_budget_dialog_open)

    def set_budget_form_name(self, value: str):
        self.budget_form_name = value

    def set_budget_form_limit(self, value: str):
        self.budget_form_limit = value

    def set_budget_form_period(self, value: str):
        self.budget_form_period = value
