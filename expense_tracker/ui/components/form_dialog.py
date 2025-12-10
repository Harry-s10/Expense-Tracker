from typing import Callable

import reflex as rx


def form_dialog(
    title: str,
    description: str,
    form_content: rx.Component,
    save_handler: Callable,
    close_handler: Callable,
    is_open: bool,
    set_is_open: Callable[[bool], None],
    is_editing: bool,
) -> rx.Component:
    """A reusable form dialog component."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(is_editing, f"Edit {title}", f"Add New {title}"),
                class_name="text-xl font-bold text-slate-900 dark:text-white mb-1",
            ),
            rx.dialog.description(
                description,
                class_name="text-sm text-slate-500 dark:text-slate-400 mb-6",
            ),
            form_content,
            rx.flex(
                rx.dialog.close(
                    rx.button(
                        "Cancel",
                        type="button",
                        on_click=close_handler,
                        class_name="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-600 dark:hover:bg-slate-700 transition-colors",
                    ),
                ),
                rx.button(
                    f"Save {title}",
                    on_click=save_handler,
                    class_name="ml-3 px-4 py-2 text-sm font-medium text-white bg-teal-600 rounded-lg hover:bg-teal-700 shadow-sm transition-all",
                ),
                justify="end",
                class_name="mt-8 pt-4 border-t border-slate-100 dark:border-slate-800",
            ),
            class_name="bg-white dark:bg-slate-900 p-6 rounded-xl shadow-2xl max-w-md w-full border border-slate-100 dark:border-slate-800",
        ),
        open=is_open,
        on_open_change=set_is_open,
    )
