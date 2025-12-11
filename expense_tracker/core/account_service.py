from sqlmodel import func, or_, select
from sqlmodel.orm.session import Session

from expense_tracker.models import Account, Transaction


class AccountService:
    """
    Handles CRUD operations and business logic for Accounts
    """

    @staticmethod
    def create(session: Session, account: Account) -> Account:
        """
        Create a new account
        If this account is marked, it automatically unsets the previous primary.
        """
        if account.is_primary:
            AccountService._unset_current_primary(session)
        session.add(account)
        session.commit()
        session.refresh(account)
        return account

    @staticmethod
    def get_all(session: Session, include_inactive: bool = False):
        """
        Get all accounts. By default, hides inactive/deleted ones.
        """
        statement = select(Account)
        if not include_inactive:
            statement = statement.where(Account.is_active)
        statement = statement.order_by(Account.is_primary.desc(), Account.name)
        return session.exec(statement).all()

    @staticmethod
    def get(session: Session, account_id: int) -> Account | None:
        return session.get(Account, account_id)

    @staticmethod
    def update(session: Session, account_id: int, **kwargs) -> Account:
        """
        Update account fields dynamically.
        Usage: AccountService.update(session, 1, balance=500.0, is_primary=True)
        """
        account = session.get(Account, account_id)
        if not account:
            raise ValueError(f"Account ID {account_id} not found.")
        if kwargs.get("is_primary") and not account.is_primary:
            AccountService._unset_current_primary(session)
        for key, value in kwargs.items():
            if hasattr(account, key):
                setattr(account, key, value)
        session.add(account)
        session.commit()
        session.refresh(account)
        return account

    @staticmethod
    def delete(session: Session, account_id: int, delete_linked_transaction: bool = False) -> None:
        """
        Hard delete an account.
        """
        account = session.get(Account, account_id)
        if not account:
            return
        if delete_linked_transaction:
            statement = select(Transaction).where(
                or_(Transaction.source_account_id == account_id, Transaction.destination_account_id == account_id)
            )
            transactions = session.exec(statement).all()
            for txn in transactions:
                session.delete(txn)
        else:
            statement_source = select(Transaction).where(Transaction.source_account_id == account_id)
            statement_destination = select(Transaction).where(Transaction.destination_account_id == account_id)
            source_txn = session.exec(statement_source).all()
            destination_txn = session.exec(statement_destination).all()
            for txn in source_txn:
                txn.source_account_id = None
                session.add(txn)
            for txn in destination_txn:
                txn.destination_account_id = None
                session.add(txn)
        session.delete(account)
        session.commit()

    @staticmethod
    def toggle_active(session: Session, account_id: int):
        """
        Soft delete/undelete an account.
        """
        account = session.get(Account, account_id)
        if account:
            account.is_active = not account.is_active
            session.add(account)
            session.commit()
            session.refresh(account)
        return account

    @staticmethod
    def get_net_worth(session: Session) -> float:
        """
        Calculate total net worth based on active accounts included in calculation.
        """
        statement = select(func.sum(Account.balance)).where(Account.is_active & Account.include_in_net_worth)
        result = session.exec(statement).first()
        return result if result else 0.0

    @staticmethod
    def _unset_current_primary(session: Session):
        """
        Helper to find the current primary account and set it to False.
        This must be called BEFORE setting a new primary to avoid Unique Constraint errors.
        """
        statement = select(Account).where(Account.is_primary)
        current_primary = session.exec(statement).first()
        if current_primary:
            current_primary.is_primary = False
            session.add(current_primary)

    @staticmethod
    def get_filter(session: Session, include_net_worth: bool):
        statement = select(Account)
        if include_net_worth:
            statement = statement.where(Account.include_in_net_worth)
        else:
            statement = statement.where(not Account.include_in_net_worth)
        return session.exec(statement).all()
