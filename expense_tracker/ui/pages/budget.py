import reflex as rx

from expense_tracker.models import Budget
from expense_tracker.state import BudgetState
from expense_tracker.state.settings_state import SettingsState
from expense_tracker.ui.components.form_dialog import form_dialog
from expense_tracker.ui.components.page_header import page_header
from expense_tracker.ui.components.primary_button import primary_button
from expense_tracker.ui.layout.layout import base_layout


def budget_page() -> rx.Component:
    return base_layout(budget_content())


def budget_dialog() -> rx.Component:
    return form_dialog(
        title="Budget",
        description="Set spending limits to stay on track.",
        form_content=rx.vstack(
            rx.box(
                rx.text("Budget Name", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                # Text Input (Decoupled from Categories as requested)
                rx.input(
                    placeholder="e.g. Groceries, Travel, Monthly Expenses",
                    value=BudgetState.budget_form_name,
                    on_change=BudgetState.set_budget_form_name,
                    class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors",
                ),
                class_name="w-full",
            ),
            rx.box(
                rx.text(
                    f"Limit Amount ({SettingsState.currency})",
                    class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                ),
                rx.input(
                    placeholder="e.g. 500.00",
                    value=BudgetState.budget_form_limit,
                    on_change=BudgetState.set_budget_form_limit,
                    type="number",
                    class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors",
                ),
                class_name="w-full",
            ),
            rx.box(
                rx.text("Period", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                rx.select(
                    ["Monthly", "Weekly", "Yearly"],
                    value=BudgetState.budget_form_period,
                    on_change=BudgetState.set_budget_form_period,
                    class_name="w-full bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none p-2",
                ),
                class_name="w-full",
            ),
            spacing="4",
            class_name="w-full",
        ),
        save_handler=BudgetState.save_budget,
        close_handler=BudgetState.toggle_budget_dialog,
        is_open=BudgetState.is_budget_dialog_open,
        set_is_open=BudgetState.set_is_budget_dialog_open,
        is_editing=BudgetState.budget_form_id != 0,
    )


def budget_card(budget: Budget) -> rx.Component:
    """
    Displays a budget item with a visual progress bar.
    """
    # Calculate percentage safely
    pct = (budget.spent / budget.limit) * 100

    # Determine color based on usage
    progress_color = rx.cond(pct > 100, "bg-red-500", rx.cond(pct > 80, "bg-amber-500", "bg-teal-500"))

    text_color = rx.cond(
        pct > 100,
        "text-red-600 dark:text-red-400",
        rx.cond(pct > 80, "text-amber-600 dark:text-amber-400", "text-teal-600 dark:text-teal-400"),
    )

    return rx.box(
        rx.flex(
            # Header Row
            rx.flex(
                rx.box(
                    rx.text(budget.name, class_name="text-lg font-bold text-slate-900 dark:text-white"),
                    rx.text(
                        f"{budget.period} Limit",
                        class_name="text-xs text-slate-500 dark:text-slate-400 uppercase tracking-wide",
                    ),
                ),
                rx.spacer(),
                rx.flex(
                    rx.icon_button(
                        rx.icon("pencil", size=16),
                        variant="ghost",
                        class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-full transition-colors",
                        on_click=lambda: BudgetState.open_edit_budget_dialog(budget),
                    ),
                    rx.icon_button(
                        rx.icon("trash-2", size=16),
                        variant="ghost",
                        class_name="h-8 w-8 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full transition-colors ml-1",
                        on_click=lambda: BudgetState.delete_budget(budget.id),
                    ),
                ),
                class_name="w-full items-start mb-4",
            ),
            # Stats Row
            rx.flex(
                rx.box(
                    rx.text("Spent", class_name="text-xs text-slate-500 dark:text-slate-400 mb-0.5"),
                    rx.text(f"{SettingsState.currency}{budget.spent}", class_name=f"text-xl font-bold {text_color}"),
                ),
                rx.spacer(),
                rx.box(
                    rx.text("Limit", class_name="text-xs text-slate-500 dark:text-slate-400 mb-0.5 text-right"),
                    rx.text(
                        f"{SettingsState.currency}{budget.limit}",
                        class_name="text-xl font-bold text-slate-700 dark:text-slate-200",
                    ),
                ),
                class_name="w-full items-end mb-3",
            ),
            # Progress Bar Container
            rx.box(
                # The Background Bar
                rx.box(
                    # The Fill Bar
                    rx.box(
                        class_name=f"h-2.5 rounded-full transition-all duration-500 {progress_color}",
                        style={"width": f"{rx.cond(pct > 100, 100, pct)}%"},
                    ),
                    class_name="w-full h-2.5 bg-slate-100 dark:bg-slate-700 rounded-full overflow-hidden",
                ),
                # Percentage Text
                rx.flex(
                    rx.text(f"{pct:.1f}% Used", class_name=f"text-xs font-medium mt-1.5 {text_color}"),
                    rx.spacer(),
                    rx.text(
                        f"{SettingsState.currency}{budget.limit - budget.spent:.2f} left",
                        class_name="text-xs text-slate-400 mt-1.5",
                    ),
                    class_name="w-full",
                ),
                class_name="w-full",
            ),
            direction="column",
            class_name="w-full",
        ),
        class_name="bg-white dark:bg-slate-800 p-5 rounded-xl border border-slate-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-all duration-200",
    )


def budget_content() -> rx.Component:
    return rx.box(
        # Page Header
        rx.flex(
            page_header("Budgets", "Track your spending against limits."),
            primary_button("Set New Budget", on_click=BudgetState.open_add_budget_dialog),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        # Grid Layout
        rx.box(
            rx.foreach(BudgetState.budgets, budget_card),
            class_name="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6",
        ),
        # Empty State
        rx.cond(
            BudgetState.budgets.length() == 0,
            rx.center(
                rx.vstack(
                    rx.box(
                        rx.icon("piggy-bank", size=48, stroke_width=1.5),
                        class_name="p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mb-4",
                    ),
                    rx.text("No active budgets", class_name="text-lg font-semibold text-slate-900 dark:text-white"),
                    rx.text(
                        "Set a limit for a category to start tracking.",
                        class_name="text-sm text-slate-500 dark:text-slate-400 max-w-xs mx-auto",
                    ),
                    class_name="text-center",
                ),
                class_name="py-16 border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-900/50",
            ),
        ),
        # Render Dialog
        budget_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        # Only load budgets, no need for categories anymore
        on_mount=BudgetState.load_budgets,
    )
