import sqlite3
import json
import os
from app.config import DB_PATH

def get_connection():
    """Get database connection with proper path handling"""
    # Create data directory if it doesn't exist
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    """Initialize all database tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Table for all transactions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            txn_id TEXT UNIQUE,
            amount REAL,
            txn_type TEXT,
            location TEXT,
            device_id TEXT,
            ml_score REAL,
            rule_score REAL,
            fraud_score REAL,
            decision TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table for high-risk alerts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT UNIQUE,
            txn_id TEXT,
            fraud_score REAL,
            severity TEXT,
            explanation TEXT,
            top_factors TEXT,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (txn_id) REFERENCES transactions(txn_id)
        )
    ''')
    
    # Table for Blockchain ledger blocks
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blocks (
            block_id INTEGER PRIMARY KEY,
            txn_id TEXT,
            prev_hash TEXT,
            curr_hash TEXT,
            explanation_hash TEXT,
            timestamp TEXT,
            signer TEXT,
            signature TEXT,
            block_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table for admin users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password_hash TEXT,
            role TEXT DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default admin if not exists
    cursor.execute("SELECT * FROM users WHERE email = 'admin@proofledger.com'")
    if not cursor.fetchone():
        # Password is 'admin123' (in production, use proper hashing)
        cursor.execute('''
            INSERT INTO users (email, password_hash, role)
            VALUES ('admin@proofledger.com', 'admin123', 'admin')
        ''')
    
    conn.commit()
    conn.close()

def insert_transaction(txn_id, amount, txn_type, location, device_id, ml_score, rule_score, fraud_score, decision):
    """Insert a transaction record"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO transactions 
        (txn_id, amount, txn_type, location, device_id, ml_score, rule_score, fraud_score, decision)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (txn_id, amount, txn_type, location, device_id, ml_score, rule_score, fraud_score, decision))
    conn.commit()
    conn.close()

def insert_alert(case_id, txn_id, fraud_score, severity, explanation, top_factors):
    """Insert a fraud alert"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO alerts 
        (case_id, txn_id, fraud_score, severity, explanation, top_factors)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (case_id, txn_id, fraud_score, severity, explanation, top_factors))
    conn.commit()
    conn.close()

def insert_block(block_id, txn_id, prev_hash, curr_hash, explanation_hash, timestamp, signer, signature, block_json):
    """Insert a blockchain block"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO blocks 
        (block_id, txn_id, prev_hash, curr_hash, explanation_hash, timestamp, signer, signature, block_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (block_id, txn_id, prev_hash, curr_hash, explanation_hash, timestamp, signer, signature, block_json))
    conn.commit()
    conn.close()

def get_all_transactions(limit=100):
    """Get recent transactions"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions ORDER BY created_at DESC LIMIT ?', (limit,))
    transactions = cursor.fetchall()
    conn.close()
    return transactions

def get_all_alerts(limit=100):
    """Get recent alerts"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM alerts ORDER BY created_at DESC LIMIT ?', (limit,))
    alerts = cursor.fetchall()
    conn.close()
    return alerts

def get_all_blocks():
    """Get all blockchain blocks"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM blocks ORDER BY block_id ASC')
    blocks = cursor.fetchall()
    conn.close()
    return blocks

def get_stats():
    """Get dashboard statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM transactions')
    total_txn = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM transactions WHERE decision = 'FRAUD'")
    fraud_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM transactions WHERE decision = 'LEGITIMATE'")
    legit_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM blocks")
    block_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM alerts WHERE status = 'open'")
    open_alerts = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total_transactions': total_txn,
        'fraud_count': fraud_count,
        'legitimate_count': legit_count,
        'block_count': block_count,
        'open_alerts': open_alerts,
        'fraud_rate': (fraud_count / total_txn * 100) if total_txn > 0 else 0
    }

def clear_all_data():
    """Clear all data (for testing)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transactions')
    cursor.execute('DELETE FROM alerts')
    cursor.execute('DELETE FROM blocks')
    conn.commit()
    conn.close()