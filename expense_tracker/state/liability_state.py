from datetime import datetime

import reflex as rx
from dateutil.relativedelta import relativedelta

from expense_tracker.core import AccountService, LiabilityService
from expense_tracker.models import Account, DebtDirection, InterestPeriod, Liability, LiabilityType, LiabilityView
from expense_tracker.util.date_time import current_datetime


class LiabilityState(rx.State):
    """State for managing Liabilities."""

    liabilities: list[Liability] = []
    accounts: list[Account] = []

    # Summary Stats
    total_payable: float = 0.0
    total_receivable: float = 0.0

    # Dialog State
    is_dialog_open: bool = False
    is_pay_dialog_open: bool = False
    is_editing: bool = False
    editing_id: int = -1
    selected_liability: LiabilityView | None = None

    # Form Fields
    form_name: str = ""
    form_type: str = LiabilityType.DEBT.value
    form_amount: str = ""
    form_interest: str = "0.0"
    form_interest_period: str = InterestPeriod.MONTHLY.value
    form_start_date: str = current_datetime().strftime("%Y-%m-%d")
    form_end_date: str = ""
    form_direction: str = DebtDirection.PAYABLE.value
    form_amount_paid: str = "0.0"
    form_source_account_id: str = ""
    form_destination_account_id: str = ""

    # Payment Form
    pay_amount: str = ""
    pay_account_id: str = ""

    @rx.var
    def account_options(self) -> list[list[str]]:
        """
        Transforms the list of Account objects into a format suitable for manual mapping.
        Returns: [[Account Name, Account ID], ...]
        """
        return [[a.name, str(a.id)] for a in self.accounts]

    @rx.var
    def pay_account_label(self) -> str:
        """Dynamic label for the account dropdown in pay dialog."""
        if not self.selected_liability:
            return "Account"
        if self.selected_liability.direction == DebtDirection.PAYABLE.value:
            return "Pay From Account"
        return "Deposit To Account"

    def fetch_data(self):
        with rx.session() as session:
            raw_liabilities = LiabilityService.get_all(session)
            self.accounts = AccountService.get_all(session)
            self.total_payable, self.total_receivable = LiabilityService.get_summary(session)

            self.liabilities = []
            for l in raw_liabilities:
                # 1. Calculate Total Months
                months = 0
                if l.start_date and l.end_date:
                    diff = relativedelta(l.end_date, l.start_date)
                    months = diff.years * 12 + diff.months

                # 2. Calculate Compound Interest
                principal = l.amount
                rate = l.interest / 100
                time_years = months / 12 if months > 0 else 0

                n = 12 if l.interest_period == InterestPeriod.MONTHLY else 1

                if time_years > 0 and n > 0:
                    total_with_interest = principal * ((1 + (rate / n)) ** (n * time_years))
                else:
                    total_with_interest = principal

                # 3. Remaining
                remaining = max(0.0, total_with_interest - l.amount_prepaid - l.amount_paid)

                # 4. Monthly Payment
                monthly = total_with_interest / months if months > 0 else total_with_interest

                self.liabilities.append(
                    LiabilityView(
                        id=l.id,
                        name=l.name,
                        type=l.type.value,
                        amount=l.amount,
                        interest=l.interest,
                        interest_period=l.interest_period.value,
                        start_date=l.start_date,
                        end_date=l.end_date,
                        direction=l.direction.value,
                        amount_paid=l.amount_paid,
                        total_amount_with_interest=total_with_interest,
                        monthly_payment=monthly,
                        remaining_amount=remaining,
                        total_months=months,
                    )
                )

    def open_add_dialog(self):
        self.is_editing = False
        self.editing_id = -1
        self.form_name = ""
        self.form_type = LiabilityType.DEBT.value
        self.form_amount = ""
        self.form_interest = "0.0"
        self.form_interest_period = InterestPeriod.MONTHLY.value
        self.form_start_date = current_datetime().strftime("%Y-%m-%d")
        self.form_end_date = ""
        self.form_direction = DebtDirection.PAYABLE.value
        self.form_amount_paid = "0.0"
        self.form_source_account_id = ""
        self.form_destination_account_id = ""
        self.is_dialog_open = True

    def open_edit_dialog(self, l: LiabilityView):
        with rx.session() as session:
            raw_l = session.get(Liability, l.id)
            if raw_l:
                self.is_editing = True
                self.editing_id = raw_l.id
                self.form_name = raw_l.name
                self.form_type = raw_l.type.value
                self.form_amount = str(raw_l.amount)
                self.form_interest = str(raw_l.interest)
                self.form_interest_period = raw_l.interest_period.value
                self.form_start_date = raw_l.start_date.strftime("%Y-%m-%d") if raw_l.start_date else ""
                self.form_end_date = raw_l.end_date.strftime("%Y-%m-%d") if raw_l.end_date else ""
                self.form_direction = raw_l.direction.value
                self.form_amount_paid = str(raw_l.amount_paid)
                self.form_source_account_id = str(raw_l.source_account_id) if raw_l.source_account_id else ""
                self.form_destination_account_id = (
                    str(raw_l.destination_account_id) if raw_l.destination_account_id else ""
                )
                self.is_dialog_open = True

    def close_dialog(self):
        self.is_dialog_open = False

    def open_pay_dialog(self, l: LiabilityView):
        self.selected_liability = l
        # Suggest the monthly payment amount
        self.pay_amount = f"{l.monthly_payment:.2f}"
        self.pay_account_id = ""
        self.is_pay_dialog_open = True

    def close_pay_dialog(self):
        self.is_pay_dialog_open = False

    def submit_payment(self):
        if not self.selected_liability or not self.pay_account_id:
            return rx.toast.error("Please select an account.")
        try:
            amount = float(self.pay_amount)
        except ValueError:
            return rx.toast.error("Invalid amount.")

        with rx.session() as session:
            LiabilityService.pay_liability(session, self.selected_liability.id, amount, int(self.pay_account_id))

        self.close_pay_dialog()
        self.fetch_data()
        return rx.toast.success("Payment recorded successfully!")

    def save_liability(self):
        try:
            amount = float(self.form_amount) if self.form_amount else 0.0
            interest = float(self.form_interest) if self.form_interest else 0.0
            paid = float(self.form_amount_paid) if self.form_amount_paid else 0.0
            src_id = int(self.form_source_account_id) if self.form_source_account_id.isdigit() else None
            dst_id = int(self.form_destination_account_id) if self.form_destination_account_id.isdigit() else None
            start_dt = (
                datetime.strptime(self.form_start_date, "%Y-%m-%d") if self.form_start_date else current_datetime()
            )
            end_dt = datetime.strptime(self.form_end_date, "%Y-%m-%d") if self.form_end_date else None
        except ValueError:
            return rx.toast.error("Invalid input values.")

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

    def set_is_pay_dialog_open(self, value: bool):
        self.is_pay_dialog_open = value
        if not value:
            self.selected_liability = None
            # Suggest the monthly payment amount
            self.pay_amount = ""
            self.pay_account_id = ""
            self.is_pay_dialog_open = False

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
            self.form_start_date = current_datetime().strftime("%Y-%m-%d")
            self.form_end_date = ""
            self.form_direction = DebtDirection.PAYABLE.value
            self.form_amount_paid = "0.0"
            self.form_source_account_id = ""
            self.form_destination_account_id = ""

    def toggle_dialog(self):
        self.set_is_dialog_open(not self.is_dialog_open)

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

    def set_pay_amount(self, value: str):
        self.pay_amount = value

    def set_pay_account_id(self, value: str):
        self.pay_account_id = value
