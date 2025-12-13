from sqlmodel import select
from sqlmodel.orm.session import Session

from expense_tracker.core.transaction_service import TransactionService
from expense_tracker.models import Goal, Transaction, TransactionType
from expense_tracker.util.date_time import current_datetime


class GoalService:
    @staticmethod
    def create(session: Session, goal: Goal) -> Goal:
        session.add(goal)
        session.commit()
        session.refresh(goal)
        return goal

    @staticmethod
    def get_all(session: Session, include_cancelled: bool = False):
        statement = select(Goal)
        if include_cancelled:
            statement = statement.where(not Goal.is_cancelled)
        statement = statement.order_by(Goal.name)
        return session.exec(statement).all()

    @staticmethod
    def contribute(session: Session, id: int, amount: float, source_account_id: int):
        """
        Deduct money from an account and add it to the goal.
        This creates an EXPENSE transaction tagged with the goal name.
        """
        goal = GoalService.get(session, id)
        if not goal:
            raise ValueError(f"Goal ID {id} not found.")

        # 1. Update Goal Progress
        goal.saved_amount += amount
        if goal.saved_amount >= goal.target_amount:
            goal.is_completed = True

        # 2. Create Transaction (Money leaving the account)
        txn = Transaction(
            name=f"Contribution to: {goal.name}",
            amount=amount,
            type=TransactionType.EXPENSE,
            date=current_datetime(),
            source_account_id=source_account_id,
            category_id=None,  # Optionally link to a 'Savings' category if it exists
        )
        TransactionService.create(session, txn)

        session.add(goal)
        session.commit()
        session.refresh(goal)

    @staticmethod
    def cancel(session: Session, id: int, refund_account_id: int):
        """
        Cancel a goal and return the saved funds to an account.
        This creates an INCOME transaction.
        """
        goal = GoalService.get(session, id)
        if not goal:
            raise ValueError("Goal not found")

        refund_amount = goal.saved_amount

        if refund_amount > 0:
            # Create Refund Transaction (Money coming back)
            txn = Transaction(
                name=f"Refund from Goal: {goal.name}",
                amount=refund_amount,
                type=TransactionType.INCOME,
                date=current_datetime(),
                destination_account_id=refund_account_id,
            )
            TransactionService.create(session, txn)

        goal.is_cancelled = True
        session.add(goal)
        session.commit()

    @staticmethod
    def get(session: Session, id: int):
        return session.get(Goal, id)

    @staticmethod
    def activate(session: Session, id: int):
        goal = GoalService.get(session, id)
        if not goal:
            raise ValueError(f"Goal ID {id} not found.")
        goal.is_cancelled = False
        session.add(goal)
        session.commit()
        session.refresh(goal)
        return goal

    @staticmethod
    def delete(session: Session, id: int):
        goal = GoalService.get(session, id)
        if not goal:
            raise ValueError(f"Goal ID {id} not found.")
        session.delete(goal)
        session.commit()
