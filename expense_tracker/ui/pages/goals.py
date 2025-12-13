import reflex as rx

from expense_tracker.models import Goal
from expense_tracker.state import GoalState, SettingsState
from expense_tracker.ui.components import card_buttons, empty_component, page_header, primary_button
from expense_tracker.ui.layout import base_layout


def milestone_icon(goal: Goal, threshold: int, icon_name: str):
    """Shows a colored icon if progress exceeds threshold."""

    progress = rx.cond(goal.target_amount > 0, (goal.saved_amount / goal.target_amount) * 100, 0)

    is_reached = progress >= threshold

    return rx.tooltip(
        rx.icon(
            icon_name,
            size=16,
            class_name=rx.cond(
                is_reached, "text-amber-500 transition-colors", "text-slate-200 dark:text-slate-700 transition-colors"
            ),
        ),
        content=f"{threshold}% Milestone",
    )


def goal_card(goal: Goal) -> rx.Component:
    # Calculate Percentage in UI
    pct = rx.cond(goal.target_amount > 0, (goal.saved_amount / goal.target_amount) * 100, 0.0)

    return rx.box(
        rx.flex(
            # Header
            rx.flex(
                rx.center(
                    rx.icon("target", size=24, class_name="text-teal-600 dark:text-teal-400"),
                    class_name="w-12 h-12 rounded-full bg-teal-50 dark:bg-teal-900/20 mr-4 shrink-0",
                ),
                rx.box(
                    rx.text(goal.name, class_name="font-bold text-slate-900 dark:text-white text-lg"),
                ),
                class_name="items-center mb-4",
            ),
            rx.spacer(),
            # Status Badge
            rx.cond(
                goal.is_completed,
                rx.badge("Completed", color_scheme="green", variant="soft", radius="full"),
                rx.cond(
                    goal.is_cancelled,
                    rx.badge("Cancelled", color_scheme="red", variant="soft", radius="full"),
                    rx.badge("In Progress", color_scheme="blue", variant="soft", radius="full"),
                ),
            ),
            class_name="w-full mb-2",
        ),
        # Financials
        rx.flex(
            rx.box(
                rx.text("Saved", class_name="text-xs text-slate-500 dark:text-slate-400"),
                rx.text(
                    f"{SettingsState.currency}{goal.saved_amount:,.2f}",
                    class_name="text-xl font-bold text-teal-600 dark:text-teal-400",
                ),
            ),
            rx.spacer(),
            rx.box(
                rx.text("Target", class_name="text-xs text-slate-500 dark:text-slate-400 text-right"),
                rx.text(
                    f"{SettingsState.currency}{goal.target_amount:,.2f}",
                    class_name="text-lg font-bold text-slate-700 dark:text-slate-200",
                ),
            ),
            class_name="items-end mb-3 w-full",
        ),
        # Progress Bar
        rx.box(
            rx.box(
                class_name="bg-teal-500 h-2.5 rounded-full transition-all duration-500",
                # Convert pct to string with % for style
                style={"width": f"{pct}%"},
            ),
            class_name="w-full h-2.5 bg-slate-100 dark:bg-slate-700 rounded-full mb-1 overflow-hidden",
        ),
        # Milestones & Percentage
        rx.flex(
            rx.flex(
                milestone_icon(goal, 25, "star"),
                milestone_icon(goal, 50, "trophy"),
                milestone_icon(goal, 75, "medal"),
                milestone_icon(goal, 100, "flag"),
                gap="1",
                class_name="mt-1",
            ),
            rx.spacer(),
            # Format percentage display
            # Note: Formatting float in rx.text directly is tricky if pct is an expression.
            # We trust string conversion or use a simpler format.
            rx.text(pct.to_string() + "%", class_name="text-xs text-right text-slate-400 mt-1"),
            class_name="w-full mb-4",
        ),
        # Actions
        rx.cond(
            goal.is_cancelled,
            card_buttons(
                "Turn on",
                "power",
                lambda: GoalState.activate(goal.id),
                "Delete",
                "trash-2",
                lambda: GoalState.delete(goal.id),
            ),
            card_buttons(
                "Contribute",
                "plus",
                lambda: GoalState.open_contribute_dialog(goal),
                "Cancel",
                "x",
                lambda: GoalState.open_cancel_dialog(goal),
            ),
        ),
        class_name="bg-white dark:bg-slate-800 p-5 rounded-xl border border-slate-200 dark:border-slate-700 shadow-sm hover:shadow-md transition-all",
    )


def add_goal_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Set New Goal", class_name="text-xl font-bold text-slate-900 dark:text-white mb-4"),
            rx.vstack(
                rx.box(
                    rx.text("Goal Name", class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                    rx.input(
                        placeholder="e.g. New Car, Emergency Fund",
                        value=GoalState.form_name,
                        on_change=GoalState.set_form_name,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                    ),
                    class_name="w-full",
                ),
                rx.grid(
                    rx.box(
                        rx.text(
                            f"Target Amount ({SettingsState.currency})",
                            class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                        ),
                        rx.input(
                            placeholder="5000.00",
                            type="number",
                            value=GoalState.form_target_amount,
                            on_change=GoalState.set_form_target_amount,
                            class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                        ),
                    ),
                    class_name="w-full",
                ),
                # New Dropdowns for Category and Budget
                rx.grid(
                    rx.box(
                        rx.text(
                            "Link Category", class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Select Category",
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        GoalState.categories, lambda c: rx.select.item(c.name, value=c.id.to_string())
                                    )
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=GoalState.form_category_id,
                            on_change=GoalState.set_form_category_id,
                        ),
                    ),
                    rx.box(
                        rx.text(
                            "Link Budget", class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Select Budget",
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        GoalState.budgets, lambda b: rx.select.item(b.name, value=b.id.to_string())
                                    )
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=GoalState.form_budget_id,
                            on_change=GoalState.set_form_budget_id,
                        ),
                    ),
                    columns="2",
                    spacing="4",
                    class_name="w-full",
                ),
                rx.box(
                    rx.text(
                        "Description (Optional)",
                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.text_area(
                        placeholder="Why are you saving for this?",
                        value=GoalState.form_desc,
                        on_change=GoalState.set_form_desc,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg h-20 resize-none",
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
                        variant="soft",
                        color_scheme="gray",
                        on_click=GoalState.toggle_add_dialog,
                        class_name="px-4 py-2 rounded-lg",
                    )
                ),
                rx.button(
                    "Create Goal",
                    on_click=GoalState.save,
                    class_name="ml-2 px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white rounded-lg shadow-sm",
                ),
                justify="end",
                class_name="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-md w-full border border-slate-100 dark:border-slate-800",
        ),
        open=GoalState.is_add_dialog_open,
        on_open_change=GoalState.set_is_add_dialog_open,
    )


def contribute_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                f"Contribute to {rx.cond(GoalState.selected_goal, GoalState.selected_goal.name, '')}",
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-4",
            ),
            rx.vstack(
                rx.box(
                    rx.text(
                        f"Contribution Amount ({SettingsState.currency})",
                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.input(
                        placeholder="0.00",
                        type="number",
                        value=GoalState.contribute_amount,
                        on_change=GoalState.set_contribute_amount,
                        class_name="w-full px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg",
                    ),
                    class_name="w-full",
                ),
                rx.box(
                    rx.text(
                        "Deduct From Account", class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Account",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(GoalState.accounts, lambda a: rx.select.item(a.name, value=a.id.to_string()))
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=GoalState.contribute_source_account_id,
                        on_change=GoalState.set_contribute_source_account_id,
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
                        variant="soft",
                        color_scheme="gray",
                        on_click=GoalState.toggle_contribute_dialog,
                        class_name="px-4 py-2 rounded-lg",
                    )
                ),
                rx.button(
                    "Confirm Contribution",
                    on_click=GoalState.contribute,
                    class_name="ml-2 px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white rounded-lg shadow-sm",
                ),
                justify="end",
                class_name="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-sm w-full border border-slate-100 dark:border-slate-800",
        ),
        open=GoalState.is_contribute_dialog_open,
        on_open_change=GoalState.set_is_contribute_dialog_open,
    )


def cancel_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Cancel Goal & Refund", class_name="text-xl font-bold text-red-500 dark:text-red-400 mb-2"),
            rx.text(
                f"This will stop tracking '{rx.cond(GoalState.selected_goal, GoalState.selected_goal.name, '')}'. Any saved amount will be refunded.",
                class_name="mb-6 text-sm text-slate-500 dark:text-slate-400",
            ),
            rx.vstack(
                rx.box(
                    rx.text(
                        "Refund Saved Amount To",
                        class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            placeholder="Select Account",
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300",
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.foreach(GoalState.accounts, lambda a: rx.select.item(a.name, value=a.id.to_string()))
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=GoalState.refund_destination_account_id,
                        on_change=GoalState.set_refund_destination_account_id,
                    ),
                    class_name="w-full",
                ),
                class_name="w-full",
            ),
            rx.flex(
                rx.dialog.close(
                    rx.button(
                        "Keep Goal",
                        on_click=GoalState.toggle_cancel_dialog,
                        class_name="flex items-center justify-center gap-2 px-3 py-2 text-sm font-medium text-teal-700 bg-teal-50 hover:bg-teal-100 rounded-lg transition-colors w-full dark:bg-teal-900/20 dark:text-teal-300 dark:hover:bg-teal-900/50",
                    )
                ),
                rx.button(
                    "Confirm Cancel",
                    on_click=GoalState.cancel,
                    class_name="flex items-center justify-center rounded-lg transition-colors w-full px-3 py-2 text-sm font-medium text-red-700 bg-red-50 hover:bg-red-100 dark:bg-red-900/20 dark:border-slate-700 dark:text-red-400 dark:hover:bg-red-900/50",
                ),
                class_name="grid grid-cols-2 gap-6 mt-3",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-sm w-full border border-slate-100 dark:border-slate-800",
        ),
        open=GoalState.is_cancel_dialog_open,
        on_open_change=GoalState.toggle_cancel_dialog,
    )


def goals_content() -> rx.Component:
    return rx.box(
        rx.flex(
            page_header("Goals", "Visualize and reach your targets."),
            primary_button("Add Goal", on_click=GoalState.open_add_dialog),
            class_name="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8",
        ),
        rx.box(
            rx.foreach(GoalState.goals, goal_card), class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        ),
        empty_component(GoalState.goals.length() == 0, "No active goals", "target", "Set a target to start saving!"),
        add_goal_dialog(),
        contribute_dialog(),
        cancel_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
        on_mount=GoalState.fetch,
    )


def goals_page() -> rx.Component:
    return base_layout(goals_content())
