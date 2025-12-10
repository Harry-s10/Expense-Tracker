import reflex as rx

from expense_tracker.models import Account, AccountType
from expense_tracker.state import AccountState
from expense_tracker.ui.layout import base_layout
from expense_tracker.ui.stat_card import stat_card


def account_page() -> rx.Component:
    return base_layout(account_context())


def get_account_icon(type_name: str):
    """Returns an icon based on account type."""
    return rx.match(
        type_name,
        (AccountType.CASH, "wallet"),
        (AccountType.CREDIT, "credit-card"),
        (AccountType.BANK, "landmark"),
        "banknote",  # Default (Checking/Savings)
    )


def account_dialog() -> rx.Component:
    ACCOUNT_TYPE = [account.value for account in AccountType]
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(AccountState.is_editing, "Edit Account", "Add New Account"),
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-1",
            ),
            rx.dialog.description(
                "Track a new bank account, wallet, or investment source.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-6",
            ),
            rx.vstack(
                rx.box(
                    rx.text(
                        "Account Name", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                    ),
                    rx.input(
                        placeholder="e.g. Chase Sapphire, Petty Cash",
                        value=AccountState.form_name,
                        on_change=AccountState.set_form_name,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                    ),
                    class_name="w-full",
                ),
                rx.grid(
                    rx.box(
                        rx.text(
                            "Account Type",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(rx.foreach(ACCOUNT_TYPE, lambda t: rx.select.item(t, value=t))),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=AccountState.form_type,
                            on_change=AccountState.set_form_type,
                        ),
                    ),
                    rx.box(
                        rx.text(
                            "Current Balance ($)",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.input(
                            placeholder="0.00",
                            value=AccountState.form_balance,
                            on_change=AccountState.set_form_balance,
                            type="number",
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                        ),
                    ),
                    columns="2",
                    spacing="4",
                    class_name="w-full",
                ),
                # Checkboxes
                rx.flex(
                    rx.checkbox(
                        checked=AccountState.form_include_net_worth,
                        on_change=AccountState.set_form_include_net_worth,
                        class_name="mr-2",
                        color_scheme="teal",
                    ),
                    rx.text(
                        "Include in Net Worth", class_name="text-sm font-medium text-slate-700 dark:text-slate-300"
                    ),
                    class_name="items-center mt-2 w-full px-1",
                ),
                rx.flex(
                    rx.checkbox(
                        checked=AccountState.form_is_primary,
                        on_change=AccountState.set_form_is_primary,
                        class_name="mr-2",
                        color_scheme="teal",
                    ),
                    rx.text(
                        "Mark as Primary Account", class_name="text-sm font-medium text-slate-700 dark:text-slate-300"
                    ),
                    class_name="items-center w-full px-1",
                ),
                spacing="4",
                class_name="w-full",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button(
                        "Cancel",
                        type="button",
                        on_click=AccountState.close_dialog,
                        class_name="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-600 dark:hover:bg-slate-700 transition-colors",
                    ),
                ),
                rx.button(
                    "Save Account",
                    on_click=AccountState.save_account,
                    class_name="ml-3 px-4 py-2 text-sm font-medium text-white bg-teal-600 rounded-lg hover:bg-teal-700 shadow-sm transition-all",
                ),
                justify="end",
                class_name="mt-8 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-md w-full border border-slate-100 dark:border-slate-800",
        ),
        open=AccountState.is_dialog_open,
        on_open_change=AccountState.set_is_dialog_open,
    )


def account_table_row(account: Account) -> rx.Component:
    """
    Render a row.
    Calculates monthly change using the helper method in state.
    """
    monthly_val = AccountState.monthly_activity[account.id]

    return rx.table.row(
        rx.table.cell(
            rx.flex(
                rx.center(
                    rx.icon(get_account_icon(account.type), size=18, class_name="text-teal-600 dark:text-teal-400"),
                    class_name="w-8 h-8 rounded-full bg-teal-50 dark:bg-teal-900/20 mr-3",
                ),
                rx.box(
                    rx.flex(
                        rx.text(account.name, class_name="font-medium text-slate-900 dark:text-white"),
                        rx.cond(
                            account.is_primary,
                            rx.badge(
                                "Primary",
                                variant="solid",
                                color_scheme="teal",
                                size="1",
                                class_name="ml-2 py-0.5 px-1.5 text-[10px] uppercase rounded-full",
                            ),
                        ),
                        align="center",
                    ),
                    class_name="flex flex-col justify-center",
                ),
                class_name="flex items-center",
            ),
            class_name="py-3 pl-4 pr-3 text-left",
        ),
        rx.table.cell(
            rx.badge(
                account.type, variant="soft", radius="full", color_scheme="gray", class_name="text-xs font-medium"
            ),
            class_name="px-3 py-3",
        ),
        # New Column: Current Month Activity
        rx.table.cell(
            rx.cond(
                monthly_val > 0,
                rx.text(f"+${monthly_val:,.2f}", class_name="font-semibold text-green-600 dark:text-green-400 text-xs"),
                rx.cond(
                    monthly_val < 0,
                    rx.text(
                        f"-${abs(monthly_val):,.2f}", class_name="font-semibold text-red-600 dark:text-red-400 text-xs"
                    ),
                    rx.text("-", class_name="text-slate-400 text-xs"),
                ),
            ),
            class_name="px-3 py-3",
        ),
        rx.table.cell(
            rx.flex(
                rx.text(f"${account.balance:,.2f}", class_name="font-semibold text-slate-700 dark:text-slate-200"),
                rx.cond(
                    ~account.include_in_net_worth,
                    rx.tooltip(
                        rx.icon("eye-off", size=14, class_name="ml-2 text-slate-400"), content="Excluded from Net Worth"
                    ),
                ),
                align="center",
            ),
            class_name="px-3 py-3",
        ),
        rx.table.cell(
            rx.flex(
                rx.icon_button(
                    rx.icon("pencil", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-full transition-colors",
                    on_click=lambda: AccountState.open_edit_dialog(account),
                ),
                rx.icon_button(
                    rx.icon("trash-2", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full transition-colors ml-1",
                    on_click=lambda: AccountState.delete_account(account.id),
                ),
                class_name="flex justify-end",
            ),
            class_name="py-3 pl-3 pr-4 text-right",
        ),
        class_name="border-b border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors",
    )


def accounts_table_section():
    return rx.box(
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.table.column_header_cell(
                        "Account Name",
                        class_name="py-3 pl-4 pr-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Type",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    # New Header
                    rx.table.column_header_cell(
                        "This Month",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Current Balance",
                        class_name="px-3 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    rx.table.column_header_cell(
                        "Actions",
                        class_name="py-3 pl-3 pr-4 text-right text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider",
                    ),
                    class_name="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-200 dark:border-slate-700",
                ),
            ),
            rx.table.body(rx.foreach(AccountState.accounts, account_table_row)),
            class_name="w-full text-sm",
        ),
        rx.cond(
            AccountState.accounts.length() == 0,
            rx.center(
                rx.vstack(
                    rx.icon("landmark", size=40, class_name="text-slate-300 dark:text-slate-600 mb-2"),
                    rx.text("No accounts added yet.", class_name="text-slate-500 dark:text-slate-400"),
                    class_name="py-12",
                )
            ),
        ),
        class_name="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 overflow-hidden shadow-sm",
    )


def account_context():
    return rx.box(
        # Header
        rx.flex(
            rx.box(
                rx.heading(
                    "Account Management", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"
                ),
                rx.text(
                    "View and manage your funding sources.",
                    class_name="text-sm text-slate-500 dark:text-slate-400 mt-1",
                ),
            ),
            rx.button(
                rx.icon("plus", size=18, class_name="mr-2"),
                "Add Account",
                on_click=AccountState.open_add_dialog,
                class_name="inline-flex items-center px-4 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg shadow-sm transition-all hover:shadow-md active:scale-95",
            ),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        # Stats Cards
        rx.grid(
            stat_card(
                "Total Liquidity", f"${AccountState.total_balance:,.2f}", "Sum of all accounts", "wallet", "teal"
            ),
            stat_card("Net Worth", f"${AccountState.net_worth:,.2f}", "Assets - Liabilities", "trending-up", "blue"),
            stat_card("Total Accounts", f"{AccountState.accounts.length()}", "Active Sources", "landmark", "purple"),
            columns="1 md:3",
            gap="6",
            class_name="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8",
        ),
        # Main Table Area
        accounts_table_section(),
        # Modals
        account_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=AccountState.load,
    )
