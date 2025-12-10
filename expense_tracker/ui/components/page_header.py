import reflex as rx


def page_header(title: str, subtitle: str) -> rx.Component:
    """A reusable page header component."""
    return rx.box(
        rx.heading(title, class_name="text-3xl font-bold text-slate-900 dark:text-white tracking-tight"),
        rx.text(
            subtitle,
            class_name="text-sm text-slate-500 dark:text-slate-400 mt-1",
        ),
    )
