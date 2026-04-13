import hashlib
from datetime import datetime
import json

class BlockchainLedger:
    """
    A simple tamper-proof blockchain-based ledger for transaction logging.
    """

    def __init__(self):
        self.chain = []
        self.difficulty = 3
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = {
            "index": 0,
            "data": json.dumps({"message": "Genesis Block"}),
            "timestamp": datetime.now().isoformat(),
            "prev_hash": "0"
        }
        genesis["hash"] = self.calculate_hash(genesis)
        self.chain.append(genesis)

    def calculate_hash(self, block):
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def add_transaction(self, data):
        index = len(self.chain)
        timestamp = datetime.now().isoformat()
        
        block = {
            "index": index,
            "data": json.dumps(data),
            "timestamp": timestamp,
            "prev_hash": self.chain[-1]["hash"],
            "nonce": 0
        }
        
        # Simple Proof of Work
        block['hash'] = self.calculate_hash(block)
        while not block['hash'].startswith('0' * self.difficulty):
            block['nonce'] += 1
            block['hash'] = self.calculate_hash(block)
            
        self.chain.append(block)
        return block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            if current['prev_hash'] != previous['hash']:
                return False
            temp_block = current.copy()
            current_hash = temp_block.pop('hash')
            if self.calculate_hash(temp_block) != current_hash:
                return False
        return True
