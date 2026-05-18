import sys
sys.path.append('D:\\Round 2 Project')

from app.services import process_transaction

print("\n" + "=" * 60)
print("🧪 TESTING FRAUD DETECTION")
print("=" * 60)

# Test transaction - High fraud risk
# Change the amount to $100,000
txn = {
    'amount': 100000,  # Changed from 50000 to 100000
    'txn_type': 'International Transfer',
    'location': 'Unknown Country',
    'device_id': 'SUSPICIOUS-DEVICE'
}
print(f"\n📝 Transaction Details:")
print(f"   Amount: ${txn['amount']:,.2f}")
print(f"   Type: {txn['txn_type']}")
print(f"   Location: {txn['location']}")
print(f"   Device: {txn['device_id']}")

result = process_transaction(txn)

print("\n" + "=" * 60)
print("📊 RESULTS:")
print("=" * 60)
print(f"✅ Decision: {result['decision']}")
print(f"📈 Fraud Score: {result['fraud_score']:.2%}")
print(f"🤖 ML Score: {result['ml_score']:.2%}")
print(f"📏 Rule Score: {result['rule_score']:.2%}")
print(f"💬 Explanation: {result['explanation']}")
print("=" * 60)

if result['decision'] == 'FRAUD':
    print("\n🎉 SUCCESS! Transaction detected as FRAUD!")
elif result['decision'] == 'REVIEW':
    print("\n⚠️ Transaction marked for REVIEW (not high enough for FRAUD)")
else:
    print("\n❌ Transaction marked LEGITIMATE - Scores too low")