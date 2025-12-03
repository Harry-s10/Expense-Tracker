from sqlmodel import select
from sqlmodel.orm.session import Session

from expense_tracker.models import Budget, Transaction


class BudgetService:
    """
    Handles CRUD operations and business logic for Budget
    """

    @staticmethod
    def create(session: Session, budget: Budget) -> Budget:
        """
        Create a new budget.
        """
        session.add(budget)
        session.commit()
        session.refresh(budget)
        return budget

    @staticmethod
    def get_all(session: Session):
        """
        Get all budgets.
        """
        statement = select(Budget).order_by(Budget.name)
        return session.exec(statement).all()

    @staticmethod
    def get(session: Session, budget_id: int) -> Budget | None:
        return session.get(Budget, budget_id)

    @staticmethod
    def update(session: Session, budget_id: int, **kwargs) -> Budget:
        """
        Update budget fields dynamically.
        """
        budget = session.get(Budget, budget_id)
        if not budget:
            raise ValueError(f"Budget ID {budget_id} not found.")
        for key, value in kwargs.items():
            if hasattr(budget, key):
                setattr(budget, key, value)
        session.add(budget)
        session.commit()
        session.refresh(budget)
        return budget

    @staticmethod
    def delete(session: Session, budget_id: int, delete_linked_transaction: bool = False):
        """
        Delete a Budget.
        Args:
            delete_linked_transaction:
                True: Deletes all transactions tagged with this budget.
                False (Default): Keeps transactions but sets their budget to None.
        """
        budget = session.get(Budget, budget_id)
        if not budget:
            return
        statement = select(Transaction).where(Transaction.budget_id == budget_id)
        linked_txns = session.exec(statement).all()

        for txn in linked_txns:
            if delete_linked_transaction:
                session.delete(txn)
            else:
                txn.budget_id = None
                session.add(txn)
        session.delete(budget)
        session.commit()
