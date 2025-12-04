from sqlmodel import select
from sqlmodel.orm.session import Session

from expense_tracker.models import Category, Transaction


class CategoryService:
    """
    Handle CRUD operations and business logic for Category
    """

    @staticmethod
    def create(session: Session, category: Category) -> Category:
        """
        Create a new category.
        """
        session.add(category)
        session.commit()
        session.refresh(category)
        return category

    @staticmethod
    def get_all(session: Session):
        """
        Get all categories.
        """
        statement = select(Category).order_by(Category.name)
        return session.exec(statement).all()

    @staticmethod
    def get(session: Session, category_id: int) -> Category | None:
        return session.get(Category, category_id)

    @staticmethod
    def update(session: Session, category_id: int, **kwargs) -> Category:
        """
        Update category fields dynamically.
        """
        category = session.get(Category, category_id)
        if not category:
            raise ValueError(f"Category ID {category_id} not found.")
        for key, value in kwargs.items():
            if hasattr(category, key):
                setattr(category, key, value)
        session.add(category)
        session.commit()
        session.refresh(category)
        return category

    @staticmethod
    def delete(session: Session, category_id: int, delete_linked_transactions: bool = False):
        """
        Delete a Category.
        Args:
            delete_linked_transaction:
                True: Deletes all transaction tagged with this category.
                False (Default): Keeps transactions but sets their category.
        """
        category = session.get(Category, category_id)
        if not category:
            return
        statement = select(Transaction).where(Transaction.category_id == category_id)
        linked_txns = session.exec(statement).all()

        for txn in linked_txns:
            if delete_linked_transactions:
                session.delete(txn)
            else:
                txn.category_id = None
                session.add(txn)
        session.delete(category)
        session.commit()
