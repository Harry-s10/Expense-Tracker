import reflex as rx


def navbar() -> rx.Component:
    return rx.hstack(
        # Mobile Menu Toggle
        rx.icon("menu", display=["block", "block", "none"], cursor="pointer"),
        rx.heading("Expense Tracker", size="4", weight="bold"),
        rx.spacer(),
        # Theme Toggle & Settings
        rx.hstack(
            # Color Mode Toggle
            rx.color_mode.button(),
            rx.divider(orientation="vertical", height="20px"),
            # User Menu
            rx.menu.root(
                rx.menu.trigger(
                    rx.icon_button(
                        rx.icon("settings-2"),
                        variant="ghost",
                        size="3",
                        color_scheme="gray",
                    ),
                ),
                rx.menu.content(
                    # rx.menu.label("Settings"),
                    rx.menu.item("General", icon="settings"),
                    rx.menu.item("Export Data", icon="download"),
                    rx.menu.separator(),
                    rx.menu.item("Logout", icon="log-out", color="red"),
                ),
            ),
            spacing="3",
            align_items="center",
        ),
        width="100%",
        padding_x="6",
        padding_y="3",
        border_bottom=f"1px solid {rx.color('gray', 4)}",
        bg=rx.color("gray", 1),
        align_items="center",
        position="sticky",
        top="0",
        z_index="10",
    )
