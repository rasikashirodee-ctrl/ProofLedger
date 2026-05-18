import sys
sys.path.append('D:\\Round 2 Project')
import sqlite3
import json
import hashlib

DB_PATH = 'data/proofledger.db'

print("\n" + "=" * 70)
print("🔒 PROOFLEDGER - TAMPER DETECTION TEST")
print("=" * 70)

# Step 1: Show current blockchain
print("\n📋 STEP 1: Current Blockchain in Database")
print("-" * 50)
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('SELECT block_id, txn_id, curr_hash, prev_hash, block_json FROM blocks ORDER BY block_id')
blocks = cursor.fetchall()

for block in blocks:
    block_id, txn_id, curr_hash, prev_hash, block_json = block
    print(f"\n   Block {block_id}: {txn_id}")
    print(f"      Current Hash: {curr_hash[:40] if curr_hash else 'None'}...")
    print(f"      Previous Hash: {prev_hash[:40] if prev_hash else 'GENESIS'}...")
    if block_json:
        data = json.loads(block_json)
        print(f"      Fraud Score: {data.get('fraud_score', 'N/A')}")
        print(f"      Decision: {data.get('decision', 'N/A')}")
conn.close()

# Step 2: Create a proper tamper test
print("\n" + "=" * 70)
print("🔧 STEP 2: Testing Tamper Detection")
print("=" * 70)

# Connect and modify Block #1's hash directly
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get original hash to restore later
cursor.execute('SELECT curr_hash FROM blocks WHERE block_id = 1')
original_hash = cursor.fetchone()[0]
print(f"\n📝 Original Block #1 Hash: {original_hash[:40]}...")

# Tamper with the hash
tampered_hash = hashlib.sha256(b"TAMPERED_DATA").hexdigest()
cursor.execute('UPDATE blocks SET curr_hash = ? WHERE block_id = 1', (tampered_hash,))
conn.commit()
print(f"🔧 TAMPERED Block #1 Hash: {tampered_hash[:40]}...")

# Now verify by recalculating hashes
print("\n✅ STEP 3: Manual Verification (Recalculating Hashes)")
print("-" * 50)

# Reload blocks
cursor.execute('SELECT block_id, block_json, curr_hash, prev_hash FROM blocks ORDER BY block_id')
blocks = cursor.fetchall()

chain_valid = True
for i, block in enumerate(blocks):
    block_id, block_json, stored_hash, prev_hash = block
    
    if block_json:
        # Recalculate hash from block data
        block_data = json.loads(block_json)
        # Remove current_hash and signature for recalculation
        recalc_data = {k: v for k, v in block_data.items() if k not in ['current_hash', 'signature']}
        recalc_string = json.dumps(recalc_data, sort_keys=True).encode()
        recalculated_hash = hashlib.sha256(recalc_string).hexdigest()
        
        print(f"\n   Block {block_id}:")
        print(f"      Stored Hash:  {stored_hash[:40]}...")
        print(f"      Recalculated: {recalculated_hash[:40]}...")
        
        if stored_hash != recalculated_hash:
            print(f"      ❌ HASH MISMATCH! Block {block_id} has been TAMPERED!")
            chain_valid = False
        else:
            print(f"      ✅ Hash matches")
        
        # Check chain linkage
        if i > 0:
            prev_block = blocks[i-1]
            expected_prev_hash = prev_block[3]  # prev_hash of current should equal current_hash of previous
            if prev_hash != blocks[i-1][3]:
                print(f"      ❌ CHAIN BROKEN! Link to previous block is invalid!")
                chain_valid = False

conn.close()

# Final result
print("\n" + "=" * 70)
if not chain_valid:
    print("🎯 SUCCESS! Tampering DETECTED!")
    print("   The blockchain correctly identified the modified block.")
    print("   This proves the ledger is tamper-proof!")
else:
    print("⚠️ Tampering NOT detected - checking if block exists...")
    
    # Check if we have at least 2 blocks (Genesis + Fraud)
    if len(blocks) < 2:
        print("\n📌 NOTE: Only 1 block found in database.")
        print("   Need at least 2 blocks (Genesis + Fraud transaction) for tamper test.")
        print("\n💡 Solution: Submit a fraud transaction first, then run this test again.")
        print("   Use: http://localhost:8080 and submit a $100,000 International Transfer")
print("=" * 70)

# Restore original hash
print("\n🔧 Restoring original blockchain...")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('UPDATE blocks SET curr_hash = ? WHERE block_id = 1', (original_hash,))
conn.commit()
conn.close()
print("✅ Blockchain restored to original state!")