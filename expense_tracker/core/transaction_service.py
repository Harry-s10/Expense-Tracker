from datetime import datetime

from sqlmodel import or_, select
from sqlmodel.orm.session import Session

from expense_tracker.models import Account, Budget, Transaction, TransactionType


class TransactionService:
    """
    Handles CRUD operations and business logic for transaction.
    """

    @staticmethod
    def create(session: Session, transaction: Transaction) -> Transaction:
        """
        Create a transaction and update linked account balances AND budget usage automatically.
        """
        session.add(transaction)
        TransactionService._apply_balance_change(session, transaction, reverse=False)
        TransactionService._apply_budget_change(session, transaction, reverse=False)
        session.commit()
        session.refresh(transaction)
        return transaction

    @staticmethod
    def get_all(
        session: Session,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        category_id: int | None = None,
        account_id: int | None = None,
        limit: int = 100,
        offset: int = 0,
    ):
        """
        Get transactions with optional filters.
        """
        statement = select(Transaction).order_by(Transaction.date.desc())

        if start_date:
            statement = statement.where(Transaction.date >= start_date)
        if end_date:
            statement = statement.where(Transaction.date <= end_date)
        if category_id:
            statement = statement.where(Transaction.category_id == category_id)
        if account_id:
            statement = statement.where(
                or_(Transaction.source_account_id == account_id, Transaction.destination_account_id == account_id)
            )
        return session.exec(statement.offset(offset).limit(limit)).all()

    @staticmethod
    def get(session: Session, t_id: int):
        return session.get(Transaction, t_id)

    @staticmethod
    def update(session: Session, transaction_id: int, **kwargs) -> Transaction:
        """
        Update a transaction.
        Revert old impacts -> applies updates -> applies new impacts
        """
        transaction = session.get(Transaction, transaction_id)
        if not transaction:
            raise ValueError(f"Transaction ID {transaction_id} not found.")
        TransactionService._apply_balance_change(session, transaction, reverse=True)
        TransactionService._apply_budget_change(session, transaction, reverse=True)
        for key, value in kwargs.items():
            if hasattr(transaction, key):
                setattr(transaction, key, value)
        TransactionService._apply_balance_change(session, transaction, reverse=False)
        TransactionService._apply_budget_change(session, transaction, reverse=False)
        session.add(transaction)
        session.commit()
        session.refresh(transaction)
        return transaction

    @staticmethod
    def delete(session: Session, transaction_id: int):
        """
        Delete a transaction nd revert its impact.
        """
        transaction = session.get(Transaction, transaction_id)
        if not transaction:
            return
        TransactionService._apply_balance_change(session, transaction, reverse=True)
        TransactionService._apply_budget_change(session, transaction, reverse=True)
        session.delete(transaction)
        session.commit()

    @staticmethod
    def _apply_balance_change(session: Session, transaction: Transaction, reverse: bool = False):
        """
        Updates account balances based on the transaction type.
        """
        factor = -1 if reverse else 1

        def update_account(amount_delta: float, account_id: int | None = None):
            if account_id is not None:
                account = session.get(Account, account_id)
                if account:
                    account.balance += amount_delta
                    session.add(account)

        match transaction.type:
            case TransactionType.EXPENSE:
                update_account(-transaction.amount * factor, transaction.source_account_id)
            case TransactionType.INCOME:
                update_account(transaction.amount * factor, transaction.destination_account_id)
            case TransactionType.TRANSFER:
                update_account(-transaction.amount * factor, transaction.source_account_id)
                update_account(transaction.amount * factor, transaction.destination_account_id)

    @staticmethod
    def _apply_budget_change(session: Session, transaction: Transaction, reverse: bool = False):
        """
        Updates budget 'spent' amount if the transaction is linked to a budget.
        """
        if not transaction.budget_id:
            return
        budget = session.get(Budget, transaction.budget_id)
        if not budget:
            return
        factor = -1 if reverse else 1
        match transaction.type:
            case TransactionType.EXPENSE:
                budget.spent += transaction.amount * factor
            case TransactionType.INCOME:
                budget.spent -= transaction.amount * factor
        session.add(budget)

    @staticmethod
    def recent_transactions(session: Session, start: datetime, end: datetime):
        statement = select(Transaction).where(Transaction.date >= start, Transaction.date <= end)
        return session.exec(statement).all()
