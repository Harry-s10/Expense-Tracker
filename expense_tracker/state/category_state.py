import reflex as rx

from expense_tracker.core import CategoryService
from expense_tracker.models import Category


class CategoryState(rx.State):
    categories: list[Category] = []
    is_cat_dialog_open: bool = False

    form_cat_id: int = 0
    form_cat_name: str = ""
    form_cat_desc: str = ""

    def load_categories(self):
        """Load all categories"""
        with rx.session() as session:
            self.categories = CategoryService.get_all(session)

    def open_add_category_dialog(self):
        """Open dialog for a NEW category."""
        self.form_cat_id = 0
        self.form_cat_name = ""
        self.form_cat_desc = ""
        self.is_cat_dialog_open = True

    def open_edit_category_dialog(self, cat: Category):
        """Open dialog to EDIT an existing category."""
        self.form_cat_id = cat.id
        self.form_cat_name = cat.name
        self.form_cat_desc = cat.description or ""
        self.is_cat_dialog_open = True

    def save_category(self):
        """Save the category (Create or Update)."""
        if not self.form_cat_name:
            return rx.window_alert("Category name is required.")

        with rx.session() as session:
            if self.form_cat_id == 0:
                # Create New
                new_cat = Category(name=self.form_cat_name, description=self.form_cat_desc)
                CategoryService.create(session, new_cat)
            else:
                # Update Existing
                CategoryService.update(
                    session, self.form_cat_id, name=self.form_cat_name, description=self.form_cat_desc
                )

        self.is_cat_dialog_open = False
        self.load_categories()

    def set_is_cat_dialog_open(self, value: bool):
        """
        Explicitly define the setter so we can handle side effects.
        This runs when the dialog is opened OR closed (even by clicking outside).
        """
        self.is_cat_dialog_open = value

        # If closing, clear the form
        if not value:
            self.form_cat_name = ""
            self.form_cat_desc = ""
            self.form_cat_id = 0

    def toggle_cat_dialog(self):
        """Manual toggle button handler."""
        self.set_is_cat_dialog_open(not self.is_cat_dialog_open)

    def set_cat_form_name(self, value: str):
        self.form_cat_name = value

    def set_cat_form_desc(self, value: str):
        self.form_cat_desc = value

    def delete_category(self, cat_id: int):
        """Delete a category."""
        with rx.session() as session:
            # By default, we are NOT deleting linked transactions, just unlinking them
            CategoryService.delete(session, cat_id, False)
        self.load_categories()
