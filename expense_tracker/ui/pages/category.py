import reflex as rx

from expense_tracker.models import Category
from expense_tracker.state import CategoryState
from expense_tracker.ui.components.form_dialog import form_dialog
from expense_tracker.ui.components.page_header import page_header
from expense_tracker.ui.components.primary_button import primary_button
from expense_tracker.ui.layout.layout import base_layout


def category_page() -> rx.Component:
    return base_layout(categories_content())


def category_dialog() -> rx.Component:
    """
    A modal dialog styled with Tailwind CSS.
    """
    return form_dialog(
        title="Category",
        description="Organize your expenses by grouping them into categories.",
        form_content=rx.vstack(
            rx.box(
                rx.text("Name", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                rx.input(
                    placeholder="e.g. Food, Rent, Transport",
                    value=CategoryState.form_cat_name,
                    on_change=CategoryState.set_cat_form_name,
                    class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors",
                ),
                class_name="w-full",
            ),
            rx.box(
                rx.text(
                    "Description (Optional)",
                    class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                ),
                rx.text_area(
                    placeholder="Brief description...",
                    value=CategoryState.form_cat_desc,
                    on_change=CategoryState.set_cat_form_desc,
                    class_name="w-full px-3 py-2 h-24 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors resize-none",
                ),
                class_name="w-full",
            ),
            spacing="4",
            class_name="w-full",
        ),
        save_handler=CategoryState.save_category,
        close_handler=CategoryState.toggle_cat_dialog,
        is_open=CategoryState.is_cat_dialog_open,
        set_is_open=CategoryState.set_is_cat_dialog_open,
        is_editing=CategoryState.form_cat_id != 0,
    )


def category_card(cat: Category) -> rx.Component:
    """
    A purely Tailwind styled card component.
    """
    return rx.box(
        rx.flex(
            # Icon Container
            rx.center(
                rx.icon("tag", size=20, class_name="text-teal-600 dark:text-teal-400"),
                class_name="w-12 h-12 rounded-full bg-teal-50 dark:bg-teal-900/20 flex-shrink-0",
            ),
            # Content
            rx.box(
                rx.text(cat.name, class_name="text-base font-semibold text-slate-900 dark:text-white leading-tight"),
                rx.text(cat.description, class_name="text-sm text-slate-500 dark:text-slate-400 mt-1 truncate"),
                class_name="ml-4 flex-1 min-w-0",
            ),
            # Actions (Edit/Delete)
            rx.flex(
                rx.icon_button(
                    rx.icon("pencil", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-full transition-colors",
                    on_click=lambda: CategoryState.open_edit_category_dialog(cat),
                ),
                rx.icon_button(
                    rx.icon("trash-2", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full transition-colors ml-1",
                    on_click=lambda: CategoryState.delete_category(cat.id),
                ),
                class_name="flex-shrink-0 ml-2",
            ),
            class_name="items-center",
        ),
        class_name="bg-white dark:bg-slate-800 p-4 rounded-xl border border-slate-200 dark:border-slate-700 shadow-sm hover:shadow-md hover:border-teal-200 dark:hover:border-teal-800 transition-all duration-200 group",
    )


def categories_content() -> rx.Component:
    return rx.box(
        # Page Header
        rx.flex(
            page_header("Categories", "Manage and organize your spending groups."),
            primary_button("Add Category", on_click=CategoryState.open_add_category_dialog),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        # Grid Layout
        rx.box(
            rx.foreach(CategoryState.categories, category_card),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
        ),
        # Empty CategoryState
        rx.cond(
            CategoryState.categories.length() == 0,
            rx.center(
                rx.vstack(
                    rx.box(
                        rx.icon("inbox", size=48, stroke_width=1.5),
                        class_name="p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mb-4",
                    ),
                    rx.text("No categories found", class_name="text-lg font-semibold text-slate-900 dark:text-white"),
                    rx.text(
                        "Get started by creating your first category above.",
                        class_name="text-sm text-slate-500 dark:text-slate-400 max-w-xs mx-auto",
                    ),
                    class_name="text-center",
                ),
                class_name="py-16 border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-900/50",
            ),
        ),
        # Render Dialog
        category_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=CategoryState.load_categories,
    )
