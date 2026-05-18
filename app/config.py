import os

# Base paths - CHANGE THIS TO YOUR PATH
BASE_DIR = r"D:\Round 2 Project"  # ← YOUR EXACT PATH

DATASET_PATH = os.path.join(BASE_DIR, "Datasets", "creditcard.csv")
DB_PATH = os.path.join(BASE_DIR, "data", "proofledger.db")
MODEL_DIR = os.path.join(BASE_DIR, "models")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")

# Create directories if they don't exist
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)

# Model file paths
FRAUD_MODEL_PATH = os.path.join(MODEL_DIR, "fraud_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
ANOMALY_MODEL_PATH = os.path.join(MODEL_DIR, "anomaly_model.pkl")
FEATURES_PATH = os.path.join(MODEL_DIR, "features.json")

# ML Parameters
# ML Parameters
FRAUD_THRESHOLD = 0.70  # Lowered to 70% for FRAUD
REVIEW_THRESHOLD = 0.50  # Lowered to 50% for REVIEW
RF_ESTIMATORS = 120
RF_MAX_DEPTH = 8
RANDOM_STATE = 42

# Blockchain
BLOCKCHAIN_SIGNER = "ProofLedger_Admin"