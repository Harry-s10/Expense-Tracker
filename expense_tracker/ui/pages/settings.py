import reflex as rx

from expense_tracker.core import CURRENCIES, THEMES
from expense_tracker.state import SettingsState
from expense_tracker.ui.layout import base_layout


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
    Uses rx.match to conditionally apply classes based on the selected accent color.
    This ensures Tailwind picks up the classes at build time.
    """

    # We construct the class string dynamically based on the state
    # Note: For Tailwind JIT to work perfectly with dynamic classes, ideally we have the full string.
    # Reflex's rx.match is a great way to handle this on the server side logic passed to UI.

    hover_bg_map = {
        "teal": "hover:bg-teal-50 dark:hover:bg-teal-900/20 hover:border-teal-200 dark:hover:border-teal-800 hover:text-teal-700 dark:hover:text-teal-300",
        "blue": "hover:bg-blue-50 dark:hover:bg-blue-900/20 hover:border-blue-200 dark:hover:border-blue-800 hover:text-blue-700 dark:hover:text-blue-300",
        "purple": "hover:bg-purple-50 dark:hover:bg-purple-900/20 hover:border-purple-200 dark:hover:border-purple-800 hover:text-purple-700 dark:hover:text-purple-300",
        "green": "hover:bg-green-50 dark:hover:bg-green-900/20 hover:border-green-200 dark:hover:border-green-800 hover:text-green-700 dark:hover:text-green-300",
        "orange": "hover:bg-orange-50 dark:hover:bg-orange-900/20 hover:border-orange-200 dark:hover:border-orange-800 hover:text-orange-700 dark:hover:text-orange-300",
        "red": "hover:bg-red-50 dark:hover:bg-red-900/20 hover:border-red-200 dark:hover:border-red-800 hover:text-red-700 dark:hover:text-red-300",
    }

    return rx.button(
        rx.icon(icon, size=18, class_name="mr-2"),
        label,
        on_click=lambda: SettingsState.export_data(model_name),
        class_name=rx.match(
            SettingsState.accent_color,
            *[
                (
                    color,
                    f"flex justify-center items-center px-4 py-3 bg-slate-50 dark:bg-slate-700 text-slate-700 dark:text-slate-200 font-medium rounded-lg border border-slate-200 dark:border-slate-600 transition-all duration-200 {classes}",
                )
                for color, classes in hover_bg_map.items()
            ],
            # Fallback (should match 'teal')
            "flex justify-center items-center px-4 py-3 bg-slate-50 dark:bg-slate-700 text-slate-700 dark:text-slate-200 font-medium rounded-lg border border-slate-200 dark:border-slate-600 transition-all duration-200 hover:bg-teal-50 dark:hover:bg-teal-900/20 hover:border-teal-200 dark:hover:border-teal-800 hover:text-teal-700 dark:hover:text-teal-300",
        ),
    )


def settings_content() -> rx.Component:
    return rx.box(
        # Page Header
        rx.box(
            rx.heading("Settings", class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"),
            rx.text(
                "Customize your experience and manage data.",
                class_name="text-sm text-slate-500 dark:text-slate-400 mt-1",
            ),
            class_name="mb-8",
        ),
        # 1. Appearance & Preferences
        settings_section(
            "Appearance & Preferences",
            "Personalize the look and feel of the application.",
            [
                rx.grid(
                    rx.box(
                        rx.text(
                            "Theme", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2"
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(rx.foreach(THEMES, lambda t: rx.select.item(t, value=t))),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=SettingsState.theme_mode,
                            on_change=SettingsState.set_theme,
                        ),
                    ),
                    rx.box(
                        rx.text(
                            "Accent Color",
                            class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2",
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-teal-500 mr-2"),
                                            rx.text("Teal"),
                                            align="center",
                                        ),
                                        value="teal",
                                    ),
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-blue-500 mr-2"),
                                            rx.text("Blue"),
                                            align="center",
                                        ),
                                        value="blue",
                                    ),
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-purple-500 mr-2"),
                                            rx.text("Purple"),
                                            align="center",
                                        ),
                                        value="purple",
                                    ),
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-green-500 mr-2"),
                                            rx.text("Green"),
                                            align="center",
                                        ),
                                        value="green",
                                    ),
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-orange-500 mr-2"),
                                            rx.text("Orange"),
                                            align="center",
                                        ),
                                        value="orange",
                                    ),
                                    rx.select.item(
                                        rx.flex(
                                            rx.box(class_name="w-3 h-3 rounded-full bg-red-500 mr-2"),
                                            rx.text("Red"),
                                            align="center",
                                        ),
                                        value="red",
                                    ),
                                ),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=SettingsState.accent_color,
                            on_change=SettingsState.set_accent_color,
                        ),
                    ),
                    rx.box(
                        rx.text(
                            "Currency", class_name="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2"
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                class_name="w-full flex items-center justify-between px-3 py-2 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-lg outline-none text-slate-700 dark:text-slate-300"
                            ),
                            rx.select.content(
                                rx.select.group(rx.foreach(CURRENCIES, lambda c: rx.select.item(c, value=c))),
                                class_name="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-lg z-50",
                            ),
                            value=SettingsState.currency,
                            on_change=SettingsState.set_currency,
                        ),
                    ),
                    columns="1 md:3",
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
                        class_name="flex items-center px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg shadow-sm transition-colors",
                    ),
                    rx.button(
                        rx.icon("printer", size=18, class_name="mr-2"),
                        "Generate PDF Report",
                        on_click=SettingsState.generate_report_placeholder,
                        class_name="flex items-center px-4 py-2.5 bg-purple-600 hover:bg-purple-700 text-white font-medium rounded-lg shadow-sm transition-colors",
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
                        class_name="px-4 py-2 text-sm font-medium bg-white border border-slate-200 hover:bg-red-50 dark:bg-slate-800 dark:border-slate-700 dark:text-red-400 dark:hover:text-white-500 dark:hover:bg-red-900 rounded-lg transition-colors",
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
