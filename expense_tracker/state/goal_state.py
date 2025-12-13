from datetime import datetime

import reflex as rx

from expense_tracker.core import AccountService, BudgetService, CategoryService, GoalService
from expense_tracker.models import Account, Budget, Category, Goal
from expense_tracker.util.date_time import current_datetime


class GoalState(rx.State):
    """State for managing financial goals."""

    goals: list[Goal] = []
    accounts: list[Account] = []
    categories: list[Category] = []
    budgets: list[Budget] = []

    # Dialog States
    is_add_dialog_open: bool = False
    is_contribute_dialog_open: bool = False
    is_cancel_dialog_open: bool = False

    selected_goal: Goal | None = None

    # Add Form
    form_name: str = ""
    form_target: str = ""
    form_timeline: str = ""
    form_desc: str = ""
    form_auto_contribute: bool = False
    form_category_id: str = ""
    form_budget_id: str = ""
    form_start_date: str = current_datetime().strftime("%Y-%m-%d")

    # Contribution Form
    contrib_amount: str = ""
    contrib_source_id: str = ""

    # Cancel Form
    cancel_dest_id: str = ""

    def load(self):
        """Fetches all data required for the Goals page."""
        with rx.session() as session:
            # Re-fetch goals to ensure list is up-to-date
            self.goals = GoalService.get_all(session)

            # Fetch options for dropdowns
            self.accounts = AccountService.get_all(session)
            self.budgets = BudgetService.get_all(session)
            self.categories = CategoryService.get_all(session)

    # --- Add Goal ---
    def open_add_dialog(self):
        self.form_name = ""
        self.form_target = ""
        self.form_timeline = ""
        self.form_desc = ""
        self.form_auto_contribute = False
        self.form_category_id = ""
        self.form_budget_id = ""
        self.form_start_date = current_datetime().strftime("%Y-%m-%d")
        self.is_add_dialog_open = True

    def close_add_dialog(self):
        self.is_add_dialog_open = False

    def save_goal(self):
        try:
            target = float(self.form_target)
            timeline = int(self.form_timeline)
            start_date: datetime = (
                datetime.strptime(self.form_start_date, "%Y-%m-%d") if self.form_start_date else current_datetime()
            )
        except ValueError:
            return rx.toast.error("Invalid numbers provided.")

        # Helper to handle empty dropdowns
        def get_id(val: str):
            return int(val) if val and val.isdigit() else None

        with rx.session() as session:
            new_goal = Goal(
                name=self.form_name,
                description=self.form_desc,
                target_amount=target,
                timeline_months=timeline,
                auto_contribute=self.form_auto_contribute,
                category_id=get_id(self.form_category_id),
                budget_id=get_id(self.form_budget_id),
                start_date=start_date,
            )
            GoalService.create(session, new_goal)

        self.is_add_dialog_open = False
        # CRITICAL: Re-fetch data to show the new goal immediately
        self.load()
        return rx.toast.success("Goal created successfully!")

    # --- Contribute ---
    def open_contribute_dialog(self, goal: Goal):
        self.selected_goal = goal

        # Calculate expected contribution logic manually here for the state
        # (Since @property isn't serialized, we do it in Python when opening dialog)
        remaining = goal.target_amount - goal.saved_amount
        months = goal.timeline_months
        val = 0.0 if remaining <= 0 else remaining / months if months > 0 else remaining

        self.contrib_amount = f"{val:.2f}"
        self.is_contribute_dialog_open = True

    def close_contribute_dialog(self):
        self.is_contribute_dialog_open = False

    def submit_contribution(self):
        if not self.selected_goal or not self.contrib_source_id:
            return rx.toast.error("Please select a source account.")

        try:
            amount = float(self.contrib_amount)
        except ValueError:
            return rx.toast.error("Invalid amount.")

        with rx.session() as session:
            GoalService.contribute(session, self.selected_goal.id, amount, int(self.contrib_source_id))

        self.is_contribute_dialog_open = False
        self.load()
        return rx.toast.success(f"Contributed ${amount} to {self.selected_goal.name}!")

    def activate(self, id: int):
        with rx.session() as session:
            GoalService.activate(session, id)
        self.load()

    def delete(self, id: int):
        with rx.session() as session:
            GoalService.delete(session, id)
        self.load()

    # --- Cancel / Withdraw ---
    def open_cancel_dialog(self, goal: Goal):
        self.selected_goal = goal
        self.is_cancel_dialog_open = True

    def close_cancel_dialog(self):
        self.is_cancel_dialog_open = False

    def submit_cancel(self):
        # Only require destination account if there is money to refund
        if not self.selected_goal:
            return rx.toast.error("Goal is not selected")

        if self.selected_goal.saved_amount > 0 and not self.cancel_dest_id:
            return rx.toast.error("Please select an account to refund the money to.")

        with rx.session() as session:
            dest_id = int(self.cancel_dest_id) if self.cancel_dest_id else 0
            GoalService.cancel(session, self.selected_goal.id, dest_id)

        self.is_cancel_dialog_open = False
        self.load()
        return rx.toast.info("Goal cancelled and funds refunded.")

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_target(self, value: str):
        self.form_target = value

    def set_form_timeline(self, value: str):
        self.form_timeline = value

    def set_form_desc(self, value: str):
        self.form_desc = value

    def set_form_category_id(self, value: str):
        self.form_category_id = value

    def set_form_budget_id(self, value: str):
        self.form_budget_id = value

    def set_form_start_date(self, value: str):
        self.form_start_date = value

    def set_form_auto_contribute(self, value: bool):
        self.form_auto_contribute = value

    def set_contrib_amount(self, value: str):
        self.contrib_amount = value

    def set_contrib_source_id(self, value: str):
        self.contrib_source_id = value

    def set_is_add_dialog_open(self, value: bool):
        self.is_add_dialog_open = value

    def set_is_contribute_dialog_open(self, value: bool):
        self.is_contribute_dialog_open = value

    def set_cancel_dest_id(self, value: str):
        self.cancel_dest_id = value

    def set_is_cancel_dialog_open(self, value: bool):
        self.is_cancel_dialog_open = value
