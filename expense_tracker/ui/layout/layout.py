import reflex as rx

from expense_tracker.ui.layout.sidebar import sidebar


def base_layout(child: rx.Component) -> rx.Component:
    """
    Layout: [Sidebar] [Main Content]
    """
    return rx.theme(
        rx.flex(
            sidebar(),
            rx.box(child, class_name="flex-1 h-screen overflow-y-auto bg-slate-50 dark:bg-slate-900 p-8"),
            class_name="flex w-full h-screen overflow-hidden bg-slate-50 dark:bg-slate-900",
        ),
        accent_color="teal",
    )
