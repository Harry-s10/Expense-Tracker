import reflex as rx


def sidebar_item(text: str, icon: str, url: str) -> rx.Component:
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
            border_radius="md",
            _hover={"bg": rx.color("accent", 4), "color": rx.color("accent", 11)},
            transition="all 0.15s ease",
        ),
        href=url,
        width="100%",
        underline="none",
    )


def sidebar() -> rx.Component:
    return rx.vstack(
        # App Logo
        rx.hstack(
            rx.center(
                rx.icon("wallet", color="white", size=20),
                bg=rx.color("teal", 9),
                width="32px",
                height="32px",
                border_radius="md",
            ),
            rx.heading("Finance", size="5", weight="bold"),
            align_items="center",
            padding_x="4",
            padding_y="5",
            margin_bottom="2",
            width="100%",
        ),
        # Navigation
        rx.vstack(
            sidebar_item("Dashboard", "layout-dashboard", "/"),
            sidebar_item("Transactions", "arrow-right-left", "/transactions"),
            sidebar_item("Accounts", "landmark", "/accounts"),
            sidebar_item("Liabilities", "credit-card", "/liabilities"),
            sidebar_item("Subscriptions", "calendar-clock", "/subscriptions"),
            sidebar_item("Budget", "piggy-bank", "/budgets"),
            sidebar_item("Categories", "tag", "/categories"),
            spacing="1",
            width="100%",
            padding_x="3",
        ),
        rx.spacer(),
        rx.divider(color=rx.color("gray", 5)),
        # User Profile
        rx.hstack(
            rx.avatar(fallback="US", size="2", radius="full"),
            rx.vstack(
                rx.text("User", size="2", weight="bold"),
                rx.text("Pro Plan", size="1", color_scheme="gray"),
                spacing="0",
            ),
            padding="4",
            width="100%",
            align_items="center",
        ),
        # Sidebar Styling
        width="260px",
        height="100vh",
        bg=rx.color("gray", 2),
        border_right=f"1px solid {rx.color('gray', 4)}",
        # FIX: Ensure it is always displayed (removed conditional display)
        display="flex",
        position="sticky",
        top="0",
        left="0",
    )
