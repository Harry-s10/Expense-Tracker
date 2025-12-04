Finance Tracker (Reflex + SQLite)

A personal finance dashboard built with Python, Reflex, and SQLite.

Project Structure

expense_tracker/models/: Database tables (SQLModel).

expense_tracker/core/: Business logic and CRUD services.

expense_tracker/ui/: Frontend components and pages.

data/: Persistent storage for SQLite (finance.db).

🚀 Quick Start (Local)

1. Prerequisites

Ensure you have uv installed:

curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh


2. Initialize the Database

You only need to do this once (or when you change models).

# Initialize Alembic
uv run reflex db init

# Create the migration script from your models
uv run reflex db makemigrations --message "Initial Schema"

# Apply the migration to create data/finance.db
uv run reflex db migrate


3. Run the App

uv run reflex run


Access the app at: http://localhost:3000

🐳 Docker Deployment

To run in a container (production mode):

docker-compose up --build


The database will persist in the data/ folder on your host machine.
