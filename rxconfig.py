from pathlib import Path

import reflex as rx

DATABASE_DIR = Path("data")
DATABASE_NAME = "finance.db"

if not DATABASE_DIR.exists():
    DATABASE_DIR.mkdir()


config = rx.Config(
    app_name="expense_tracker",
    db_url=f"sqlite:///{DATABASE_DIR}/{DATABASE_NAME}",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
    telemetry_enabled=False,
)
