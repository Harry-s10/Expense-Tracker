import reflex as rx

from expense_tracker.models import TransactionType, TransactionView
from expense_tracker.state import TransactionState
from expense_tracker.ui.layout import base_layout


def transaction_page() -> rx.Component:
    return base_layout(transaction_context())


def transaction_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(TransactionState.is_editing, "Edit Transaction", "New Transaction"),
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-1",
            ),
            rx.dialog.description(
                "Record income, expenses, or transfers.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-6",
            ),
            rx.scroll_area(
                rx.vstack(
                    rx.box(
                        rx.text(
                            "Transaction Type",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach([t.value for t in TransactionType], lambda t: rx.select.item(t, value=t))
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=TransactionState.form_type,
                            on_change=TransactionState.set_form_type,
                        ),
                        class_name="w-full",
                    ),
                    rx.box(
                        rx.text(
                            "Description",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.input(
                            placeholder="e.g. Grocery Run, Salary",
                            value=TransactionState.form_name,
                            on_change=TransactionState.set_form_name,
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                        ),
                        class_name="w-full",
                    ),
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Amount ($)",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.input(
                                placeholder="0.00",
                                value=TransactionState.form_amount,
                                on_change=TransactionState.set_form_amount,
                                type="number",
                                class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "Date", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                            ),
                            rx.input(
                                type="date",
                                value=TransactionState.form_date,
                                on_change=TransactionState.set_form_date,
                                class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    # Accounts Section
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Source Account",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    placeholder="Select Source",
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            TransactionState.accounts,
                                            lambda a: rx.select.item(a.name, value=a.id.to_string()),
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=TransactionState.form_source_account_id,
                                on_change=TransactionState.set_form_source_account_id,
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "Destination Account",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    placeholder="Select Destination",
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            TransactionState.accounts,
                                            lambda a: rx.select.item(a.name, value=a.id.to_string()),
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=TransactionState.form_destination_account_id,
                                on_change=TransactionState.set_form_destination_account_id,
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    # Classification Section
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Category",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    placeholder="Select Category",
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            TransactionState.categories,
                                            lambda c: rx.select.item(c.name, value=c.id.to_string()),
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=TransactionState.form_category_id,
                                on_change=TransactionState.set_form_category_id,
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "Budget", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    placeholder="Select Budget",
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            TransactionState.budgets,
                                            lambda b: rx.select.item(b.name, value=b.id.to_string()),
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=TransactionState.form_budget_id,
                                on_change=TransactionState.set_form_budget_id,
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    spacing="4",
                    class_name="w-full",
                ),
                class_name="max-h-[70vh] pr-4",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button(
                        "Cancel",
                        type="button",
                        on_click=TransactionState.close_dialog,
                        class_name="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-600 dark:hover:bg-slate-700 transition-colors",
                    ),
                ),
                rx.button(
                    "Save Transaction",
                    on_click=TransactionState.save_transaction,
                    class_name="ml-3 px-4 py-2 text-sm font-medium text-white bg-teal-600 rounded-lg hover:bg-teal-700 shadow-sm transition-all",
                ),
                justify="end",
                class_name="mt-8 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-lg w-full border border-slate-100 dark:border-slate-800",
        ),
        open=TransactionState.is_dialog_open,
        on_open_change=TransactionState.set_is_dialog_open,
    )


def transaction_table_row(txn: TransactionView) -> rx.Component:
    """
    Renders a single row in the transaction table with conditional Debit/Credit columns.
    """
    return rx.table.row(
        # Name & Date
        rx.table.cell(
            rx.flex(
                rx.center(
                    rx.icon(
                        rx.cond(txn.type == TransactionType.EXPENSE.value, "arrow-up-right", "arrow-down-left"),
                        size=18,
                        class_name=rx.cond(txn.type == TransactionType.EXPENSE.value, "text-red-500", "text-green-500"),
                    ),
                    class_name=rx.cond(
                        txn.type == TransactionType.EXPENSE.value,
                        "w-8 h-8 rounded-full bg-red-50 dark:bg-red-900/20 mr-3",
                        "w-8 h-8 rounded-full bg-green-50 dark:bg-green-900/20 mr-3",
                    ),
                ),
                rx.box(
                    rx.text(txn.name, class_name="font-medium text-slate-900 dark:text-white"),
                    rx.text(txn.date, class_name="text-xs text-slate-500 dark:text-slate-400"),
                    class_name="flex flex-col justify-center",
                ),
                class_name="flex items-center",
            ),
            class_name="py-3 pl-4 pr-3 text-left",
        ),
        # Category
        rx.table.cell(
            rx.badge(txn.category_name, variant="soft", radius="full", color_scheme="gray", class_name="text-xs"),
            class_name="px-3 py-3",
        ),
        # Budget
        rx.table.cell(
            rx.text(txn.budget_name, class_name="text-slate-600 dark:text-slate-300 text-sm"), class_name="px-3 py-3"
        ),
        # Source Account
        rx.table.cell(
            rx.text(txn.source_account_name, class_name="text-slate-600 dark:text-slate-300 text-sm"),
            class_name="px-3 py-3",
        ),
        # Destination Account
        rx.table.cell(
            rx.text(txn.destination_account_name, class_name="text-slate-600 dark:text-slate-300 text-sm"),
            class_name="px-3 py-3",
        ),
        # Debit Amount (For Expenses)
        rx.table.cell(
            rx.cond(
                txn.type == TransactionType.EXPENSE.value,
                rx.text(f"${txn.amount:,.2f}", class_name="font-semibold text-red-600 dark:text-red-400"),
                rx.text("-", class_name="text-slate-300 dark:text-slate-600"),
            ),
            class_name="px-3 py-3 text-right",
        ),
        # Credit Amount (For Income/Transfer)
        rx.table.cell(
            rx.cond(
                txn.type != TransactionType.EXPENSE.value,
                rx.text(f"${txn.amount:,.2f}", class_name="font-semibold text-green-600 dark:text-green-400"),
                rx.text("-", class_name="text-slate-300 dark:text-slate-600"),
            ),
            class_name="px-3 py-3 text-right",
        ),
        # Actions
        rx.table.cell(
            rx.flex(
                rx.icon_button(
                    rx.icon("pencil", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-full transition-colors",
                    on_click=lambda: TransactionState.open_edit_dialog(txn),
                ),
                rx.icon_button(
                    rx.icon("trash-2", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full transition-colors ml-1",
                    on_click=lambda: TransactionState.delete_transaction(txn.id),
                ),
                class_name="flex justify-end",
            ),
            class_name="py-3 pl-3 pr-4 text-right",
        ),
        class_name="border-b border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors",
    )


def transactions_table_section():
    return rx.box(
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.table.column_header_cell(
                        "Description",
                        class_name="py-3 pl-4 pr-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Category",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Budget",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Source Acc",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Dest Acc",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Debit",
                        class_name="px-3 py-3 text-right text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Credit",
                        class_name="px-3 py-3 text-right text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Actions",
                        class_name="py-3 pl-3 pr-4 text-right text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    class_name="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-200 dark:border-slate-700",
                ),
            ),
            rx.table.body(rx.foreach(TransactionState.transactions, transaction_table_row)),
            class_name="w-full text-sm",
        ),
        rx.cond(
            TransactionState.transactions.length() == 0,
            rx.center(
                rx.vstack(
                    rx.icon("receipt", size=40, class_name="text-slate-300 dark:text-slate-600 mb-2"),
                    rx.text("No transactions yet.", class_name="text-slate-500 dark:text-slate-400"),
                    class_name="py-12",
                )
            ),
        ),
        class_name="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 overflow-hidden shadow-sm",
    )


def transaction_context() -> rx.Component:
    return rx.box(
        # Header
        rx.flex(
            rx.box(
                rx.heading(
                    "Transactions", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"
                ),
                rx.text(
                    "Track every penny going in and out.", class_name="text-sm text-slate-500 dark:text-slate-400 mt-1"
                ),
            ),
            rx.button(
                rx.icon("plus", size=18, class_name="mr-2"),
                "Add Transaction",
                on_click=TransactionState.open_add_dialog,
                class_name="inline-flex items-center px-4 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg shadow-sm transition-all hover:shadow-md active:scale-95",
            ),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        # Main Table
        transactions_table_section(),
        # Modal
        transaction_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=TransactionState.fetch_data,
    )
