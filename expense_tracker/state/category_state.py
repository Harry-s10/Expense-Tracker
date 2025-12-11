import reflex as rx

from expense_tracker.core import CategoryService
from expense_tracker.models import Category


class CategoryState(rx.State):
    """
    State for managing Categories.
    """

    categories: list[Category] = []
    is_cat_dialog_open: bool = False

    # Form Fields
    form_cat_id: int = 0
    form_cat_name: str = ""
    form_cat_desc: str = ""

    def load_categories(self):
        """Load all categories."""
        with rx.session() as session:
            self.categories = CategoryService.get_all(session)

    def set_is_cat_dialog_open(self, value: bool):
        self.is_cat_dialog_open = value
        if not value:
            self.form_cat_name = ""
            self.form_cat_desc = ""
            self.form_cat_id = 0

    def open_add_category_dialog(self):
        self.form_cat_id = 0
        self.form_cat_name = ""
        self.form_cat_desc = ""
        self.is_cat_dialog_open = True

    def open_edit_category_dialog(self, cat: Category):
        self.form_cat_id = cat.id
        self.form_cat_name = cat.name
        self.form_cat_desc = cat.description or ""
        self.is_cat_dialog_open = True

    def save_category(self):
        if not self.form_cat_name:
            return rx.window_alert("Category name is required.")

        with rx.session() as session:
            if self.form_cat_id == 0:
                new_cat = Category(name=self.form_cat_name, description=self.form_cat_desc)
                CategoryService.create(session, new_cat)
            else:
                CategoryService.update(
                    session, self.form_cat_id, name=self.form_cat_name, description=self.form_cat_desc
                )

        self.is_cat_dialog_open = False
        self.load_categories()

    def delete_category(self, cat_id: int):
        with rx.session() as session:
            CategoryService.delete(session, cat_id, delete_linked_transactions=False)
        self.load_categories()

    def toggle_cat_dialog(self):
        self.set_is_cat_dialog_open(not self.is_cat_dialog_open)

    def set_cat_form_name(self, value: str):
        self.form_cat_name = value

    def set_cat_form_desc(self, value: str):
        self.form_cat_desc = value
