from nicegui import ui
from app import database
from app.ui import create_landing_page, create_login_page, create_dashboard_page, create_analytics_page, create_blockchain_page
from app.services import get_model_status

# Initialize database
database.init_db()

# Define routes
@ui.page('/')
def landing():
    create_landing_page()

@ui.page('/login')
def login():
    create_login_page()

@ui.page('/dashboard')
def dashboard():
    create_dashboard_page()

@ui.page('/analytics')
def analytics():
    create_analytics_page()

@ui.page('/blockchain')
def blockchain():
    create_blockchain_page()

# Startup message
print("=" * 60)
print("🔒 ProofLedger - AI Blockchain Fraud Detection System")
print("=" * 60)
print(f"📁 Database: {database.DB_PATH}")
print("🌐 Starting web server at http://localhost:8080")
print("🔐 Login: admin@proofledger.com / admin123")
print("=" * 60)

# Run the application
if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title="ProofLedger - Fraud Detection System",
        port=8080,
        dark=True,
        reload=False
    )