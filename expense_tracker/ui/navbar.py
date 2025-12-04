import reflex as rx


def navbar() -> rx.Component:
    return rx.hstack(
        rx.icon("menu", display=["block", "block", "none"]),
        rx.heading("Expense Tracker", size="4"),
        rx.spacer(),
        rx.menu.root(
            rx.menu.trigger(rx.icon_button(rx.icon("menu"), variant="ghost", size="3")),
            rx.menu.content(
                rx.menu.item("Settings", on_click=rx.window_alert("Settings clicked!")),
                rx.menu.separator(),
                rx.menu.item("Export Data"),
                rx.menu.item("Import Data"),
                rx.menu.separator(),
                rx.menu.item("Logout", color="red"),
            ),
        ),
        width="100%",
        padding="4",
        border_bottom=f"1px solid {rx.color('gray', 4)}",
        bg="white",
        align_items="center",
    )
