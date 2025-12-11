import reflex as rx

from expense_tracker.models import DebtDirection, InterestPeriod, Liability, LiabilityType
from expense_tracker.state import LiabilityState
from expense_tracker.state.settings_state import SettingsState
from expense_tracker.ui.components import empty_component
from expense_tracker.ui.components.form_dialog import form_dialog
from expense_tracker.ui.components.page_header import page_header
from expense_tracker.ui.components.primary_button import primary_button
from expense_tracker.ui.layout.layout import base_layout
from expense_tracker.ui.layout.stat_card import stat_card


def liability_page() -> rx.Component:
    return base_layout(liability_context())


def direction_badge(direction: str):
    return rx.cond(
        direction == DebtDirection.PAYABLE.value,
        rx.badge(
            "I Owe",
            color_scheme="red",
            variant="soft",
            radius="full",
            class_name="px-2",
        ),
        rx.badge(
            "I'm Owed",
            color_scheme="green",
            variant="soft",
            radius="full",
            class_name="px-2",
        ),
    )


def liability_card(l: Liability):
    """
    Displays liability details using the standardized card style.
    """
    return rx.box(
        rx.flex(
            rx.center(
                rx.icon("landmark", size=24, class_name="text-teal-600 dark:text-teal-400"),
                class_name="w-12 h-12 rounded-full bg-teal-50 dark:bg-teal-900/20 shrink-0",
            ),
            rx.box(
                rx.text(l.name, class_name="text-base font-bold text-slate-900 dark:text-white"),
                rx.text(l.type, class_name="text-sm font-medium text-slate-500 dark:text-slate-400"),
                class_name="ml-4 flex-1",
            ),
            rx.spacer(),
            direction_badge(l.direction),
            class_name="flex w-full items-center mb-6",
        ),
        # Financial Details Grid
        rx.grid(
            rx.box(
                rx.text("Principal", class_name="text-xs font-medium text-slate-500 dark:text-slate-400"),
                rx.text(f"${l.amount:,.2f}", class_name="text-sm font-bold text-slate-700 dark:text-slate-200"),
            ),
            rx.box(
                rx.text("Interest", class_name="text-xs font-medium text-slate-500 dark:text-slate-400"),
                rx.text(
                    f"{l.interest}% {l.interest_period}",
                    class_name="text-sm font-bold text-slate-700 dark:text-slate-200",
                ),
            ),
            rx.box(
                rx.text("Total Value", class_name="text-xs font-medium text-slate-500 dark:text-slate-400"),
                rx.text(
                    f"${l.total_amount_with_interest:,.2f}",
                    class_name="text-sm font-bold text-indigo-600 dark:text-indigo-400",
                ),
            ),
            rx.box(
                rx.text("Est. Monthly", class_name="text-xs font-medium text-slate-500 dark:text-slate-400"),
                rx.text(
                    f"${l.monthly_payment:,.2f}", class_name="text-sm font-bold text-orange-600 dark:text-orange-400"
                ),
            ),
            columns="2",
            gap="4",
            class_name="mb-6 bg-slate-50 dark:bg-slate-900/50 p-4 rounded-lg border border-slate-100 dark:border-slate-800",
        ),
        # Progress / Remaining
        rx.box(
            rx.flex(
                rx.text("Remaining Balance", class_name="text-sm font-medium text-slate-600 dark:text-slate-300"),
                rx.spacer(),
                rx.text(f"${l.remaining_amount:,.2f}", class_name="text-lg font-bold text-slate-900 dark:text-white"),
                class_name="mb-2 items-end",
            ),
            rx.box(
                rx.box(
                    class_name="bg-indigo-600 dark:bg-indigo-500 h-2 rounded-full transition-all duration-500",
                    style={
                        "width": rx.cond(
                            l.total_amount_with_interest > 0,
                            (l.amount_paid / l.total_amount_with_interest * 100).to_string() + "%",
                            "0%",
                        )
                    },
                ),
                class_name="w-full bg-slate-200 dark:bg-slate-700 rounded-full h-2 mb-2 overflow-hidden",
            ),
            rx.grid(
                rx.cond(
                    l.end_date,
                    rx.text(
                        f"Ends: {l.end_date.to(str).split(' ')[0]}",
                        class_name="text-xs text-slate-500 dark:text-slate-400 mr-2",
                    ),
                ),
                rx.text(
                    f"Paid: ${l.amount_paid:,.2f}", class_name="text-xs text-slate-500 dark:text-slate-400 text-right"
                ),
                class_name="grid grid-cols-2 w-full",
            ),
            class_name="mb-6",
        ),
        # Footer Actions
        rx.flex(
            rx.button(
                "Mark Paid",
                icon="check",
                variant="solid",
                class_name="bg-teal-600 hover:bg-teal-700 text-white mr-2",
                on_click=lambda: LiabilityState.open_pay_dialog(l),
            ),
            rx.spacer(),
            rx.flex(
                rx.icon_button(
                    rx.icon("pencil", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-full",
                    on_click=lambda: LiabilityState.open_edit_dialog(l),
                ),
                rx.icon_button(
                    rx.icon("trash-2", size=16),
                    variant="ghost",
                    class_name="h-8 w-8 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full ml-1",
                    on_click=lambda: LiabilityState.delete_liability(l.id),
                ),
            ),
            class_name="items-center pt-4 border-t border-slate-100 dark:border-slate-800",
        ),
        class_name="bg-white dark:bg-slate-800 p-5 rounded-xl border border-slate-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-all duration-200",
    )


def pay_dialog():
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Record Payment", class_name="text-xl font-bold text-slate-900 dark:text-white mb-4"),
            rx.vstack(
                rx.box(
                    rx.text(
                        "Amount ($)", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                    ),
                    rx.input(
                        value=LiabilityState.pay_amount,
                        on_change=LiabilityState.set_pay_amount,
                        type="number",
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                    ),
                    class_name="w-full",
                ),
                rx.box(
                    rx.text(
                        LiabilityState.pay_account_label,
                        class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Account",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    LiabilityState.account_options,
                                    lambda account: rx.select.item(account[0], value=account[1]),
                                )
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=LiabilityState.pay_account_id,
                        on_change=LiabilityState.set_pay_account_id,
                    ),
                    class_name="w-full",
                ),
                spacing="4",
                class_name="w-full",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button("Cancel", variant="soft", color_scheme="gray", on_click=LiabilityState.close_pay_dialog)
                ),
                rx.button(
                    "Confirm Payment",
                    on_click=LiabilityState.submit_payment,
                    class_name="bg-teal-600 text-white hover:bg-teal-700 ml-2",
                ),
                justify="end",
                class_name="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-sm w-full border border-slate-100 dark:border-slate-800",
        ),
        open=LiabilityState.is_pay_dialog_open,
        on_open_change=LiabilityState.set_is_pay_dialog_open,
    )


def liability_dialog():
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(LiabilityState.is_editing, "Edit Liability", "New Liability"),
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-1",
            ),
            rx.dialog.description(
                "Track loans, debts, or receivables.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-6",
            ),
            rx.scroll_area(
                rx.vstack(
                    rx.box(
                        rx.text("Name", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                        rx.input(
                            placeholder="e.g. Home Loan",
                            value=LiabilityState.form_name,
                            on_change=LiabilityState.set_form_name,
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                        ),
                        class_name="w-full",
                    ),
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Type", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg"
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            [t.value for t in LiabilityType], lambda t: rx.select.item(t, value=t)
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=LiabilityState.form_type,
                                on_change=LiabilityState.set_form_type,
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "Direction",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg"
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            [d.value for d in DebtDirection], lambda d: rx.select.item(d, value=d)
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=LiabilityState.form_direction,
                                on_change=LiabilityState.set_form_direction,
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    rx.text(
                        "Financial Details",
                        class_name="text-xs font-bold uppercase text-slate-400 mt-2 mb-1 tracking-wider",
                    ),
                    rx.box(
                        rx.text(
                            "Principal Amount ($)",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.input(
                            value=LiabilityState.form_amount,
                            on_change=LiabilityState.set_form_amount,
                            type="number",
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                        ),
                        class_name="w-full",
                    ),
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Interest Rate (%)",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.input(
                                value=LiabilityState.form_interest,
                                on_change=LiabilityState.set_form_interest,
                                type="number",
                                class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "Period", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                            ),
                            rx.select.root(
                                rx.select.trigger(
                                    class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg"
                                ),
                                rx.select.content(
                                    rx.select.group(
                                        rx.foreach(
                                            [p.value for p in InterestPeriod], lambda p: rx.select.item(p, value=p)
                                        )
                                    ),
                                    class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                                ),
                                value=LiabilityState.form_interest_period,
                                on_change=LiabilityState.set_form_interest_period,
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    rx.box(
                        rx.text(
                            "Amount Paid So Far ($)",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.input(
                            value=LiabilityState.form_amount_paid,
                            on_change=LiabilityState.set_form_amount_paid,
                            type="number",
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                        ),
                        class_name="w-full",
                    ),
                    rx.text(
                        "Timeline", class_name="text-xs font-bold uppercase text-slate-400 mt-2 mb-1 tracking-wider"
                    ),
                    rx.grid(
                        rx.box(
                            rx.text(
                                "Start Date",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.input(
                                type="date",
                                value=LiabilityState.form_start_date,
                                on_change=LiabilityState.set_form_start_date,
                                class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                        ),
                        rx.box(
                            rx.text(
                                "End Date",
                                class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                            ),
                            rx.input(
                                type="date",
                                value=LiabilityState.form_end_date,
                                on_change=LiabilityState.set_form_end_date,
                                class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                        ),
                        columns="2",
                        spacing="4",
                        class_name="w-full",
                    ),
                    rx.text(
                        "Linked Accounts",
                        class_name="text-xs font-bold uppercase text-slate-400 mt-2 mb-1 tracking-wider",
                    ),
                    rx.box(
                        rx.text(
                            "Source Account",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Select Account",
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        LiabilityState.account_options,
                                        lambda account: rx.select.item(account[0], value=account[1]),
                                    )
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=LiabilityState.form_source_account_id,
                            on_change=LiabilityState.set_form_source_account_id,
                        ),
                        class_name="w-full",
                    ),
                    rx.box(
                        rx.text(
                            "Destination Account",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Select Account",
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        LiabilityState.account_options,
                                        lambda account: rx.select.item(account[0], value=account[1]),
                                    )
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=LiabilityState.form_destination_account_id,
                            on_change=LiabilityState.set_form_destination_account_id,
                        ),
                        class_name="w-full",
                    ),
                    spacing="4",
                    class_name="w-full",
                ),
                class_name="max-h-[70vh] pr-4",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button("Cancel", variant="soft", color_scheme="gray", on_click=LiabilityState.close_dialog)
                ),
                rx.button(
                    "Save",
                    on_click=LiabilityState.save_liability,
                    class_name="bg-teal-600 text-white hover:bg-teal-700 ml-2",
                ),
                justify="end",
                class_name="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-lg w-full border border-slate-100 dark:border-slate-800",
        ),
        open=LiabilityState.is_dialog_open,
        on_open_change=LiabilityState.set_is_dialog_open,
    )


def liability_context():
    return rx.box(
        # Page Header
        rx.flex(
            page_header("Liabilities & Loans", "Manage your debts, loans, and receivables."),
            primary_button("Add Liability", on_click=LiabilityState.open_add_dialog),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        # Summary Stats
        rx.grid(
            stat_card(
                "Total I Owe",
                f"{SettingsState.currency}{LiabilityState.total_payable:,.2f}",
                "Outstanding Payables",
                "trending-down",
                "red",
            ),
            stat_card(
                "Total Owed to Me",
                f"{SettingsState.currency}{LiabilityState.total_receivable:,.2f}",
                "Outstanding Receivables",
                "trending-up",
                "green",
            ),
            stat_card(
                "Active Liabilities",
                f"{LiabilityState.liabilities.length()}",
                "Open Accounts",
                "activity",
                "blue",
            ),
            class_name="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8",
        ),
        # Grid Content
        rx.box(
            rx.foreach(LiabilityState.liabilities, liability_card),
            class_name="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6",
        ),
        # Empty State
        empty_component(
            LiabilityState.liabilities.length() == 0,
            "No liabilities found",
            "landmark",
            "Add a loan or debt to start tracking.",
        ),
        # Dialogs
        liability_dialog(),
        pay_dialog(),  # Added the payment dialog here
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=LiabilityState.fetch_data,
    )
