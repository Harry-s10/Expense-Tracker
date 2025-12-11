import reflex as rx

from expense_tracker.state import SettingsState
from expense_tracker.ui.components.page_header import page_header
from expense_tracker.ui.layout.layout import base_layout


def settings_section(
    title: str, description: str, children: list[rx.Component], extra_classes: str = ""
) -> rx.Component:
    """A consistent container for settings groups."""
    return rx.box(
        rx.text(title, class_name="text-lg font-semibold text-slate-900 dark:text-white mb-1"),
        rx.text(description, class_name="text-sm text-slate-500 dark:text-slate-400 mb-6"),
        rx.vstack(*children, spacing="4", class_name="w-full"),
        class_name=f"bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700 mb-8 {extra_classes}",
    )


def export_card(icon: str, title: str, model: str) -> rx.Component:
    """A card for exporting a specific dataset."""
    return rx.box(
        rx.flex(
            rx.center(
                rx.icon(icon, size=20, class_name="text-teal-600 dark:text-teal-400"),
                class_name="w-10 h-10 rounded-full bg-teal-50 dark:bg-teal-900/20 mr-4 shrink-0",
            ),
            rx.box(
                rx.text(title, class_name="font-medium text-slate-900 dark:text-white"),
                rx.text(f"Export {title.lower()} to CSV", class_name="text-xs text-slate-500 dark:text-slate-400"),
                class_name="flex-1",
            ),
            rx.button(
                rx.icon("download", size=16),
                on_click=lambda: SettingsState.export_data(model),
                variant="ghost",
                class_name="text-slate-400 hover:text-teal-600 hover:bg-teal-50 dark:hover:bg-teal-900/20 rounded-full transition-colors",
            ),
            class_name="items-center",
        ),
        class_name="p-4 rounded-lg border border-slate-100 dark:border-slate-700 hover:border-teal-200 dark:hover:border-teal-800 hover:shadow-sm transition-all bg-white dark:bg-slate-800/50",
    )


def import_dialog() -> rx.Component:
    """Dialog to select model and upload CSV."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Import Data", class_name="text-xl font-bold text-slate-900 dark:text-white mb-2"),
            rx.dialog.description(
                "Select the target dataset and upload your CSV file.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-4",
            ),
            rx.vstack(
                # Model Selection Dropdown
                rx.box(
                    rx.text("Target Dataset", class_name="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1"),
                    rx.select.root(
                        rx.select.trigger(
                            class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300 text-sm"
                        ),
                        rx.select.content(
                            rx.select.group(
                                rx.select.item("Transactions", value="Transactions"),
                                rx.select.item("Categories", value="Categories"),
                                rx.select.item("Budgets", value="Budgets"),
                                rx.select.item("Accounts", value="Accounts"),
                                rx.select.item("Subscriptions", value="Subscriptions"),
                                rx.select.item("Liabilities", value="Liabilities"),
                            ),
                            class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                        ),
                        value=SettingsState.import_model,
                        on_change=SettingsState.set_import_model,
                    ),
                    class_name="w-full",
                ),
                # File Upload Area
                rx.upload(
                    rx.center(
                        rx.vstack(
                            rx.icon("cloud_upload", size=32, class_name="text-slate-400 mb-2"),
                            rx.text(
                                "Drag and drop or click to select",
                                class_name="text-sm text-slate-600 dark:text-slate-300",
                            ),
                            rx.text("Supported format: .csv", class_name="text-xs text-slate-400"),
                            align="center",
                            spacing="1",
                        ),
                        class_name="border-2 border-dashed border-slate-300 dark:border-slate-600 rounded-xl p-8 bg-slate-50 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer w-full",
                    ),
                    id="upload_csv",
                    multiple=False,
                    accept={"text/csv": [".csv"]},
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
                        on_click=SettingsState.close_import_dialog,
                        class_name="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-600 dark:hover:bg-slate-700 transition-colors",
                    ),
                ),
                rx.button(
                    "Import",
                    on_click=SettingsState.handle_upload(rx.upload_files(upload_id="upload_csv")),
                    class_name="ml-3 px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 shadow-sm transition-all",
                ),
                justify="end",
                class_name="pt-4 border-t border-slate-100 dark:border-slate-800 mt-6",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-sm w-full border border-slate-100 dark:border-slate-800",
        ),
        open=SettingsState.is_import_dialog_open,
        on_open_change=SettingsState.set_is_import_dialog_open,
    )


def settings_content() -> rx.Component:
    return rx.box(
        # Page Header
        rx.box(
            rx.heading("Settings", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"),
            rx.text("Manage your preferences and data.", class_name="text-sm text-slate-500 dark:text-slate-400 mt-1"),
            class_name="mb-8",
        ),
        # 1. General Preferences
        settings_section(
            "General",
            "Basic configuration for your expense tracker.",
            [
                rx.flex(
                    rx.box(
                        rx.text("Display Currency", class_name="font-medium text-slate-900 dark:text-white mb-1"),
                        rx.text(
                            "Select the currency symbol for your transactions.",
                            class_name="text-sm text-slate-500 dark:text-slate-400",
                        ),
                        class_name="flex-1",
                    ),
                    rx.select.root(
                        rx.select.trigger(
                            class_name="w-32 flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300 text-sm"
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
                    class_name="items-center w-full",
                )
            ],
            extra_classes="shadow-sm",
        ),
        # 2. Data Management (Export)
        settings_section(
            "Data Export",
            "Download your personal data for backup or analysis.",
            [
                rx.grid(
                    export_card("file-spreadsheet", "Transactions", "Transactions"),
                    export_card("piggy-bank", "Budgets", "Budgets"),
                    export_card("tag", "Categories", "Categories"),
                    export_card("landmark", "Accounts", "Accounts"),
                    export_card("calendar-clock", "Subscriptions", "Subscriptions"),
                    export_card("file-text", "Liabilities", "Liabilities"),
                    class_name="w-full grid grid-cols-2 gap-6",
                )
            ],
            extra_classes="shadow-sm",
        ),
        # 3. Import & Reports
        settings_section(
            "Tools",
            "Advanced actions for managing your account data.",
            [
                rx.grid(
                    rx.box(
                        rx.flex(
                            rx.icon("cloud_upload", size=24, class_name="text-blue-600 mb-2"),
                            rx.text("Import Data", class_name="font-semibold text-slate-900 dark:text-white"),
                            rx.text(
                                "Upload CSV files to bulk import transactions.",
                                class_name="text-sm text-slate-500 dark:text-slate-400 mb-4",
                            ),
                            rx.button(
                                "Upload CSV",
                                on_click=SettingsState.open_import_dialog,
                                class_name="w-full justify-center px-4 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 dark:bg-blue-900/20 dark:hover:bg-blue-900/30 dark:text-blue-300 rounded-lg font-medium text-sm transition-colors",
                            ),
                            direction="column",
                            class_name="h-full",
                        ),
                        class_name="p-5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-800/50",
                    ),
                    rx.box(
                        rx.flex(
                            rx.icon("file-bar-chart-2", size=24, class_name="text-purple-600 mb-2"),
                            rx.text("Generate Report", class_name="font-semibold text-slate-900 dark:text-white"),
                            rx.text(
                                "Create a PDF summary of your financial health.",
                                class_name="text-sm text-slate-500 dark:text-slate-400 mb-4",
                            ),
                            rx.button(
                                "Create Report",
                                on_click=SettingsState.generate_report_placeholder,
                                class_name="w-full justify-center px-4 py-2 bg-purple-50 hover:bg-purple-100 text-purple-700 dark:bg-purple-900/20 dark:hover:bg-purple-900/30 dark:text-purple-300 rounded-lg font-medium text-sm transition-colors",
                            ),
                            direction="column",
                            class_name="h-full",
                        ),
                        class_name="p-5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-800/50",
                    ),
                    class_name="w-full grid grid-cols-2 gap-6",
                )
            ],
            extra_classes="shadow-sm",
        ),
        # 4. Danger Zone
        settings_section(
            "Danger Zone",
            "Irreversible actions. Please proceed with caution.",
            [
                rx.flex(
                    rx.box(
                        rx.text("Reset Application Data", class_name="font-medium text-slate-700 dark:text-slate-300"),
                        rx.text(
                            "Permanently deletes all transactions, accounts, and settings.",
                            class_name="text-sm text-slate-500 dark:text-slate-400",
                        ),
                    ),
                    rx.spacer(),
                    rx.button(
                        "Reset Data",
                        on_click=SettingsState.reset_app_data,
                        class_name="bg-red-50 hover:bg-red-100 text-red-700 dark:bg-red-900/20 dark:hover:bg-red-900/30 dark:text-red-300 rounded-lg font-medium text-sm transition-colors",
                    ),
                    class_name="flex items-center w-full",
                )
            ],
            extra_classes="shadow-lg shadow-red-100 dark:shadow-red-900/10 border-red-100 dark:border-red-900/30",
        ),
        # Add the import dialog here
        import_dialog(),
        class_name="w-full max-w-screen-xl mx-auto pb-20",
    )


def settings_page() -> rx.Component:
    return base_layout(settings_content())
