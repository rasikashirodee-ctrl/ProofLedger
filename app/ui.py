"""
ProofLedger - AI Blockchain Fraud Detection System
Modern, futuristic NiceGUI interface with glass morphism, neon glow, and 3D effects.
"""

from nicegui import ui, app
import plotly.graph_objects as go
import plotly.express as px
from app import services
from app.database import get_all_transactions, get_all_alerts, get_all_blocks, clear_all_data
from app.config import FRAUD_THRESHOLD, REVIEW_THRESHOLD

# Global state
logged_in = False


# ============================================================
# GLOBAL STYLES — injected once, applied across every page
# ============================================================
def inject_global_styles():
    """Inject futuristic dark theme, gradients, glass morphism, neon glow."""
    ui.add_head_html('''
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Inter:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
    ''')

    ui.add_css('''
    /* ============ ROOT THEME ============ */
    :root {
        --pl-bg: #0A0E27;
        --pl-bg-2: #0F1438;
        --pl-purple: #8B5CF6;
        --pl-blue: #3B82F6;
        --pl-cyan: #06B6D4;
        --pl-pink: #EC4899;
        --pl-green: #10B981;
        --pl-red: #EF4444;
        --pl-orange: #F59E0B;
        --pl-text: #E5E7EB;
        --pl-text-dim: #9CA3AF;
        --pl-glass: rgba(255, 255, 255, 0.05);
        --pl-glass-border: rgba(139, 92, 246, 0.25);
        --pl-gradient: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 100%);
        --pl-gradient-hover: linear-gradient(135deg, #A78BFA 0%, #60A5FA 100%);
        --pl-glow-purple: 0 0 20px rgba(139, 92, 246, 0.5);
        --pl-glow-blue: 0 0 20px rgba(59, 130, 246, 0.5);
    }

    /* ============ GLOBAL ============ */
    html, body, .nicegui-content {
        background: radial-gradient(ellipse at top, #1a1f4e 0%, #0A0E27 50%, #050818 100%) !important;
        color: var(--pl-text) !important;
        font-family: 'Inter', sans-serif !important;
        min-height: 100vh;
    }

    body::before {
        content: '';
        position: fixed;
        inset: 0;
        background-image:
            radial-gradient(circle at 20% 30%, rgba(139, 92, 246, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 80% 70%, rgba(59, 130, 246, 0.15) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }

    .nicegui-content { position: relative; z-index: 1; }

    /* ============ TYPOGRAPHY ============ */
    .font-display { font-family: 'Orbitron', sans-serif !important; letter-spacing: 0.05em; }
    .font-mono { font-family: 'Space Mono', monospace !important; }

    .pl-title {
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 900;
        background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 50%, #06B6D4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 0.05em;
    }

    .pl-subtitle {
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 700;
        color: #F3F4F6;
        letter-spacing: 0.04em;
    }

    /* ============ GLASS CARDS ============ */
    .pl-glass {
        background: rgba(20, 25, 60, 0.45) !important;
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        border: 1px solid rgba(139, 92, 246, 0.2) !important;
        border-radius: 20px !important;
        box-shadow:
            0 8px 32px rgba(0, 0, 0, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 0.08);
        transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
        animation: pl-fade-in 0.6s ease-out;
    }

    .pl-glass-hover:hover {
        transform: translateY(-6px) scale(1.02);
        border-color: rgba(139, 92, 246, 0.6) !important;
        box-shadow:
            0 20px 50px rgba(139, 92, 246, 0.3),
            0 0 40px rgba(59, 130, 246, 0.2),
            inset 0 1px 0 rgba(255, 255, 255, 0.15);
    }

    /* ============ KPI CARDS ============ */
    .pl-kpi {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.12), rgba(59, 130, 246, 0.08)) !important;
        backdrop-filter: blur(16px);
        border: 1px solid rgba(139, 92, 246, 0.25) !important;
        border-radius: 18px !important;
        padding: 20px !important;
        position: relative;
        overflow: hidden;
        transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
        animation: pl-fade-in 0.6s ease-out backwards;
    }

    .pl-kpi::before {
        content: '';
        position: absolute;
        top: 0; left: -100%;
        width: 100%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        transition: left 0.6s ease;
    }

    .pl-kpi:hover {
        transform: translateY(-8px) scale(1.03);
        border-color: rgba(139, 92, 246, 0.8) !important;
        box-shadow: 0 20px 40px rgba(139, 92, 246, 0.35), 0 0 30px rgba(59, 130, 246, 0.25);
    }
    .pl-kpi:hover::before { left: 100%; }

    .pl-kpi-label {
        font-family: 'Inter', sans-serif;
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: var(--pl-text-dim);
    }

    .pl-kpi-value {
        font-family: 'Space Mono', monospace !important;
        font-size: 2.25rem;
        font-weight: 700;
        background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-top: 4px;
    }

    /* ============ BUTTONS ============ */
    .pl-btn-primary {
        background: var(--pl-gradient) !important;
        color: white !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4) !important;
        transition: all 0.3s ease !important;
    }
    .pl-btn-primary:hover {
        transform: translateY(-2px) scale(1.03);
        box-shadow: 0 8px 30px rgba(139, 92, 246, 0.6), 0 0 25px rgba(59, 130, 246, 0.4) !important;
        background: var(--pl-gradient-hover) !important;
    }

    .pl-btn-ghost {
        background: rgba(139, 92, 246, 0.08) !important;
        color: var(--pl-text) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        border-radius: 10px !important;
        transition: all 0.3s ease !important;
    }
    .pl-btn-ghost:hover {
        background: rgba(139, 92, 246, 0.2) !important;
        border-color: rgba(139, 92, 246, 0.8) !important;
        box-shadow: 0 0 20px rgba(139, 92, 246, 0.4) !important;
    }

    /* ============ INPUTS ============ */
    .pl-input .q-field__control {
        background: rgba(10, 14, 39, 0.6) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(139, 92, 246, 0.25);
        transition: all 0.3s ease;
    }
    .pl-input .q-field__control:hover {
        border-color: rgba(139, 92, 246, 0.5);
    }
    .pl-input.q-field--focused .q-field__control {
        border-color: var(--pl-purple) !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2), 0 0 20px rgba(139, 92, 246, 0.3);
    }
    .pl-input input, .pl-input .q-field__native, .pl-input .q-field__label {
        color: var(--pl-text) !important;
    }
    .pl-input .q-field__label { color: var(--pl-text-dim) !important; }

    /* ============ HEADER / SIDEBAR ============ */
    .pl-header {
        background: rgba(10, 14, 39, 0.85) !important;
        backdrop-filter: blur(20px);
        border-bottom: 1px solid rgba(139, 92, 246, 0.25);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }

    .pl-nav-btn {
        color: var(--pl-text) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        padding: 8px 16px !important;
        border-radius: 10px !important;
        transition: all 0.3s ease !important;
    }
    .pl-nav-btn:hover {
        background: rgba(139, 92, 246, 0.15) !important;
        color: #A78BFA !important;
        text-shadow: 0 0 10px rgba(139, 92, 246, 0.6);
    }

    /* ============ BADGES ============ */
    .pl-badge {
        display: inline-flex;
        align-items: center;
        padding: 6px 14px;
        border-radius: 999px;
        font-family: 'Orbitron', sans-serif;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }
    .pl-badge-fraud {
        background: rgba(239, 68, 68, 0.15);
        color: #FCA5A5;
        border: 1px solid rgba(239, 68, 68, 0.5);
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.3);
    }
    .pl-badge-review {
        background: rgba(245, 158, 11, 0.15);
        color: #FCD34D;
        border: 1px solid rgba(245, 158, 11, 0.5);
        box-shadow: 0 0 15px rgba(245, 158, 11, 0.3);
    }
    .pl-badge-legit {
        background: rgba(16, 185, 129, 0.15);
        color: #6EE7B7;
        border: 1px solid rgba(16, 185, 129, 0.5);
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.3);
    }

    /* ============ TABLES ============ */
    .pl-table {
        background: rgba(20, 25, 60, 0.4) !important;
        backdrop-filter: blur(12px);
        border-radius: 16px !important;
        border: 1px solid rgba(139, 92, 246, 0.2);
        overflow: hidden;
    }
    .pl-table .q-table__top, .pl-table thead tr {
        background: rgba(139, 92, 246, 0.1) !important;
    }
    .pl-table th {
        color: #A78BFA !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.7rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.1em !important;
    }
    .pl-table td {
        color: var(--pl-text) !important;
        font-family: 'Inter', sans-serif !important;
        border-color: rgba(139, 92, 246, 0.1) !important;
    }
    .pl-table tbody tr:hover {
        background: rgba(139, 92, 246, 0.08) !important;
    }

    /* ============ TABS ============ */
    .pl-tabs .q-tab {
        color: var(--pl-text-dim) !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase;
    }
    .pl-tabs .q-tab--active {
        color: #A78BFA !important;
        text-shadow: 0 0 10px rgba(139, 92, 246, 0.6);
    }
    .pl-tabs .q-tab__indicator {
        background: var(--pl-gradient) !important;
        height: 3px !important;
        border-radius: 3px;
        box-shadow: 0 0 10px rgba(139, 92, 246, 0.6);
    }

    /* ============ PROGRESS ============ */
    .pl-progress .q-linear-progress__track {
        background: rgba(139, 92, 246, 0.15) !important;
    }
    .pl-progress .q-linear-progress__model {
        background: var(--pl-gradient) !important;
        box-shadow: 0 0 15px rgba(139, 92, 246, 0.6);
    }

    /* ============ HASH PILL ============ */
    .pl-hash {
        font-family: 'Space Mono', monospace !important;
        background: rgba(139, 92, 246, 0.12);
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        color: #C4B5FD;
        border: 1px solid rgba(139, 92, 246, 0.2);
    }

    /* ============ FEATURE CARD ============ */
    .pl-feature {
        background: rgba(20, 25, 60, 0.5) !important;
        backdrop-filter: blur(16px);
        border: 1px solid rgba(139, 92, 246, 0.2) !important;
        border-radius: 18px !important;
        padding: 24px !important;
        transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
        cursor: default;
    }
    .pl-feature:hover {
        transform: translateY(-8px) scale(1.04);
        border-color: rgba(139, 92, 246, 0.7) !important;
        box-shadow:
            0 20px 50px rgba(139, 92, 246, 0.35),
            0 0 30px rgba(59, 130, 246, 0.25);
    }
    .pl-feature-icon {
        font-size: 2.5rem;
        filter: drop-shadow(0 0 8px rgba(139, 92, 246, 0.6));
    }

    /* ============ HERO ============ */
    .pl-hero-title {
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 900;
        font-size: clamp(2.5rem, 6vw, 5rem);
        line-height: 1.1;
        background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 50%, #06B6D4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        letter-spacing: 0.05em;
        animation: pl-glow-pulse 3s ease-in-out infinite;
    }

    /* ============ ANIMATIONS ============ */
    @keyframes pl-fade-in {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pl-glow-pulse {
        0%, 100% { filter: drop-shadow(0 0 20px rgba(139, 92, 246, 0.5)); }
        50% { filter: drop-shadow(0 0 40px rgba(59, 130, 246, 0.7)); }
    }
    @keyframes pl-float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }

    .pl-float { animation: pl-float 4s ease-in-out infinite; }

    /* ============ RESPONSIVE ============ */
    @media (max-width: 768px) {
        .pl-kpi-value { font-size: 1.5rem; }
        .pl-hero-title { font-size: 2.5rem; }
    }

    /* Separator */
    .pl-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(139, 92, 246, 0.5), transparent);
        border: none;
        margin: 16px 0;
    }
    ''')


# ============================================================
# REUSABLE HEADER
# ============================================================
def page_header(title: str, show_nav: bool = True):
    with ui.header().classes('pl-header').style('padding: 12px 24px;'):
        with ui.row().classes('w-full justify-between items-center no-wrap'):
            with ui.row().classes('items-center gap-3 no-wrap'):
                ui.label('🔒').classes('text-3xl').style('filter: drop-shadow(0 0 10px rgba(139,92,246,0.6));')
                ui.label(title).classes('pl-subtitle text-xl md:text-2xl')
            if show_nav:
                with ui.row().classes('gap-1 items-center'):
                    ui.button('🏠 Dashboard', on_click=lambda: ui.navigate.to('/dashboard')).props('flat').classes('pl-nav-btn')
                    ui.button('📊 Analytics', on_click=lambda: ui.navigate.to('/analytics')).props('flat').classes('pl-nav-btn')
                    ui.button('🔗 Blockchain', on_click=lambda: ui.navigate.to('/blockchain')).props('flat').classes('pl-nav-btn')
                    ui.button('🚪 Logout', on_click=lambda: logout()).props('flat').classes('pl-nav-btn')


# ============================================================
# LANDING PAGE
# ============================================================
def create_landing_page():
    ui.page_title("ProofLedger - AI Blockchain Fraud Detection")
    inject_global_styles()

    with ui.column().classes('w-full items-center').style('min-height: 100vh; padding: 60px 20px;'):
        # Badge
        with ui.element('div').classes('pl-badge pl-badge-legit pl-float').style('margin-bottom: 24px;'):
            ui.label('✦ NEXT-GEN FRAUD DETECTION')

        # Hero
        ui.label('PROOFLEDGER').classes('pl-hero-title')
        ui.label('AI-Blockchain Fraud Detection & Auditability System').classes(
            'text-lg md:text-2xl text-center mt-4'
        ).style('color: #9CA3AF; max-width: 720px; font-family: Inter;')

        # CTA
        with ui.row().classes('gap-4 mt-10'):
            ui.button('🔐 Launch Dashboard',
                      on_click=lambda: ui.navigate.to('/login')).classes('pl-btn-primary')
            ui.button('📖 Learn More').classes('pl-btn-ghost').style('padding: 12px 28px;')

        # Features grid
        ui.label('CORE CAPABILITIES').classes('pl-subtitle text-center mt-20 mb-8').style(
            'color: #A78BFA; font-size: 0.85rem; letter-spacing: 0.3em;'
        )

        features = [
            ('🤖', 'AI Fraud Detection', 'RandomForest + IsolationForest ensemble for hybrid anomaly scoring.'),
            ('🔗', 'Blockchain Audit Trail', 'SHA-256 hashing with RSA digital signatures for tamper-proof records.'),
            ('📊', 'Real-time Analytics', 'Interactive dashboards with live fraud-rate metrics and trends.'),
            ('🔍', 'XAI Explanations', 'SHAP-powered feature importance to explain every decision.'),
            ('📁', 'Data Export', 'Export full transaction and ledger history as CSV or JSON.'),
            ('✅', 'Chain Verification', 'One-click cryptographic verification of the entire ledger.'),
        ]
        with ui.grid(columns=3).classes('gap-6 w-full').style('max-width: 1200px;'):
            for icon, title, desc in features:
                with ui.element('div').classes('pl-feature'):
                    ui.label(icon).classes('pl-feature-icon')
                    ui.label(title).classes('pl-subtitle text-lg mt-3').style('color: #F3F4F6;')
                    ui.label(desc).classes('text-sm mt-2').style('color: #9CA3AF; line-height: 1.6;')


# ============================================================
# LOGIN PAGE
# ============================================================
def create_login_page():
    ui.page_title("Login - ProofLedger")
    inject_global_styles()

    with ui.column().classes('w-full items-center justify-center').style('min-height: 100vh; padding: 20px;'):
        with ui.element('div').classes('pl-glass pl-glass-hover').style('width: 100%; max-width: 440px; padding: 48px;'):
            ui.label('🔒').classes('text-5xl text-center w-full pl-float').style('display:block;')
            ui.label('ADMIN LOGIN').classes('pl-title text-3xl text-center w-full mt-3').style('display:block;')
            ui.label('Secure access to the ProofLedger control center').classes(
                'text-center w-full mt-2'
            ).style('color: #9CA3AF; font-size: 0.9rem; display:block;')

            ui.element('hr').classes('pl-divider').style('margin: 24px 0;')

            email = ui.input('Email', value='admin@proofledger.com').classes('pl-input w-full').props('outlined dark')
            password = ui.input('Password', password=True, password_toggle_button=True,
                                value='admin123').classes('pl-input w-full mt-4').props('outlined dark')

            def do_login():
                if email.value == 'admin@proofledger.com' and password.value == 'admin123':
                    global logged_in
                    logged_in = True
                    ui.navigate.to('/dashboard')
                else:
                    ui.notify('Invalid credentials! Use admin@proofledger.com / admin123', type='negative')

            ui.button('🔓 LOGIN', on_click=do_login).classes('pl-btn-primary w-full mt-6')

            ui.label('Demo: admin@proofledger.com / admin123').classes(
                'text-xs text-center w-full mt-6 font-mono'
            ).style('color: #6B7280; display:block;')


# ============================================================
# DASHBOARD
# ============================================================
def create_dashboard_page():
    if not logged_in:
        ui.navigate.to('/login')
        return

    ui.page_title("Dashboard - ProofLedger")
    inject_global_styles()
    page_header('ProofLedger Dashboard')

    with ui.column().classes('w-full').style('padding: 32px; gap: 24px;'):
        # Section title
        ui.label('SYSTEM OVERVIEW').classes('pl-subtitle').style(
            'color: #A78BFA; font-size: 0.8rem; letter-spacing: 0.3em;'
        )

        stats = services.get_dashboard_stats()
        kpis = [
            ('Total Transactions', stats['total_transactions']),
            ('Fraud Detected', stats['fraud_count']),
            ('Legitimate', stats['legitimate_count']),
            ('Blockchain Blocks', stats['block_count']),
            ('Open Alerts', stats['open_alerts']),
            ('Fraud Rate', f"{stats['fraud_rate']:.1f}%"),
        ]

        with ui.grid(columns=3).classes('w-full gap-4').style('grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));'):
            for i, (label, value) in enumerate(kpis):
                with ui.element('div').classes('pl-kpi').style(f'animation-delay: {i * 0.08}s;'):
                    ui.label(label).classes('pl-kpi-label')
                    ui.label(str(value)).classes('pl-kpi-value')

        # Tabs
        with ui.element('div').classes('pl-glass w-full').style('padding: 24px; margin-top: 16px;'):
            with ui.tabs().classes('pl-tabs w-full') as tabs:
                ui.tab('Submit Transaction', icon='send')
                ui.tab('Recent Transactions', icon='list')
                ui.tab('Fraud Alerts', icon='warning')

            with ui.tab_panels(tabs, value='Submit Transaction').classes('w-full').style('background: transparent;'):

                # ----- SUBMIT -----
                with ui.tab_panel('Submit Transaction').style('background: transparent;'):
                    ui.label('TRANSACTION ANALYSIS').classes('pl-subtitle mt-2').style(
                        'color: #A78BFA; font-size: 0.8rem; letter-spacing: 0.3em;'
                    )
                    ui.label('Submit a transaction for real-time AI fraud scoring').classes('mt-1').style('color: #9CA3AF;')

                    with ui.grid(columns=2).classes('w-full gap-4 mt-4').style('grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));'):
                        txn_id = ui.input('Transaction ID (optional)', placeholder='Auto-generated if empty').classes('pl-input').props('outlined dark')
                        amount = ui.number('Amount ($)', min=0, max=100000, value=100).classes('pl-input').props('outlined dark')
                        txn_type = ui.select(
                            ['Online Shopping', 'ATM Withdrawal', 'International Transfer', 'Bill Payment'],
                            label='Transaction Type',
                            value='Online Shopping'
                        ).classes('pl-input').props('outlined dark')
                        location = ui.input('Location', placeholder='City, Country', value='New York, USA').classes('pl-input').props('outlined dark')
                        device_id = ui.input('Device ID', placeholder='Device identifier', value='DEV-12345').classes('pl-input').props('outlined dark')

                    result_card = ui.element('div').classes('pl-glass w-full').style('margin-top: 20px; padding: 24px; display: none;')

                    def analyze():
                        txn_data = {
                            'txn_id': txn_id.value if txn_id.value else None,
                            'amount': amount.value,
                            'txn_type': txn_type.value,
                            'location': location.value,
                            'device_id': device_id.value,
                        }
                        result = services.process_transaction(txn_data)

                        if result['success']:
                            result_card.style('display: block;')
                            result_card.clear()

                            with result_card:
                                badge_cls = 'pl-badge-fraud' if result['decision'] == 'FRAUD' else (
                                    'pl-badge-review' if result['decision'] == 'REVIEW' else 'pl-badge-legit'
                                )
                                with ui.row().classes('items-center justify-between w-full'):
                                    ui.label('ANALYSIS RESULT').classes('pl-subtitle').style(
                                        'color: #A78BFA; font-size: 0.75rem; letter-spacing: 0.3em;'
                                    )
                                    with ui.element('div').classes(f'pl-badge {badge_cls}'):
                                        ui.label(f"● {result['decision']}")

                                ui.label(f"{result['fraud_score']:.1%}").classes('font-mono mt-3').style(
                                    'font-size: 3rem; font-weight: 700; background: linear-gradient(135deg, #8B5CF6, #3B82F6); '
                                    '-webkit-background-clip: text; -webkit-text-fill-color: transparent;'
                                )
                                ui.label('Fraud Probability Score').style('color: #9CA3AF; font-size: 0.85rem;')

                                ui.linear_progress(value=result['fraud_score']).classes('pl-progress w-full mt-3')

                                with ui.grid(columns=2).classes('gap-3 mt-5 w-full'):
                                    for k, v in [
                                        ('ML Score', f"{result['ml_score']:.2%}"),
                                        ('Rule Score', f"{result['rule_score']:.2%}"),
                                        ('Transaction ID', result['txn_id']),
                                    ]:
                                        with ui.element('div').style(
                                            'background: rgba(139,92,246,0.08); padding: 12px 16px; '
                                            'border-radius: 10px; border: 1px solid rgba(139,92,246,0.15);'
                                        ):
                                            ui.label(k).classes('pl-kpi-label')
                                            ui.label(str(v)).classes('font-mono mt-1').style('color: #E5E7EB; font-size: 0.95rem;')

                                ui.label('🔍 AI EXPLANATION').classes('pl-subtitle mt-5').style(
                                    'color: #A78BFA; font-size: 0.75rem; letter-spacing: 0.3em;'
                                )
                                ui.label(result['explanation']).classes('mt-2').style('color: #D1D5DB; line-height: 1.6;')

                                if result['top_factors']:
                                    ui.label('Top Risk Factors').classes('pl-subtitle mt-4').style('font-size: 0.8rem;')
                                    for factor in result['top_factors'][:3]:
                                        ui.label(f"▸ {factor}").classes('mt-1').style('color: #FCD34D; font-size: 0.9rem;')

                                if result['decision'] in ['FRAUD', 'REVIEW']:
                                    ui.notify(f"⚠️ Alert created: {result['alert_id']}", type='warning')
                                    if result['block']:
                                        with ui.element('div').classes('pl-badge pl-badge-legit mt-4'):
                                            ui.label(f"✅ Blockchain Block #{result['block']['index']} created")

                            ui.notify(f"Transaction processed: {result['decision']}",
                                      type='positive' if result['decision'] == 'LEGITIMATE' else 'warning')
                        else:
                            ui.notify(f"Error: {result['error']}", type='negative')

                    ui.button('🔍 ANALYZE TRANSACTION', on_click=analyze).classes('pl-btn-primary w-full mt-5')

                # ----- RECENT -----
                with ui.tab_panel('Recent Transactions').style('background: transparent;'):
                    transactions = get_all_transactions(limit=50)
                    columns = [
                        {'name': 'txn_id', 'label': 'Transaction ID', 'field': 'txn_id', 'align': 'left'},
                        {'name': 'amount', 'label': 'Amount', 'field': 'amount'},
                        {'name': 'txn_type', 'label': 'Type', 'field': 'txn_type'},
                        {'name': 'fraud_score', 'label': 'Fraud Score', 'field': 'fraud_score'},
                        {'name': 'decision', 'label': 'Decision', 'field': 'decision'},
                        {'name': 'created_at', 'label': 'Time', 'field': 'created_at'},
                    ]
                    rows = [{
                        'txn_id': t[1],
                        'amount': f"${t[2]:,.2f}",
                        'txn_type': t[3],
                        'fraud_score': f"{t[7]:.1%}" if t[7] else 'N/A',
                        'decision': t[8],
                        'created_at': t[9],
                    } for t in transactions]
                    ui.table(columns=columns, rows=rows, row_key='txn_id').classes('pl-table w-full mt-4').props('dark flat')

                # ----- ALERTS -----
                with ui.tab_panel('Fraud Alerts').style('background: transparent;'):
                    alerts = get_all_alerts(limit=50)
                    columns = [
                        {'name': 'case_id', 'label': 'Case ID', 'field': 'case_id', 'align': 'left'},
                        {'name': 'txn_id', 'label': 'Transaction ID', 'field': 'txn_id'},
                        {'name': 'fraud_score', 'label': 'Score', 'field': 'fraud_score'},
                        {'name': 'severity', 'label': 'Severity', 'field': 'severity'},
                        {'name': 'explanation', 'label': 'Explanation', 'field': 'explanation'},
                        {'name': 'created_at', 'label': 'Time', 'field': 'created_at'},
                    ]
                    rows = [{
                        'case_id': a[1],
                        'txn_id': a[2],
                        'fraud_score': f"{a[3]:.1%}",
                        'severity': a[4],
                        'explanation': a[5][:50] + '...',
                        'created_at': a[8],
                    } for a in alerts]
                    ui.table(columns=columns, rows=rows, row_key='case_id').classes('pl-table w-full mt-4').props('dark flat')


# ============================================================
# ANALYTICS
# ============================================================
def create_analytics_page():
    if not logged_in:
        ui.navigate.to('/login')
        return

    ui.page_title("Analytics - ProofLedger")
    inject_global_styles()
    page_header('Analytics Dashboard')

    with ui.column().classes('w-full').style('padding: 32px; gap: 20px;'):
        ui.label('DATA INSIGHTS').classes('pl-subtitle').style(
            'color: #A78BFA; font-size: 0.8rem; letter-spacing: 0.3em;'
        )

        transactions = get_all_transactions(limit=1000)

        if len(transactions) > 0:
            decisions = [txn[8] for txn in transactions]
            amounts = [txn[2] for txn in transactions]
            fraud_scores = [txn[7] for txn in transactions if txn[7] is not None]

            from collections import Counter
            decision_counts = Counter(decisions)

            plotly_layout = dict(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Inter, sans-serif', color='#E5E7EB'),
                colorway=['#8B5CF6', '#3B82F6', '#06B6D4', '#EC4899', '#F59E0B', '#10B981'],
            )

            # Pie chart
            with ui.element('div').classes('pl-glass w-full').style('padding: 20px;'):
                fig1 = go.Figure(data=[go.Pie(
                    labels=list(decision_counts.keys()),
                    values=list(decision_counts.values()),
                    hole=.5,
                    marker=dict(colors=['#EF4444', '#F59E0B', '#10B981']),
                )])
                fig1.update_layout(title="Transaction Decisions Distribution", **plotly_layout)
                ui.plotly(fig1).classes('w-full').style('height: 400px;')

            # Histogram
            if fraud_scores:
                with ui.element('div').classes('pl-glass w-full').style('padding: 20px;'):
                    fig2 = go.Figure(data=[go.Histogram(x=fraud_scores, nbinsx=20, marker=dict(color='#8B5CF6'))])
                    fig2.update_layout(title="Fraud Score Distribution",
                                       xaxis_title="Fraud Score", yaxis_title="Count", **plotly_layout)
                    ui.plotly(fig2).classes('w-full').style('height: 400px;')

            # Box plot
            import pandas as pd
            df = pd.DataFrame([(txn[2], txn[8]) for txn in transactions], columns=['amount', 'decision'])
            with ui.element('div').classes('pl-glass w-full').style('padding: 20px;'):
                fig3 = px.box(df, x='decision', y='amount', title='Transaction Amounts by Decision',
                              color='decision',
                              color_discrete_map={'FRAUD': '#EF4444', 'REVIEW': '#F59E0B', 'LEGITIMATE': '#10B981'})
                fig3.update_layout(**plotly_layout)
                ui.plotly(fig3).classes('w-full').style('height: 400px;')

            # Metrics
            with ui.element('div').classes('pl-glass w-full').style('padding: 24px;'):
                ui.label('📈 PERFORMANCE METRICS').classes('pl-subtitle').style(
                    'color: #A78BFA; font-size: 0.8rem; letter-spacing: 0.3em;'
                )
                fraud_count = sum(1 for d in decisions if d == 'FRAUD')
                review_count = sum(1 for d in decisions if d == 'REVIEW')
                legit_count = sum(1 for d in decisions if d == 'LEGITIMATE')

                with ui.grid(columns=3).classes('gap-4 mt-4'):
                    for label, val, color in [
                        ('Fraud Rate', f"{(fraud_count/len(decisions)*100):.1f}%", '#EF4444'),
                        ('Review Rate', f"{(review_count/len(decisions)*100):.1f}%", '#F59E0B'),
                        ('Legit Rate', f"{(legit_count/len(decisions)*100):.1f}%", '#10B981'),
                    ]:
                        with ui.element('div').classes('pl-kpi'):
                            ui.label(label).classes('pl-kpi-label')
                            ui.label(val).classes('font-mono').style(
                                f'font-size: 2rem; font-weight: 700; color: {color}; '
                                f'text-shadow: 0 0 20px {color}80; margin-top: 4px;'
                            )
        else:
            with ui.element('div').classes('pl-glass w-full').style('padding: 60px; text-align: center;'):
                ui.label('📊').classes('text-6xl pl-float').style('display:block;')
                ui.label('No Transaction Data Yet').classes('pl-subtitle text-xl mt-4').style('display:block;')
                ui.label('Submit some transactions from the dashboard to see analytics here.').style(
                    'color: #9CA3AF; margin-top: 8px;'
                )


# ============================================================
# BLOCKCHAIN
# ============================================================
def create_blockchain_page():
    if not logged_in:
        ui.navigate.to('/login')
        return

    ui.page_title("Blockchain - ProofLedger")
    inject_global_styles()
    page_header('Blockchain Ledger')

    with ui.column().classes('w-full').style('padding: 32px; gap: 20px;'):
        ui.label('IMMUTABLE AUDIT TRAIL').classes('pl-subtitle').style(
            'color: #A78BFA; font-size: 0.8rem; letter-spacing: 0.3em;'
        )

        # Action bar
        with ui.element('div').classes('pl-glass w-full').style('padding: 20px;'):
            with ui.row().classes('w-full justify-between items-center gap-3'):
                ui.label('Cryptographic verification and export tools').style('color: #9CA3AF;')
                with ui.row().classes('gap-3'):
                    def verify_chain():
                        is_valid, message = services.verify_blockchain()
                        if is_valid:
                            ui.notify(f"✅ {message}", type='positive')
                        else:
                            ui.notify(f"❌ {message}", type='negative')

                    def export_ledger():
                        from app.blockchain import ledger
                        export_data = ledger.export_ledger_json()
                        import os
                        os.makedirs('exports', exist_ok=True)
                        with open('exports/ledger_export.json', 'w') as f:
                            f.write(export_data)
                        ui.notify('Ledger exported to exports/ledger_export.json', type='positive')

                    ui.button('🔍 VERIFY CHAIN', on_click=verify_chain).classes('pl-btn-primary')
                    ui.button('📥 EXPORT JSON', on_click=export_ledger).classes('pl-btn-ghost').style('padding: 12px 24px;')

        blocks = get_all_blocks()

        if blocks:
            # Block cards (visually richer than a plain table)
            for block in blocks:
                import json
                block_data = json.loads(block[8]) if block[8] else {}
                decision = block_data.get('decision', 'N/A')
                badge_cls = 'pl-badge-fraud' if decision == 'FRAUD' else (
                    'pl-badge-review' if decision == 'REVIEW' else 'pl-badge-legit'
                )

                with ui.element('div').classes('pl-glass pl-glass-hover w-full').style('padding: 20px;'):
                    with ui.row().classes('w-full justify-between items-start no-wrap gap-4'):
                        with ui.column().classes('gap-2').style('flex: 1; min-width: 0;'):
                            with ui.row().classes('items-center gap-3'):
                                ui.label(f"BLOCK #{block[0]}").classes('pl-title').style('font-size: 1.5rem;')
                                with ui.element('div').classes(f'pl-badge {badge_cls}'):
                                    ui.label(f"● {decision}")

                            with ui.row().classes('items-center gap-2 mt-2 flex-wrap'):
                                ui.label('TXN:').style('color: #9CA3AF; font-size: 0.75rem; font-family: Orbitron;')
                                ui.label(block[1]).classes('pl-hash')

                            with ui.row().classes('items-center gap-2 mt-1 flex-wrap'):
                                ui.label('PREV:').style('color: #9CA3AF; font-size: 0.75rem; font-family: Orbitron;')
                                prev_hash = block[2] if block[2] else 'N/A'
                                ui.label(prev_hash[:24] + '...' if len(prev_hash) > 24 else prev_hash).classes('pl-hash')

                                def copy_to_clipboard(text=prev_hash):
                                    ui.run_javascript(f'navigator.clipboard.writeText("{text}")')
                                    ui.notify('Hash copied to clipboard', type='positive')
                                ui.button(icon='content_copy', on_click=copy_to_clipboard).props('flat dense round').classes('pl-nav-btn')

                            with ui.row().classes('items-center gap-2 mt-1 flex-wrap'):
                                ui.label('HASH:').style('color: #9CA3AF; font-size: 0.75rem; font-family: Orbitron;')
                                curr_hash = block[3] if block[3] else 'N/A'
                                ui.label(curr_hash[:24] + '...' if len(curr_hash) > 24 else curr_hash).classes('pl-hash')

                                def copy_curr(text=curr_hash):
                                    ui.run_javascript(f'navigator.clipboard.writeText("{text}")')
                                    ui.notify('Hash copied to clipboard', type='positive')
                                ui.button(icon='content_copy', on_click=copy_curr).props('flat dense round').classes('pl-nav-btn')

                        with ui.column().classes('items-end gap-1').style('min-width: 180px;'):
                            ui.label('SIGNER').classes('pl-kpi-label')
                            ui.label(str(block[6])).classes('font-mono').style('color: #C4B5FD; font-size: 0.85rem;')
                            ui.label('TIMESTAMP').classes('pl-kpi-label mt-2')
                            ui.label(block[5][:19] if block[5] else 'N/A').classes('font-mono').style('color: #E5E7EB; font-size: 0.8rem;')

            # Genesis info
            with ui.element('div').classes('pl-glass w-full').style(
                'padding: 20px; border-color: rgba(16,185,129,0.35) !important; '
                'box-shadow: 0 0 30px rgba(16,185,129,0.15);'
            ):
                with ui.row().classes('items-center gap-3'):
                    ui.label('📜').classes('text-3xl')
                    with ui.column().classes('gap-1'):
                        ui.label('GENESIS BLOCK').classes('pl-subtitle').style('color: #6EE7B7; font-size: 0.8rem; letter-spacing: 0.3em;')
                        ui.label('Block 0 created at system initialization — the foundation of trust.').style('color: #D1D5DB;')
        else:
            with ui.element('div').classes('pl-glass w-full').style('padding: 60px; text-align: center;'):
                ui.label('🔗').classes('text-6xl pl-float').style('display:block;')
                ui.label('No Blocks Yet').classes('pl-subtitle text-xl mt-4').style('display:block;')
                ui.label('Submit fraud or flagged transactions to start building the chain.').style(
                    'color: #9CA3AF; margin-top: 8px;'
                )


# ============================================================
# LOGOUT
# ============================================================
def logout():
    global logged_in
    logged_in = False
    ui.navigate.to('/')
