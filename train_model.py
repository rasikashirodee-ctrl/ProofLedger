import sys 
sys.path.append('D:\\Round 2 Project') 
from app.ai_engine import fraud_model 
print("=" * 50) 
print("Training Fraud Detection Model...") 
print("=" * 50) 
try: 
    metrics = fraud_model.train() 
    print("\n" + "=" * 50) 
    print("Model Training Complete!") 
    print("=" * 50) 
    print(f"Accuracy: {metrics['accuracy']:.4f}") 
    print(f"Precision: {metrics['precision']:.4f}") 
    print(f"Recall: {metrics['recall']:.4f}") 
    print(f"F1 Score: {metrics['f1_score']:.4f}") 
except Exception as e: 
    print(f"Error: {e}") 
