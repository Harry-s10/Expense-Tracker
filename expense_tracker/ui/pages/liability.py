import reflex as rx

from expense_tracker.models import DebtDirection, InterestPeriod, Liability, LiabilityType
from expense_tracker.state import LiabilityState
from expense_tracker.ui.layout import base_layout
from expense_tracker.ui.stat_card import stat_card


def liability_page() -> rx.Component:
    return base_layout(liability_context())


def direction_badge(direction: str):
    return rx.cond(
        direction == DebtDirection.PAYABLE.value,
        rx.text("I Owe", as_="span", class_name="bg-red-100 text-red-700 text-xs font-bold px-2 py-1 rounded-md"),
        rx.text(
            "I'm Owed", as_="span", class_name="bg-green-100 text-green-700 text-xs font-bold px-2 py-1 rounded-md"
        ),
    )


def liability_card(l: Liability):
    """
    Displays liability details.
    """
    return rx.box(
        # Header Row
        rx.box(
            rx.box(
                rx.text(l.name, class_name="font-bold text-gray-800 text-lg"),
                rx.text(l.type, class_name="text-xs text-gray-500 uppercase tracking-wide"),
                class_name="flex flex-col",
            ),
            direction_badge(l.direction),
            class_name="flex justify-between items-start mb-4",
        ),
        # Financial Details Grid
        rx.box(
            # Principal
            rx.box(
                rx.text("Principal", class_name="text-xs text-gray-400"),
                rx.text(f"${l.amount:,.2f}", class_name="font-semibold text-gray-700"),
            ),
            # Interest Rate
            rx.box(
                rx.text("Interest", class_name="text-xs text-gray-400"),
                rx.text(f"{l.interest}% {l.interest_period.split(' ')[1]}", class_name="font-semibold text-gray-700"),
            ),
            # Total With Interest
            rx.box(
                rx.text("Total Value", class_name="text-xs text-gray-400"),
                rx.text(f"${l.total_amount_with_interest:,.2f}", class_name="font-semibold text-indigo-600"),
            ),
            # Monthly Payment (EMI)
            rx.box(
                rx.text("Est. Monthly", class_name="text-xs text-gray-400"),
                rx.text(f"${l.monthly_payment:,.2f}", class_name="font-semibold text-orange-600"),
            ),
            class_name="grid grid-cols-2 gap-4 mb-4 bg-gray-50 p-3 rounded-lg",
        ),
        # Progress / Remaining
        rx.box(
            rx.box(
                rx.text("Remaining Balance", class_name="text-sm font-medium text-gray-600"),
                rx.text(f"${l.remaining_amount:,.2f}", class_name="text-xl font-bold text-gray-900"),
                class_name="flex justify-between items-end mb-2",
            ),
            # Simple Progress Bar logic
            rx.box(
                rx.box(
                    class_name="bg-indigo-600 h-2.5 rounded-full",
                    style={
                        "width": rx.cond(
                            l.total_amount_with_interest > 0,
                            (l.amount_paid / l.total_amount_with_interest * 100).to_string() + "%",
                            "0%",
                        )
                    },
                ),
                class_name="w-full bg-gray-200 rounded-full h-2.5",
            ),
            rx.text(f"Paid: ${l.amount_paid:,.2f}", class_name="text-xs text-gray-400 mt-1 text-right"),
            class_name="mb-6",
        ),
        # Dates & Actions
        rx.box(
            rx.box(
                rx.icon("calendar", class_name="w-4 h-4 text-gray-400 mr-2"),
                rx.text(
                    rx.cond(l.end_date, f"Ends: {l.end_date.to(str).split(' ')[0]}", "Ends: N/A"),
                    class_name="text-xs text-gray-500",
                ),
                class_name="flex items-center",
            ),
            rx.box(
                rx.button(
                    rx.icon("pencil", class_name="w-4 h-4"),
                    on_click=lambda: LiabilityState.open_edit_dialog(l),
                    class_name="p-2 text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-full transition-colors",
                ),
                rx.button(
                    rx.icon("trash-2", class_name="w-4 h-4"),
                    on_click=lambda: LiabilityState.delete_liability(l.id),
                    class_name="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-full transition-colors",
                ),
                class_name="flex gap-1",
            ),
            class_name="flex justify-between items-center pt-4 border-t border-gray-100",
        ),
        class_name="bg-white p-5 rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow",
    )


def liability_dialog():
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(LiabilityState.is_editing, "Edit Liability", "New Liability"),
                class_name="text-xl font-bold mb-4",
            ),
            rx.scroll_area(
                rx.flex(
                    # --- Basic Info ---
                    rx.text("Name", class_name="text-sm font-medium text-gray-700"),
                    rx.input(
                        value=LiabilityState.form_name, on_change=LiabilityState.set_form_name, class_name="w-full mb-3"
                    ),
                    rx.grid(
                        rx.box(
                            rx.text("Type", class_name="text-sm font-medium text-gray-700"),
                            rx.select(
                                [t.value for t in LiabilityType],
                                value=LiabilityState.form_type,
                                on_change=LiabilityState.set_form_type,
                                class_name="w-full",
                            ),
                        ),
                        rx.box(
                            rx.text("Direction", class_name="text-sm font-medium text-gray-700"),
                            rx.select(
                                [d.value for d in DebtDirection],
                                value=LiabilityState.form_direction,
                                on_change=LiabilityState.set_form_direction,
                                class_name="w-full",
                            ),
                        ),
                        cols="2",
                        gap="3",
                        class_name="mb-3",
                    ),
                    # --- Financials ---
                    rx.text("Principal Amount ($)", class_name="text-sm font-medium text-gray-700"),
                    rx.input(
                        value=LiabilityState.form_amount,
                        on_change=LiabilityState.set_form_amount,
                        type="number",
                        class_name="w-full mb-3",
                    ),
                    rx.grid(
                        rx.box(
                            rx.text("Interest Rate (%)", class_name="text-sm font-medium text-gray-700"),
                            rx.input(
                                value=LiabilityState.form_interest,
                                on_change=LiabilityState.set_form_interest,
                                type="number",
                                class_name="w-full",
                            ),
                        ),
                        rx.box(
                            rx.text("Period", class_name="text-sm font-medium text-gray-700"),
                            rx.select(
                                [p.value for p in InterestPeriod],
                                value=LiabilityState.form_interest_period,
                                on_change=LiabilityState.set_form_interest_period,
                                class_name="w-full",
                            ),
                        ),
                        cols="2",
                        gap="3",
                        class_name="mb-3",
                    ),
                    # --- Tracking ---
                    rx.text("Amount Paid So Far ($)", class_name="text-sm font-medium text-gray-700"),
                    rx.input(
                        value=LiabilityState.form_amount_paid,
                        on_change=LiabilityState.set_form_amount_paid,
                        type="number",
                        class_name="w-full mb-3",
                    ),
                    # --- Dates ---
                    rx.grid(
                        rx.box(
                            rx.text("Start Date", class_name="text-sm font-medium text-gray-700"),
                            rx.input(
                                type="date",
                                value=LiabilityState.form_start_date,
                                on_change=LiabilityState.set_form_start_date,
                                class_name="w-full",
                            ),
                        ),
                        rx.box(
                            rx.text("End Date", class_name="text-sm font-medium text-gray-700"),
                            rx.input(
                                type="date",
                                value=LiabilityState.form_end_date,
                                on_change=LiabilityState.set_form_end_date,
                                class_name="w-full",
                            ),
                        ),
                        cols="2",
                        gap="3",
                        class_name="mb-3",
                    ),
                    # --- Accounts ---
                    rx.text("Source Account (e.g. Bank paying EMI)", class_name="text-sm font-medium text-gray-700"),
                    rx.select.root(
                        rx.select.trigger(placeholder="Select Account", class_name="w-full mb-3"),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    LiabilityState.account_options,
                                    lambda account: rx.select.item(account[0], value=account[1]),
                                )
                            )
                        ),
                        value=LiabilityState.form_source_account_id,
                        on_change=LiabilityState.set_form_source_account_id,
                    ),
                    rx.text(
                        "Destination Account (e.g. Asset receiving loan)",
                        class_name="text-sm font-medium text-gray-700",
                    ),
                    rx.select.root(
                        rx.select.trigger(placeholder="Select Account", class_name="w-full mb-6"),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    LiabilityState.account_options,
                                    lambda account: rx.select.item(account[0], value=account[1]),
                                )
                            )
                        ),
                        value=LiabilityState.form_destination_account_id,
                        on_change=LiabilityState.set_form_destination_account_id,
                    ),
                    direction="column",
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
                    class_name="bg-indigo-600 text-white hover:bg-indigo-700 ml-2",
                ),
                justify="end",
                class_name="mt-4 pt-4 border-t",
            ),
            class_name="max-w-lg w-full",
        ),
        open=LiabilityState.is_dialog_open,
        on_open_change=LiabilityState.set_is_dialog_open,
    )


def liability_context():
    return rx.box(
        # Header
        rx.flex(
            rx.box(
                rx.heading(
                    "Liabilities & Loans", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"
                ),
                rx.text("Manage liabilities and loans.", class_name="text-sm text-slate-500 dark:text-slate-400 mt-1"),
            ),
            rx.button(
                rx.icon("plus", size=18, class_name="mr-2"),
                "Add Liability",
                on_click=LiabilityState.open_add_dialog,
                lass_name="inline-flex items-center px-4 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg shadow-sm transition-all hover:shadow-md active:scale-95",
            ),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        rx.box(
            stat_card("Total I Owe (Payable)", f"{LiabilityState.total_payable:,.2f}", "", "wallet", "blue"),
            stat_card(
                "Total Owed to Me (Receivable)", f"{LiabilityState.total_receivable:,.2f}", "", "wallet", "green"
            ),
        ),
        # Content
        rx.box(
            rx.foreach(LiabilityState.liabilities, liability_card),
            class_name="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6",
        ),
        rx.cond(
            LiabilityState.liabilities.length() == 0,
            rx.center(
                rx.vstack(
                    rx.box(
                        rx.icon("calendar-clock", size=48, stroke_width=1.5),
                        class_name="p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mb-4",
                    ),
                    rx.text("No active liabilities", class_name="text-lg font-semibold text-slate-900 dark:text-white"),
                    rx.text(
                        "Add a liabilities or loans to track it here.",
                        class_name="text-sm text-slate-500 dark:text-slate-400",
                    ),
                    class_name="text-center",
                ),
                class_name="py-16 border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-900/50",
            ),
        ),
        liability_dialog(),
        class_name="min-h-screen bg-gray-50 font-sans text-gray-900 pb-20",
        on_mount=LiabilityState.fetch_data,
    )
