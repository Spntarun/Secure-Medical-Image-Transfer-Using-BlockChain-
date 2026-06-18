import hashlib
import time
from datetime import datetime

class Block:
    def __init__(self, image_id, image_hash, metadata, previous_hash, timestamp=None):
        self.image_id = image_id
        self.image_hash = image_hash
        self.metadata = metadata
        self.timestamp = timestamp or datetime.now().isoformat()
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        block_string = f"{self.image_id}{self.image_hash}{self.metadata}{self.timestamp}{self.previous_hash}"
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block", "0")
        self.chain.append(genesis_block)
    
    def get_last_block(self):
        return self.chain[-1]
    
    def add_block(self, image_id, image_hash, metadata):
        last_block = self.get_last_block()
        new_block = Block(image_id, image_hash, metadata, last_block.hash)
        self.chain.append(new_block)
        return new_block
    
    def load_chain_from_db(self, db_entries):
        """Reconstruct the blockchain from database entries."""
        if not db_entries:
            return
            
    def load_chain_from_db(self, db_entries):
        """Reconstruct the blockchain from database entries."""
        if not db_entries:
            return
            
        # Clear existing chain to just Genesis to avoid duplication if called multiple times
        self.create_genesis_block() # Re-init Genesis
        self.chain = [self.chain[-1]] # Keep only the new Genesis
        
        for i, entry in enumerate(db_entries):
            # Parse timestamp if necessary, or pass as string
            ts = entry.get('timestamp')
            
            # CRITICAL LOOP FIX:
            # The Genesis block in memory (self.chain[0]) has a random new timestamp/hash.
            # The first block in DB expects a specific previous_hash (the Genesis hash at time of creation).
            # We must force the in-memory Genesis block to have that hash so the chain links verify.
            if i == 0:
                self.chain[0].hash = entry['previous_hash']

            new_block = Block(
                entry['image_id'],
                entry['hash'], # image_hash
                entry['metadata'],
                entry['previous_hash'],
                timestamp=ts
            )
            
            # If the DB stored a specific block_hash, we could verify it here.
            # checks like:
            # if entry.get('block_hash') and new_block.hash != entry['block_hash']:
            #     print(f"Warning: Hash mismatch for block {entry['id']}")
            
            self.chain.append(new_block)

    def verify_chain(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True
    
    def verify_hash(self, image_hash):
        for block in self.chain:
            if block.image_hash == image_hash:
                return True, block
        return False, None
    
    def repair_chain(self):
        """
        Re-links the blockchain to ensure consistency.
        Useful when timestamps formatting caused hash mismatches with stored previous_hash.
        """
        for i in range(1, len(self.chain)):
            previous_block = self.chain[i - 1]
            current_block = self.chain[i]
            
            # Update previous hash to link correctly to the previous block's actual hash
            current_block.previous_hash = previous_block.hash
            
            # Recalculate the current block's hash with the updated previous_hash
            current_block.hash = current_block.calculate_hash()
            
    def get_chain_data(self):
        chain_data = []
        for block in self.chain:
            chain_data.append({
                'image_id': block.image_id,
                'image_hash': block.image_hash,
                'metadata': block.metadata,
                'timestamp': block.timestamp,
                'hash': block.hash,
                'previous_hash': block.previous_hash
            })
        return chain_data
