import reflex as rx
from sqlmodel import select

from expense_tracker.core import GoalService
from expense_tracker.models import Account, Goal


class GoalState(rx.State):
    """State for managing financial goals."""

    goals: list[Goal] = []
    accounts: list[Account] = []  # For dropdowns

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

    # Contribution Form
    contrib_amount: str = ""
    contrib_source_id: str = ""

    # Cancel Form
    cancel_dest_id: str = ""

    def fetch_data(self):
        with rx.session() as session:
            self.goals = GoalService.get_all(session)
            self.accounts = session.exec(select(Account)).all()

    # --- Add Goal ---
    def open_add_dialog(self):
        self.form_name = ""
        self.form_target = ""
        self.form_timeline = ""
        self.form_desc = ""
        self.form_auto_contribute = False
        self.is_add_dialog_open = True

    def close_add_dialog(self):
        self.is_add_dialog_open = False

    def save_goal(self):
        try:
            target = float(self.form_target)
            timeline = int(self.form_timeline)
        except ValueError:
            return rx.toast.error("Invalid numbers provided.")

        with rx.session() as session:
            new_goal = Goal(
                name=self.form_name,
                description=self.form_desc,
                target_amount=target,
                timeline_months=timeline,
                auto_contribute=self.form_auto_contribute,
            )
            GoalService.create(session, new_goal)

        self.is_add_dialog_open = False
        self.fetch_data()
        return rx.toast.success("Goal created successfully!")

    # --- Contribute ---
    def open_contribute_dialog(self, goal: Goal):
        self.selected_goal = goal
        # Suggest the monthly amount
        self.contrib_amount = f"{goal.expected_monthly_contribution:.2f}"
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
        self.fetch_data()
        return rx.toast.success(f"Contributed ${amount} to {self.selected_goal.name}!")

    # --- Cancel / Withdraw ---
    def open_cancel_dialog(self, goal: Goal):
        self.selected_goal = goal
        self.is_cancel_dialog_open = True

    def close_cancel_dialog(self):
        self.is_cancel_dialog_open = False

    def submit_cancel(self):
        # Only require destination account if there is money to refund
        if not self.selected_goal:
            return

        if self.selected_goal.saved_amount > 0 and not self.cancel_dest_id:
            return rx.toast.error("Please select an account to refund the money to.")

        with rx.session() as session:
            dest_id = int(self.cancel_dest_id) if self.cancel_dest_id else 0
            GoalService.cancel(session, self.selected_goal.id, dest_id)

        self.is_cancel_dialog_open = False
        self.fetch_data()
        return rx.toast.info("Goal cancelled and funds refunded.")
