import uuid
import json
import os
from datetime import datetime

from app.database import *
from app.ai_engine import fraud_model
from app.blockchain import ledger
from app.config import FRAUD_THRESHOLD, REVIEW_THRESHOLD, FRAUD_MODEL_PATH, EXPORT_DIR

def train_model():
    """Train the AI model"""
    try:
        metrics = fraud_model.train()
        return {
            'success': True,
            'message': 'Model trained successfully',
            'metrics': metrics
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Training failed: {str(e)}',
            'metrics': None
        }

def get_model_status():
    """Check if model is trained"""
    return {
        'is_trained': fraud_model.is_trained or fraud_model.load_models(),
        'model_path': FRAUD_MODEL_PATH
    }

def process_transaction(txn_data):
    """Process a transaction through the entire pipeline"""
    try:
        txn_id = txn_data.get('txn_id', f"TXN-{uuid.uuid4().hex[:8].upper()}")
        
        amount = float(txn_data.get('amount', 0))
        txn_type = txn_data.get('txn_type', 'Online Shopping')
        location = txn_data.get('location', 'Unknown')
        device_id = txn_data.get('device_id', 'Unknown')
        
        ml_score, anomaly_score = fraud_model.predict(txn_data)
        rule_score = calculate_rule_score(amount, txn_type)
        
        # FIXED: Give MORE weight to rule score (70%) since ML gives low scores
        # This ensures high-risk transactions get flagged properly
        final_score = (ml_score * 0.05) + (rule_score * 0.95)
        
        # DEBUG PRINT STATEMENTS
        print("=" * 50)
        print(f"🔍 Transaction: {txn_id}")
        print(f"💰 Amount: ${amount:,.2f}")
        print(f"📱 Type: {txn_type}")
        print(f"📍 Location: {location}")
        print("-" * 30)
        print(f"🤖 ML Score: {ml_score:.4f} ({ml_score*100:.1f}%)")
        print(f"📏 Rule Score: {rule_score:.4f} ({rule_score*100:.1f}%)")
        print(f"⚖️ Final Score: {final_score:.4f} ({final_score*100:.1f}%)")
        print(f"🎯 FRAUD Threshold: {FRAUD_THRESHOLD} (80%)")
        print(f"⚠️ REVIEW Threshold: {REVIEW_THRESHOLD} (60%)")
        print("-" * 30)
        
        if final_score >= FRAUD_THRESHOLD:
            decision = "FRAUD"
            print(f"🚨 DECISION: {decision} - BLOCKCHAIN BLOCK CREATED!")
        elif final_score >= REVIEW_THRESHOLD:
            decision = "REVIEW"
            print(f"⚠️ DECISION: {decision} - Requires manual review")
        else:
            decision = "LEGITIMATE"
            print(f"✅ DECISION: {decision} - Transaction approved")
        print("=" * 50)
        
        explanation_data = fraud_model.explain_prediction(txn_data, final_score)
        explanation = explanation_data['summary']
        top_factors = ', '.join(explanation_data['top_factors'])
        
        insert_transaction(
            txn_id, amount, txn_type, location, device_id,
            ml_score, rule_score, final_score, decision
        )
        
        alert_id = None
        block = None
        
        if decision in ["FRAUD", "REVIEW"]:
            case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
            severity = "Critical" if decision == "FRAUD" else "High"
            
            insert_alert(case_id, txn_id, final_score, severity, explanation, top_factors)
            alert_id = case_id
            
            block = ledger.add_block(txn_id, final_score, decision, explanation)
            
            insert_block(
                block["index"], txn_id, block["previous_hash"],
                block["current_hash"], block["explanation_hash"],
                str(block["timestamp"]), block["signer"],
                block["signature"], json.dumps(block)
            )
            print(f"🔗 Blockchain Block #{block['index']} created for {decision} transaction!")
        
        return {
            'success': True,
            'txn_id': txn_id,
            'ml_score': ml_score,
            'rule_score': rule_score,
            'fraud_score': final_score,
            'decision': decision,
            'explanation': explanation,
            'top_factors': explanation_data['top_factors'],
            'alert_id': alert_id,
            'block': block
        }
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e)
        }

def calculate_rule_score(amount, txn_type):
    """
    Calculate risk score based on business rules
    FIXED: More aggressive scoring for high-risk transactions
    """
    score = 0.0
    
    # Amount-based rules - More aggressive
    if amount > 50000:
        score += 0.8  # Very high amount
    elif amount > 25000:
        score += 0.7  # High amount
    elif amount > 10000:
        score += 0.6  # Medium-high amount
    elif amount > 5000:
        score += 0.4  # Medium amount
    elif amount > 1000:
        score += 0.2  # Low-medium amount
    
    # Transaction type rules
    if txn_type == 'International Transfer':
        score += 0.5  # High risk for international
    elif txn_type == 'ATM Withdrawal':
        if amount > 1000:
            score += 0.4  # Large ATM withdrawal
        else:
            score += 0.2  # Normal ATM
    elif txn_type == 'Online Shopping':
        if amount > 2000:
            score += 0.3  # Large online purchase
        else:
            score += 0.1  # Normal online
    
    # Ensure score doesn't exceed 1.0
    return min(score, 1.0)

def verify_blockchain():
    """Verify the blockchain integrity"""
    return ledger.verify_chain()

def export_data(format_type='csv'):
    """Export transaction data"""
    transactions = get_all_transactions(limit=1000)
    os.makedirs(EXPORT_DIR, exist_ok=True)
    export_path = os.path.join(EXPORT_DIR, f'transactions_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    
    import csv
    with open(export_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Txn ID', 'Amount', 'Type', 'Fraud Score', 'Decision', 'Created At'])
        for txn in transactions:
            writer.writerow(txn)
    
    return export_path

def get_dashboard_stats():
    """Get statistics for dashboard"""
    stats = get_stats()
    stats['model_status'] = 'Trained' if (fraud_model.is_trained or fraud_model.load_models()) else 'Not Trained'
    return stats