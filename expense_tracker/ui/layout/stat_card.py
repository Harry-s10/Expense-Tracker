import reflex as rx


def stat_card(label: str, value: str, help_text: str, icon: str, color_scheme: str):
    """
    A modern stat card with an icon and trend indicator.
    """
    return rx.card(
        rx.hstack(
            rx.vstack(
                rx.text(label, size="2", weight="medium", color_scheme="gray"),
                rx.heading(value, size="7", weight="bold"),
                rx.text(help_text, size="1", color_scheme="gray"),
                align_items="start",
                spacing="1",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(icon, size=24, color=rx.color(color_scheme, 11)),
                width="48px",
                height="48px",
                border_radius="full",
                bg=rx.color(color_scheme, 3),
            ),
            width="100%",
            align_items="center",
        ),
        size="3",
        variant="surface",
    )
