from dateutil.relativedelta import relativedelta
from sqlmodel import func, select
from sqlmodel.orm.session import Session

from expense_tracker.core.transaction_service import TransactionService
from expense_tracker.models import Subscription, Transaction
from expense_tracker.util import current_datetime


class SubscriptionService:
    """
    Handles CRUD and 'Pay' logic for subscription.
    Does NOT impact balances directly; delegates to the TransactionService when paid.
    """

    @staticmethod
    def create(session: Session, subscription: Subscription) -> Subscription:
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        return subscription

    @staticmethod
    def get_all(session: Session, include_cancelled: bool = False):
        statement = select(Subscription)
        if include_cancelled:
            statement = statement.where(not Subscription.is_cancelled)
        statement = statement.order_by(Subscription.schedule_date)
        return session.exec(statement).all()

    @staticmethod
    def get_total_amount(session: Session):
        """
        Calculate the sum of all active subscriptiona amount.
        Return 0.0 if no active subscription exists.
        """
        statement = select(func.sum(Subscription.amount)).where(not Subscription.is_cancelled)
        result = session.exec(statement).first()
        return result if result else 0.0

    @staticmethod
    def get(session: Session, subscription_id: int):
        return session.get(Subscription, subscription_id)

    @staticmethod
    def update(session: Session, subscription_id: int, **kwargs):
        subscription = session.get(Subscription, subscription_id)
        if not subscription:
            raise ValueError(f"Subscription ID {subscription_id} not found.")
        for key, value in kwargs.items():
            if hasattr(subscription, key):
                setattr(subscription, key, value)
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        return subscription

    @staticmethod
    def cancel(session: Session, subscription_id: int):
        """
        Soft delete a subscription.
        """
        subscription = session.get(Subscription, subscription_id)
        if subscription:
            subscription.is_cancelled = True
            session.add(subscription)
            session.commit()

    @staticmethod
    def mark_as_paid(session: Session, subscription_id: int):
        """
        The Core Logic:
            1. Find the subscription.
            2. Create a REAL transaction from it (this updates Account balance & Budget).
            3. Update the Subscription's scheduled date to next month.
            4. Reset 'is_paid' to False for next cycle.
        """
        sub = session.get(Subscription, subscription_id)
        if not sub:
            raise ValueError(f"Subscription ID {subscription_id} not found.")
        new_txn = Transaction(
            name=f"Sub: {sub.name}",
            amount=sub.amount,
            type=sub.type,
            date=current_datetime(),
            created_at=current_datetime(),
            source_account_id=sub.source_account_id,
            # destination_account_id=sub.destination_account_id,
            category_id=sub.category_id,
            budget_id=sub.budget_id,
        )
        TransactionService.create(session, new_txn)
        sub.schedule_date = sub.schedule_date + relativedelta(months=1)
        sub.is_paid = False
        session.add(sub)
        session.commit()
        session.refresh(sub)
        return new_txn

    @staticmethod
    def activate(session: Session, sub_id: int):
        sub = SubscriptionService.get(session, sub_id)
        if not sub:
            raise ValueError(f"Subscription ID {sub_id} not found.")
        sub.is_cancelled = False
        session.add(sub)
        session.commit()
        session.refresh(sub)
        return sub

    @staticmethod
    def delete(session: Session, sub_id: int):
        sub = SubscriptionService.get(session, sub_id)
        if not sub:
            raise ValueError(f"Subscription ID {sub_id} not found.")
        session.delete(sub)
        session.commit()

    @staticmethod
    def count_active(session: Session):
        statement = select(func.count(Subscription.name)).where(not Subscription.is_cancelled)
        result = session.exec(statement).first()
        return result if result else 0
