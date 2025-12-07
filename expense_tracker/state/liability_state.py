from datetime import datetime

import reflex as rx
from sqlmodel import select

from expense_tracker.core import LiabilityService
from expense_tracker.models import Account, DebtDirection, InterestPeriod, Liability, LiabilityType


class LiabilityState(rx.State):
    """State for managing Liabilities."""

    liabilities: list[Liability] = []
    accounts: list[Account] = []

    # Summary Stats
    total_payable: float = 0.0
    total_receivable: float = 0.0

    # Modal State
    is_dialog_open: bool = False
    is_editing: bool = False
    editing_id: int = -1

    # Form Fields
    form_name: str = ""
    form_type: str = LiabilityType.DEBT.value
    form_amount: str = ""
    form_interest: str = "0.0"
    form_interest_period: str = InterestPeriod.MONTHLY.value
    form_start_date: str = datetime.now().strftime("%Y-%m-%d")
    form_end_date: str = ""
    form_direction: str = DebtDirection.PAYABLE.value

    # Tracking payments (simplified for add/edit, usually updated via transactions)
    form_amount_paid: str = "0.0"

    # Links
    form_source_account_id: str = ""
    form_destination_account_id: str = ""

    @rx.var
    def account_options(self) -> list[list[str]]:
        """
        Transforms the list of Account objects into a format suitable for manual mapping.
        Returns: [[Account Name, Account ID], ...]
        """
        return [[a.name, str(a.id)] for a in self.accounts]

    def fetch_data(self):
        with rx.session() as session:
            self.liabilities = LiabilityService.get_all(session)
            self.accounts = session.exec(select(Account)).all()
            self.total_payable, self.total_receivable = LiabilityService.get_summary(session)

    def open_add_dialog(self):
        self.is_editing = False
        self.editing_id = -1
        self.form_name = ""
        self.form_type = LiabilityType.DEBT.value
        self.form_amount = ""
        self.form_interest = "0.0"
        self.form_interest_period = InterestPeriod.MONTHLY.value
        self.form_start_date = datetime.now().strftime("%Y-%m-%d")
        self.form_end_date = ""
        self.form_direction = DebtDirection.PAYABLE.value
        self.form_amount_paid = "0.0"
        self.form_source_account_id = ""
        self.form_destination_account_id = ""
        self.is_dialog_open = True

    def open_edit_dialog(self, liability: Liability):
        self.is_editing = True
        self.editing_id = liability.id
        self.form_name = liability.name
        self.form_type = liability.type.value
        self.form_amount = str(liability.amount)
        self.form_interest = str(liability.interest)
        self.form_interest_period = liability.interest_period.value
        self.form_start_date = liability.start_date.strftime("%Y-%m-%d") if liability.start_date else ""
        self.form_end_date = liability.end_date.strftime("%Y-%m-%d") if liability.end_date else ""
        self.form_direction = liability.direction.value
        self.form_amount_paid = str(liability.amount_paid)

        self.form_source_account_id = str(liability.source_account_id) if liability.source_account_id else ""
        self.form_destination_account_id = (
            str(liability.destination_account_id) if liability.destination_account_id else ""
        )

        self.is_dialog_open = True

    def close_dialog(self):
        self.is_dialog_open = False

    def save_liability(self):
        try:
            amount = float(self.form_amount) if self.form_amount else 0.0
            interest = float(self.form_interest) if self.form_interest else 0.0
            paid = float(self.form_amount_paid) if self.form_amount_paid else 0.0

            src_id = int(self.form_source_account_id) if self.form_source_account_id.isdigit() else None
            dst_id = int(self.form_destination_account_id) if self.form_destination_account_id.isdigit() else None

            start_dt = datetime.strptime(self.form_start_date, "%Y-%m-%d") if self.form_start_date else datetime.now()
            end_dt = datetime.strptime(self.form_end_date, "%Y-%m-%d") if self.form_end_date else None

        except ValueError:
            return  # Handle error

        with rx.session() as session:
            if self.is_editing:
                LiabilityService.update(
                    session,
                    self.editing_id,
                    name=self.form_name,
                    type=self.form_type,
                    amount=amount,
                    interest=interest,
                    interest_period=self.form_interest_period,
                    start_date=start_dt,
                    end_date=end_dt,
                    direction=self.form_direction,
                    amount_paid=paid,
                    source_account_id=src_id,
                    destination_account_id=dst_id,
                )
            else:
                new_liability = Liability(
                    name=self.form_name,
                    type=self.form_type,
                    amount=amount,
                    interest=interest,
                    interest_period=self.form_interest_period,
                    start_date=start_dt,
                    end_date=end_dt,
                    direction=self.form_direction,
                    amount_paid=paid,
                    source_account_id=src_id,
                    destination_account_id=dst_id,
                )
                LiabilityService.create(session, new_liability)

        self.close_dialog()
        self.fetch_data()

    def delete_liability(self, lid: int):
        with rx.session() as session:
            LiabilityService.delete(session, lid)
        self.fetch_data()

    def set_form_type(self, value: str):
        self.form_type = value

    def set_form_name(self, value: str):
        self.form_name = value

    def set_form_direction(self, value: str):
        self.form_direction = value

    def set_form_amount(self, value: str):
        self.form_amount = value

    def set_form_interest(self, value: str):
        self.form_interest = value

    def set_form_interest_period(self, value: str):
        self.form_interest_period = value

    def set_form_amount_paid(self, value: str):
        self.form_amount_paid = value

    def set_form_start_date(self, value: str):
        self.form_start_date = value

    def set_form_end_date(self, value: str):
        self.form_end_date = value

    def set_form_source_account_id(self, value: str):
        self.form_source_account_id = value

    def set_form_destination_account_id(self, value: str):
        self.form_destination_account_id = value

    def set_is_dialog_open(self, value: bool):
        self.is_dialog_open = value
        if not value:
            self.is_editing = False
            self.editing_id = -1
            self.form_name = ""
            self.form_type = LiabilityType.DEBT.value
            self.form_amount = ""
            self.form_interest = "0.0"
            self.form_interest_period = InterestPeriod.MONTHLY.value
            self.form_start_date = datetime.now().strftime("%Y-%m-%d")
            self.form_end_date = ""
            self.form_direction = DebtDirection.PAYABLE.value
            self.form_amount_paid = "0.0"
            self.form_source_account_id = ""
            self.form_destination_account_id = ""
