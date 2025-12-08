from sqlmodel import select
from sqlmodel.orm.session import Session

from expense_tracker.models import DebtDirection, Liability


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
