import reflex as rx


def card_buttons(
    button1_name: str,
    button1_icon: str,
    button1_on_click,
    button2_name: str,
    button2_icon: str,
    button2_on_click,
):
    return rx.grid(
        rx.button(
            rx.icon(button1_icon, size=16),
            button1_name,
            on_click=button1_on_click,
            class_name="flex items-center justify-center gap-2 px-3 py-2 text-sm font-medium text-teal-700 bg-teal-50 hover:bg-teal-100 rounded-lg transition-colors w-full dark:bg-teal-900/20 dark:text-teal-300 dark:hover:bg-teal-900/50",
        ),
        rx.button(
            rx.icon(button2_icon, size=16),
            button2_name,
            on_click=button2_on_click,
            class_name="flex items-center justify-center px-3 py-2 text-sm font-medium text-red-700 bg-red-50 hover:bg-red-100 dark:bg-slate-900/20 dark:border-slate-700 dark:text-red-400 dark:hover:bg-red-900/50 rounded-lg transition-colors w-full",
        ),
        class_name="grid grid-cols-2 gap-4",
    )
