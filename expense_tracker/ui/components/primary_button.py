from typing import Callable, Optional

import reflex as rx


def primary_button(text: str, icon: Optional[str] = "plus", on_click: Optional[Callable] = None) -> rx.Component:
    """A reusable primary button component."""
    return rx.button(
        rx.icon(icon, size=18, class_name="mr-2"),
        text,
        on_click=on_click,
        class_name="inline-flex items-center px-4 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg shadow-sm transition-all hover:shadow-md active:scale-95",
    )
