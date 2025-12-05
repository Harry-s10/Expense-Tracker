import reflex as rx

from expense_tracker.models import Subscription
from expense_tracker.state import SubscriptionState
from expense_tracker.ui.layout import base_layout
from expense_tracker.ui.stat_card import stat_card


def subscription_page() -> rx.Component:
    return base_layout(subscriptions_content())


def status_badge(is_cancelled: bool):
    return rx.cond(
        is_cancelled,
        rx.text(
            "Cancelled",
            as_="span",
            class_name="bg-gray-100 text-gray-500 text-xs font-semibold px-2.5 py-0.5 rounded border border-gray-200",
        ),
        rx.text(
            "Active",
            as_="span",
            class_name="bg-green-100 text-green-700 text-xs font-semibold px-2.5 py-0.5 rounded border border-green-200",
        ),
    )


def subscription_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(SubscriptionState.sub_form_id == 0, "New Subscription", "Edit Subscription"),
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-1",
            ),
            rx.dialog.description(
                "Add recurring payments like Netflix, Rent, or Gym memberships.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-6",
            ),
            rx.vstack(
                rx.box(
                    rx.text("Name", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                    rx.input(
                        placeholder="e.g. Netflix",
                        value=SubscriptionState.sub_form_name,
                        on_change=SubscriptionState.set_sub_form_name,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                    ),
                    class_name="w-full",
                ),
                rx.box(
                    rx.text(
                        "Amount ($)", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                    ),
                    rx.input(
                        placeholder="0.00",
                        value=SubscriptionState.sub_form_amount,
                        on_change=SubscriptionState.set_sub_form_amount,
                        type="number",
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                    ),
                    class_name="w-full",
                ),
                rx.box(
                    rx.text(
                        "Next Due Date", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                    ),
                    rx.input(
                        type="date",
                        value=SubscriptionState.sub_form_date,
                        on_change=SubscriptionState.set_sub_form_date,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none",
                    ),
                    class_name="w-full",
                ),
                # Category Selector (Fixed: Using rx.select.root for foreach support)
                rx.box(
                    rx.text("Category", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Category",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    SubscriptionState.categories,
                                    lambda c: rx.select.item(c.name, value=c.id.to_string()),
                                )
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=SubscriptionState.sub_form_category_id,
                        on_change=SubscriptionState.set_sub_form_category_id,
                    ),
                    class_name="w-full",
                ),
                # Source Account Selector (Fixed)
                rx.box(
                    rx.text(
                        "Paid From (Source)",
                        class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Source Account",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    SubscriptionState.accounts, lambda a: rx.select.item(a.name, value=a.id.to_string())
                                )
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=SubscriptionState.sub_form_source_account_id,
                        on_change=SubscriptionState.set_sub_form_source_account_id,
                    ),
                    class_name="w-full",
                ),
                # Budget Selector (Fixed)
                rx.box(
                    rx.text(
                        "Link to Budget (Optional)",
                        class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Budget",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg focus:ring-2 focus:ring-teal-500 outline-none text-slate-700 dark:text-slate-300",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(
                                    SubscriptionState.budgets, lambda b: rx.select.item(b.name, value=b.id.to_string())
                                )
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=SubscriptionState.sub_form_budget_id,
                        on_change=SubscriptionState.set_sub_form_budget_id,
                    ),
                    class_name="w-full",
                ),
                spacing="4",
                class_name="w-full",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button(
                        "Cancel",
                        type="button",
                        on_click=SubscriptionState.toggle_dialog,
                        class_name="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-600 transition-colors",
                    ),
                ),
                rx.button(
                    "Save",
                    on_click=SubscriptionState.save,
                    class_name="ml-3 px-4 py-2 text-sm font-medium text-white bg-teal-600 rounded-lg hover:bg-teal-700 shadow-sm transition-all",
                ),
                justify="end",
                class_name="mt-8 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-md w-full border border-slate-100 dark:border-slate-800 max-h-[85vh] overflow-y-auto",
        ),
        open=SubscriptionState.is_dialog_open,
        on_open_change=SubscriptionState.set_is_dialog_open,
    )


def subscription_card(sub: Subscription) -> rx.Component:
    """
    Card for a single subscription with Pay/Cancel actions.
    """
    return rx.box(
        rx.flex(
            # Icon
            rx.center(
                rx.icon("calendar-clock", size=24, class_name="text-teal-600 dark:text-teal-400"),
                class_name="w-12 h-12 rounded-full bg-teal-50 dark:bg-teal-900/20 shrink-0",
            ),
            # Content
            rx.flex(
                rx.box(
                    rx.text(sub.name, class_name="text-base font-bold text-slate-900 dark:text-white"),
                    rx.text(
                        f"${sub.amount} / month", class_name="text-sm font-medium text-slate-500 dark:text-slate-400"
                    ),
                ),
                rx.spacer(),
                rx.flex(
                    rx.icon_button(
                        rx.icon("pencil", size=16),
                        variant="ghost",
                        class_name="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-full",
                        on_click=lambda: SubscriptionState.open_edit_dialog(sub),
                    ),
                ),
                class_name="flex-1 ml-4 items-start",
            ),
            class_name="flex w-full items-center mb-4",
        ),
        # Info Row
        rx.flex(
            rx.box(
                rx.text("NEXT DUE", class_name="text-[10px] font-bold text-slate-400 uppercase tracking-wider"),
                rx.moment(
                    sub.schedule_date,
                    format="DD-MMM-YY",
                    class_name="text-sm font-semibold text-slate-700 dark:text-slate-200",
                ),
            ),
            rx.spacer(),
            rx.badge(
                rx.cond(sub.is_cancelled, "Cancelled", rx.cond(sub.is_paid, "Paid", "Pending")),
                color_scheme=rx.cond(sub.is_cancelled, "red", rx.cond(sub.is_paid, "green", "amber")),
                variant="soft",
                radius="full",
            ),
            class_name="flex items-center w-full mb-4 bg-slate-50 dark:bg-slate-900/50 p-3 rounded-lg border border-slate-100 dark:border-slate-800",
        ),
        # Action Buttons
        rx.cond(
            sub.is_cancelled,
            rx.grid(
                rx.button(
                    rx.icon("power", size=16),
                    "Turn on",
                    on_click=lambda: SubscriptionState.activate(sub.id),
                    class_name="flex items-center justify-center gap-2 px-3 py-2 text-sm font-medium text-teal-700 bg-teal-50 hover:bg-teal-100 dark:bg-teal-900/20 dark:text-teal-300 dark:hover:bg-teal-900/50 rounded-lg transition-colors w-full",
                ),
                rx.button(
                    rx.icon("trash-2", size=16),
                    "Delete",
                    on_click=lambda: SubscriptionState.delete(sub.id),
                    class_name="flex items-center justify-center px-3 py-2 text-sm font-medium text-red-600 bg-white border border-slate-200 hover:bg-red-50 dark:bg-slate-800 dark:border-slate-700 dark:text-red-400 dark:hover:text-white-500 dark:hover:bg-red-900 rounded-lg transition-colors w-full",
                ),
                columns="2",
                spacing="3",
                width="100%",
            ),
            rx.grid(
                rx.button(
                    rx.icon("check", size=16),
                    "Mark Paid",
                    on_click=lambda: SubscriptionState.mark_paid(sub.id),
                    class_name="flex items-center justify-center gap-2 px-3 py-2 text-sm font-medium text-teal-700 bg-teal-50 hover:bg-teal-100 dark:bg-teal-900/20 dark:text-teal-300 dark:hover:bg-teal-900/30 rounded-lg transition-colors w-full",
                    disabled=sub.is_paid,
                ),
                rx.button(
                    "Cancel Sub",
                    on_click=lambda: SubscriptionState.cancel(sub.id),
                    class_name="flex items-center justify-center px-3 py-2 text-sm font-medium text-slate-600 bg-white border border-slate-200 hover:bg-slate-50 dark:bg-slate-800 dark:border-slate-700 dark:text-slate-400 dark:hover:bg-slate-700 rounded-lg transition-colors w-full",
                ),
                columns="2",
                spacing="3",
                width="100%",
            ),
        ),
        class_name="bg-white dark:bg-slate-800 p-5 rounded-xl border border-slate-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-all duration-200",
    )


def subscriptions_content() -> rx.Component:
    return rx.box(
        # Header
        rx.flex(
            rx.box(
                rx.heading(
                    "Subscriptions", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"
                ),
                rx.text(
                    "Manage recurring payments and bills.", class_name="text-sm text-slate-500 dark:text-slate-400 mt-1"
                ),
            ),
            rx.button(
                rx.icon("plus", size=18, class_name="mr-2"),
                "Add Subscription",
                on_click=SubscriptionState.open_add_dialog,
                class_name="inline-flex items-center px-4 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg shadow-sm transition-all hover:shadow-md active:scale-95",
            ),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        rx.box(
            stat_card(
                "Monthly Costs",
                f"{SubscriptionState.total_monthly_amount}",
                "",  # TODO: Add how much is paid in current month
                "wallet",
                "blue",
            ),
            stat_card(
                "Active Subs",
                f"{SubscriptionState.active_subscription.length()}",
                "",
                "calendar-clock",
                "purple",
            ),
            class_name="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8",
        ),
        # Grid
        rx.box(
            rx.foreach(SubscriptionState.subscriptions, subscription_card),
            class_name="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6",
        ),
        # Empty State
        rx.cond(
            SubscriptionState.subscriptions.length() == 0,
            rx.center(
                rx.vstack(
                    rx.box(
                        rx.icon("calendar-clock", size=48, stroke_width=1.5),
                        class_name="p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mb-4",
                    ),
                    rx.text(
                        "No active subscriptions", class_name="text-lg font-semibold text-slate-900 dark:text-white"
                    ),
                    rx.text(
                        "Add a recurring bill to track it here.",
                        class_name="text-sm text-slate-500 dark:text-slate-400",
                    ),
                    class_name="text-center",
                ),
                class_name="py-16 border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-900/50",
            ),
        ),
        # Dialog
        subscription_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=SubscriptionState.fetch,
    )
