import reflex as rx

config = rx.Config(
    app_name="expense_tracker",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)