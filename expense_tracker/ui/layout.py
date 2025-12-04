import reflex as rx

from expense_tracker.ui.navbar import navbar
from expense_tracker.ui.sidebar import sidebar


def base_layout(child: rx.Component) -> rx.Component:
    """
    Wraps any page content with the Sidebar and Navbar.
    """
    return rx.hstack(
        sidebar(),
        rx.vstack(
            navbar(),
            rx.box(
                child,
                padding="6",
                width="100%",
                max_width="1200px",
                margin="0 auto",
                height="100%",
            ),
            width="100%",
            height="100vh",
            overflow_y="auto",
            bg=rx.color("gray", 1),
        ),
        spacing="0",
        height="100vh",
        width="100%",
    )
