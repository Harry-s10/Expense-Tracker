import reflex as rx


def sidebar_item(text: str, icon: str, url: str) -> rx.Component:
    """
    A single navigation link in the sidebar
    """
    return rx.link(
        rx.hstack(
            rx.icon(icon, size=20),
            rx.text(text, size="3", weight="medium"),
            width="100%",
            padding_x="3",
            padding_y="2",
            align_items="center",
            spacing="3",
            color_scheme="gray",
            _hover={"bg": rx.color("gray", 3), "color": rx.color("accent", 11)},
            border_radius="md",
        ),
        href=url,
        width="100%",
        underline="none",
    )


def sidebar() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.icon("wallet", color=rx.color("teal", 9), size=28),
            rx.heading("Finance", size="6", weight="bold"),
            align_items="center",
            padding_x="4",
            padding_y="5",
            margin_bottom="4",
        ),
        rx.vstack(
            sidebar_item("Dashboard", "layout-dashboard", "/"),
            sidebar_item("Subscriptions", "calendar-clock", "/subscriptions"),
            sidebar_item("Budget", "piggy-bank", "/budget"),
            sidebar_item("Transactions", "arrow-right-left", "/transactions"),
            sidebar_item("Accounts", "landmark", "/accounts"),
            sidebar_item("Liabilities", "credit-card", "/liabilities"),
            sidebar_item("Categories", "tag", "/categories"),
            spacing="1",
            width="100%",
        ),
        rx.spacer(),
        rx.divider(),
        rx.box(rx.text("v1.0.0", size="1", color="gray", align="center"), padding="4", width="100%"),
        width="250px",
        height="100vh",
        bg=rx.color("gray", 2),
        display=["none", "none", "flex"],
        position="sticky",
        top="0",
        left="0",
    )
