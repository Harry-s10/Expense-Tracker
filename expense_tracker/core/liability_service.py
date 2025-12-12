from sqlmodel import select
from sqlmodel.orm.session import Session

from expense_tracker.core.transaction_service import TransactionService
from expense_tracker.models import DebtDirection, Liability, Transaction, TransactionType
from expense_tracker.util import current_datetime


class LiabilityService:
    @staticmethod
    def create(session: Session, liability: Liability) -> Liability:
        session.add(liability)
        session.commit()
        session.refresh(liability)
        return liability

    @staticmethod
    def get_all(session: Session) -> list[Liability]:
        return session.exec(select(Liability).order_by(Liability.start_date.desc())).all()

    @staticmethod
    def update(session: Session, liability_id: int, **kwargs) -> Liability:
        liability = session.get(Liability, liability_id)
        if not liability:
            raise ValueError(f"Liability {liability_id} not found")

        for key, value in kwargs.items():
            if hasattr(liability, key):
                setattr(liability, key, value)

        session.add(liability)
        session.commit()
        session.refresh(liability)
        return liability

    @staticmethod
    def delete(session: Session, liability_id: int):
        liability = session.get(Liability, liability_id)
        if liability:
            session.delete(liability)
            session.commit()

    @staticmethod
    def get_summary(session: Session):
        """Returns total Payable (Owed) and Receivable (Owned) amounts."""
        liabilities = session.exec(select(Liability)).all()

        # We calculate purely based on remaining amount logic defined in the model
        total_payable = sum(l.remaining_amount for l in liabilities if l.direction == DebtDirection.PAYABLE)
        total_receivable = sum(l.remaining_amount for l in liabilities if l.direction == DebtDirection.RECEIVABLE)

        return total_payable, total_receivable

    @staticmethod
    def pay_liability(session: Session, liability_id: int, amount: float, payment_account_id: int):
        """
        Record a payment towards a liability.

        Logic:
        - If PAYABLE (I owe):
            - Money leaves 'payment_account_id' (Source).
            - If liability has a 'destination_account_id' set, money goes there -> TRANSFER.
            - Else -> EXPENSE.

        - If RECEIVABLE (Owed to me):
            - Money enters 'payment_account_id' (Destination).
            - If liability has a 'source_account_id' set, money comes from there -> TRANSFER.
            - Else -> INCOME.
        """
        liability = session.get(Liability, liability_id)
        if not liability:
            raise ValueError("Liability not found")

        txn_name = f"Payment: {liability.name}"
        txn_type = TransactionType.EXPENSE  # Default
        src_id = None
        dst_id = None

        if liability.direction == DebtDirection.PAYABLE:
            # Paying off a debt
            src_id = payment_account_id
            dst_id = liability.destination_account_id  # Optional account linked to liability

            txn_type = TransactionType.TRANSFER if src_id and dst_id else TransactionType.EXPENSE

        else:
            # Receiving money owed to me
            src_id = liability.source_account_id  # Optional account linked to liability
            dst_id = payment_account_id

        txn_type = TransactionType.TRANSFER if src_id and dst_id else TransactionType.INCOME

        txn = Transaction(
            name=txn_name,
            amount=amount,
            type=txn_type,
            date=current_datetime(),
            source_account_id=src_id,
            destination_account_id=dst_id,
        )
        TransactionService.create(session, txn)

        # Update Liability amount paid
        liability.amount_paid += amount
        session.add(liability)
        session.commit()
        session.refresh(liability)
        return liability
