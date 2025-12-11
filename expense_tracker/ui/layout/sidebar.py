import reflex as rx

from expense_tracker.state import SettingsState


def sidebar_item(text: str, icon: str, url: str) -> rx.Component:
    """A single navigation link styled with Tailwind."""
    is_active = rx.State.router.page.path == url
    return rx.link(
        rx.flex(
            rx.icon(
                icon,
                size=18,
                class_name=rx.cond(
                    is_active,
                    "text-teal-600 dark:text-teal-400",
                    "text-slate-500 group-hover:text-teal-600 dark:text-slate-400 dark:group-hover:text-teal-400 transition-colors",
                ),
            ),
            rx.text(
                text,
                class_name=rx.cond(
                    is_active,
                    "text-sm font-semibold text-teal-700 dark:text-teal-300",
                    "text-sm font-medium text-slate-700 group-hover:text-teal-700 dark:text-slate-300 dark:group-hover:text-teal-300 transition-colors",
                ),
            ),
            class_name="group flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-teal-50 dark:hover:bg-teal-900/20 transition-all duration-200 ease-in-out cursor-pointer",
        ),
        href=url,
        class_name="w-full no-underline",
    )


def sidebar_section_title(text: str) -> rx.Component:
    """
    Section headers (e.g. "PLANNING").
    """
    return rx.text(
        text, class_name="text-xs font-bold text-slate-400 dark:text-slate-500 uppercase tracking-wider px-3 mt-6 mb-2"
    )


def sidebar() -> rx.Component:
    """
    The main sidebar component.
    """
    return rx.flex(
        # 1. Header: Finance Management
        rx.flex(
            rx.box(
                rx.icon("wallet", size=20, class_name="text-white"),
                class_name="flex items-center justify-center w-8 h-8 bg-teal-600 rounded-lg shadow-sm shrink-0",
            ),
            rx.text("Finance Management", class_name="text-lg font-bold text-slate-800 dark:text-white tracking-tight"),
            class_name="flex items-center gap-3 px-4 py-6 shrink-0",
        ),
        # 2. Navigation Scroll Area
        rx.flex(
            rx.vstack(
                sidebar_section_title("DASHBOARD"),
                rx.foreach(SettingsState.dashboard_menu, lambda item: sidebar_item(item.name, item.icon, item.path)),
                sidebar_section_title("PLANNING"),
                rx.foreach(SettingsState.planning_menu, lambda item: sidebar_item(item.name, item.icon, item.path)),
                sidebar_section_title("SYSTEM"),
                rx.foreach(SettingsState.system_menu, lambda item: sidebar_item(item.name, item.icon, item.path)),
                class_name="w-full space-y-0.5",
            ),
            class_name="flex-1 overflow-y-auto px-2 scrollbar-thin scrollbar-thumb-slate-200 dark:scrollbar-thumb-slate-700",
        ),
        # 3. Footer: Theme Toggle & Profile
        rx.flex(
            # Theme Toggle Row
            rx.flex(
                rx.hstack(
                    rx.icon("sun-moon", size=16, class_name="text-slate-500 dark:text-slate-400"),
                    rx.text("Theme", class_name="text-sm font-medium text-slate-700 dark:text-slate-300"),
                    class_name="flex items-center gap-3",
                ),
                rx.color_mode.button(size="1"),
                class_name="flex items-center justify-between px-3 py-2 mb-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors",
            ),
            # User Profile
            rx.flex(
                rx.avatar(
                    fallback=SettingsState.user_inital,
                    size="2",
                    radius="full",
                    class_name="border border-slate-200 dark:border-slate-700",
                ),
                rx.text(SettingsState.user_name, class_name="text-sm font-semibold text-slate-800 dark:text-white"),
                class_name="flex items-center gap-3 pt-4 border-t border-slate-200 dark:border-slate-800",
            ),
            direction="column",
            class_name="p-4 bg-slate-50/50 dark:bg-slate-900/50 border-t border-slate-200 dark:border-slate-800 shrink-0",
        ),
        # Sidebar Container Styling
        direction="column",
        class_name="w-72 h-screen bg-white dark:bg-slate-950 border-r border-slate-200 dark:border-slate-800 sticky top-0 left-0 hidden md:flex shadow-sm z-50",
    )
