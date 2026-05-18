import hashlib
import json
import time
import os
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256

from app.config import MODEL_DIR

class ProofLedger:
    def __init__(self):
        self.chain = []
        self.private_key = None
        self.public_key = None
        self._load_or_generate_keys()
        self.create_genesis_block()
    
    def _load_or_generate_keys(self):
        """Load existing keys or generate new ones"""
        key_path = os.path.join(MODEL_DIR, "blockchain_keys.pem")
        
        if os.path.exists(key_path):
            with open(key_path, 'rb') as f:
                self.private_key = RSA.import_key(f.read())
                self.public_key = self.private_key.publickey()
        else:
            self.private_key = RSA.generate(2048)
            self.public_key = self.private_key.publickey()
            os.makedirs(MODEL_DIR, exist_ok=True)
            with open(key_path, 'wb') as f:
                f.write(self.private_key.export_key('PEM'))
    
    def create_genesis_block(self):
        """Create the first block in the chain"""
        if not self.chain:
            genesis_block = self._create_block(
                index=0,
                txn_id="GENESIS",
                fraud_score=0.0,
                decision="GENESIS",
                explanation_hash="0" * 64,
                previous_hash="0"
            )
            self.chain.append(genesis_block)
            
            # Try to save to database if table exists
            try:
                from app.database import insert_block
                import json
                insert_block(
                    genesis_block["index"], 
                    genesis_block["transaction_id"],
                    genesis_block["previous_hash"], 
                    genesis_block["current_hash"],
                    genesis_block["explanation_hash"], 
                    str(genesis_block["timestamp"]),
                    genesis_block["signer"], 
                    genesis_block["signature"],
                    json.dumps(genesis_block)
                )
            except Exception as e:
                print(f"Note: Genesis block will be saved when database is ready: {e}")
    
    def _create_block(self, index, txn_id, fraud_score, decision, explanation_hash, previous_hash):
        """Create a new block with hashing and signature"""
        block = {
            "index": index,
            "timestamp": time.time(),
            "transaction_id": txn_id,
            "fraud_score": fraud_score,
            "decision": decision,
            "explanation_hash": explanation_hash,
            "previous_hash": previous_hash
        }
        
        # Calculate current hash
        block_string = json.dumps(block, sort_keys=True).encode()
        current_hash = hashlib.sha256(block_string).hexdigest()
        block["current_hash"] = current_hash
        
        # Sign the block
        hash_obj = SHA256.new(block_string)
        signature = pkcs1_15.new(self.private_key).sign(hash_obj)
        block["signature"] = signature.hex()
        block["signer"] = "ProofLedger_Admin"
        
        return block
    
    def add_block(self, txn_id, fraud_score, decision, explanation):
        """Add a new block to the chain"""
        if not self.chain:
            self.create_genesis_block()
        
        prev_block = self.chain[-1]
        new_index = prev_block["index"] + 1
        prev_hash = prev_block["current_hash"]
        
        # Hash the explanation for privacy
        explanation_hash = hashlib.sha256(explanation.encode()).hexdigest()
        
        new_block = self._create_block(
            index=new_index,
            txn_id=txn_id,
            fraud_score=fraud_score,
            decision=decision,
            explanation_hash=explanation_hash,
            previous_hash=prev_hash
        )
        
        self.chain.append(new_block)
        return new_block
    
    def verify_chain(self):
        """Verify complete blockchain integrity"""
        if not self.chain:
            return False, "Empty chain"
        
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            # Check chain linkage
            if current["previous_hash"] != previous["current_hash"]:
                return False, f"Broken link at block {current['index']}"
            
            # Recalculate and verify current hash
            temp_block = {k: v for k, v in current.items() 
                         if k not in ["current_hash", "signature", "signer"]}
            recalc_string = json.dumps(temp_block, sort_keys=True).encode()
            recalc_hash = hashlib.sha256(recalc_string).hexdigest()
            
            if current["current_hash"] != recalc_hash:
                return False, f"Data tampered at block {current['index']}"
            
            # Verify signature
            try:
                block_string = json.dumps(temp_block, sort_keys=True).encode()
                hash_obj = SHA256.new(block_string)
                signature_bytes = bytes.fromhex(current["signature"])
                pkcs1_15.new(self.public_key).verify(hash_obj, signature_bytes)
            except (ValueError, TypeError):
                return False, f"Invalid signature at block {current['index']}"
        
        return True, "Chain is VALID - All blocks verified"
    
    def export_ledger_json(self):
        """Export full ledger as JSON"""
        return json.dumps(self.chain, indent=2)
    
    def get_latest_block(self):
        """Get the most recent block"""
        return self.chain[-1] if self.chain else None

# Global instance
ledger = ProofLedger()