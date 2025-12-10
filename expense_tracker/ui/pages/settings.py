import reflex as rx

from expense_tracker.state import SettingsState
from expense_tracker.ui.components.page_header import page_header
from expense_tracker.ui.layout.layout import base_layout


def settings_section(title: str, description: str, children: list[rx.Component]) -> rx.Component:
    """A consistent container for settings groups."""
    return rx.box(
        rx.text(title, class_name="text-lg font-semibold text-slate-900 dark:text-white mb-1"),
        rx.text(description, class_name="text-sm text-slate-500 dark:text-slate-400 mb-4"),
        rx.vstack(*children, spacing="4", class_name="w-full"),
        class_name="bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700 mb-6 shadow-sm",
    )


def data_export_button(icon: str, label: str, model_name: str) -> rx.Component:
    """
    Helper to create consistent export buttons with dynamic hover effects.
    """
    return rx.button(
        rx.icon(icon, size=18, class_name="mr-2"),
        label,
        on_click=lambda: SettingsState.export_data(model_name),
        variant="soft",
    )


def settings_content() -> rx.Component:
    return rx.box(
        # Page Header
        page_header("Settings", "Customize your experience and manage data."),
        # 1. Appearance & Preferences
        settings_section(
            "Appearance & Preferences",
            "Personalize the look and feel of the application.",
            [
                rx.grid(
                    rx.box(
                        rx.text(
                            "Currency", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2"
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.foreach(
                                        SettingsState.currencies_items,
                                        lambda c: rx.select.item(f"{c.name} ({c.symbol})", value=c.symbol),
                                    )
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=SettingsState.currency,
                            on_change=SettingsState.set_currency,
                        ),
                    ),
                    columns="1 md:2",
                    gap="6",
                    class_name="w-full",
                )
            ],
        ),
        # 2. Data Management (Export)
        settings_section(
            "Export Data",
            "Download your data as CSV files for backup or analysis.",
            [
                rx.grid(
                    data_export_button("file-spreadsheet", "Transactions", "Transactions"),
                    data_export_button("piggy-bank", "Budgets", "Budgets"),
                    data_export_button("tag", "Categories", "Categories"),
                    data_export_button("landmark", "Accounts", "Accounts"),
                    data_export_button("calendar-clock", "Subscriptions", "Subscriptions"),
                    data_export_button("file-text", "Liabilities", "Liabilities"),
                    columns="2 md:3",
                    gap="4",
                    class_name="grid grid-cols-6 gap-6",
                )
            ],
        ),
        # 3. Import & Reports
        settings_section(
            "Tools & Utilities",
            "Advanced tools for data management.",
            [
                rx.flex(
                    rx.button(
                        rx.icon("cloud_upload", size=18, class_name="mr-2"),
                        "Import CSV Data",
                        on_click=SettingsState.import_csv_placeholder,
                        color_scheme="blue",
                        variant="soft",
                    ),
                    rx.button(
                        rx.icon("printer", size=18, class_name="mr-2"),
                        "Generate PDF Report",
                        on_click=SettingsState.generate_report_placeholder,
                        color_scheme="purple",
                        variant="soft",
                    ),
                    gap="4",
                    class_name="flex-wrap gap-6",
                )
            ],
        ),
        # 4. Danger Zone
        rx.box(
            rx.text("Danger Zone", class_name="text-lg font-semibold text-red-600 mb-1"),
            rx.text(
                "Irreversible actions. Please proceed with caution.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-4",
            ),
            rx.box(
                rx.flex(
                    rx.box(
                        rx.text("Reset Application Data", class_name="font-medium text-slate-900 dark:text-white"),
                        rx.text(
                            "Permanently deletes all transactions, accounts, and settings.",
                            class_name="text-sm text-slate-500 dark:text-slate-400",
                        ),
                    ),
                    rx.spacer(),
                    rx.button(
                        "Reset Data",
                        on_click=SettingsState.reset_app_data,
                        class_name="px-4 py-2 text-sm font-medium bg-white text-red-600 border border-slate-200 hover:bg-red-50 dark:bg-slate-800 dark:border-slate-700 dark:text-red-400 dark:hover:text-white-500 dark:hover:bg-red-900 rounded-lg transition-colors",
                    ),
                    class_name="flex items-center justify-between",
                ),
                class_name="bg-white dark:bg-slate-800 p-6 rounded-xl border border-red-200 dark:border-red-900/30 shadow-sm",
            ),
            class_name="mb-8",
        ),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
    )


def settings_page() -> rx.Component:
    return base_layout(settings_content())
