"""
=============================================================
Arcis Financial - Blockchain Core
Extracted from blockchain.py (CPS6007 - Challenge 2)
Pure logic only - no CLI / no plotting
=============================================================
"""

import hashlib
import json
import datetime
import random


# ─────────────────────────────────────────────
# BLOCK CLASS
# ─────────────────────────────────────────────

class Block:
    def __init__(self, index, transaction, previous_hash):
        self.index         = index
        self.timestamp     = str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.transaction   = transaction
        self.previous_hash = previous_hash
        self.hash          = self.calculate_hash()

    def calculate_hash(self):
        block_content = json.dumps({
            "index"        : self.index,
            "timestamp"    : self.timestamp,
            "transaction"  : self.transaction,
            "previous_hash": self.previous_hash
        }, sort_keys=True)
        return hashlib.sha256(block_content.encode()).hexdigest()


# ─────────────────────────────────────────────
# BLOCKCHAIN CLASS
# ─────────────────────────────────────────────

class ArcisBlockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_transaction = {
            "transaction_id" : "GENESIS",
            "sender"         : "Arcis Financial System",
            "receiver"       : "Arcis Financial System",
            "amount"         : 0.00,
            "currency"       : "EUR",
            "jurisdiction"   : "EU",
            "type"           : "System Initialisation",
            "note"           : "Arcis Financial Blockchain Ledger Initialised"
        }
        genesis_block = Block(0, genesis_transaction, "0000")
        self.chain.append(genesis_block)

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, transaction):
        previous_hash = self.get_latest_block().hash
        new_block     = Block(len(self.chain), transaction, previous_hash)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        validation_results = []
        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]

            recalculated_hash = current.calculate_hash()
            hash_valid        = (current.hash == recalculated_hash)
            link_valid        = (current.previous_hash == previous.hash)

            if not hash_valid:
                validation_results.append((i, False, "TAMPERED — Hash mismatch detected"))
            elif not link_valid:
                validation_results.append((i, False, "BROKEN LINK — Chain linkage broken"))
            else:
                validation_results.append((i, True, "Valid"))
        return validation_results


# ─────────────────────────────────────────────
# AUTOMATIC INPUT - Pre-built transactions
# ─────────────────────────────────────────────

def generate_automatic_transactions():
    customers = [
        "Customer_DE_4821", "Customer_FR_9034", "Customer_UK_1122",
        "Customer_ES_7743", "Customer_IT_5566", "Customer_PL_3398",
        "Customer_NL_8821", "Customer_SE_4410", "Customer_PT_6673",
        "Customer_BE_2255"
    ]
    merchants = [
        "Merchant_Amazon_EU",     "Merchant_Zalando_DE", "Merchant_IKEA_FR",
        "Merchant_Booking_NL",    "Merchant_Spotify_SE", "Merchant_Arcis_Wallet",
        "Merchant_CrossBorder_UK","Merchant_Tesla_ES",   "Merchant_Airbnb_IT",
        "Merchant_H&M_PL"
    ]
    jurisdictions = [
        "Germany", "France", "United Kingdom", "Spain", "Italy",
        "Poland", "Netherlands", "Sweden", "Portugal", "Belgium"
    ]
    types = [
        "Cross-Border Payment",  "Digital Wallet Transfer", "Micro-Lending",
        "Investment Portfolio",  "Insurance Premium",       "CBDC Transfer",
        "Current Account",       "Cross-Border Payment",    "Digital Wallet Transfer",
        "Investment Portfolio"
    ]

    transactions = []
    random.seed(42)
    for i in range(10):
        amount = round(random.uniform(50.00, 15000.00), 2)
        transactions.append({
            "transaction_id" : f"TXN-ARCIS-2031-{str(i+1).zfill(4)}",
            "sender"         : customers[i],
            "receiver"       : merchants[i],
            "amount"         : amount,
            "currency"       : "EUR",
            "jurisdiction"   : jurisdictions[i],
            "type"           : types[i],
            "regulatory_flag": "COMPLIANT",
            "note"           : f"Arcis Project Meridian - Auto Transaction {i+1}"
        })
    return transactions


# ─────────────────────────────────────────────
# AUDIT TRAIL EXPORT
# ─────────────────────────────────────────────

def build_audit_trail_rows(blockchain):
    """Returns a list of dicts ready for a DataFrame / CSV."""
    rows = []
    validation = {idx: (ok, reason) for idx, ok, reason in blockchain.is_chain_valid()}

    for block in blockchain.chain:
        if block.index == 0:
            integrity = "VALID"
        else:
            ok, _ = validation.get(block.index, (True, "Valid"))
            integrity = "VALID" if ok else "TAMPERED"

        if block.index == 0:
            rows.append({
                'Block_Index'     : 0,
                'Timestamp'       : block.timestamp,
                'Transaction_ID'  : 'GENESIS',
                'Sender'          : 'Arcis System',
                'Receiver'        : 'Arcis System',
                'Amount'          : 0.00,
                'Currency'        : 'EUR',
                'Jurisdiction'    : 'EU',
                'Type'            : 'Genesis',
                'Block_Hash'      : block.hash,
                'Previous_Hash'   : block.previous_hash,
                'Integrity_Status': integrity
            })
        else:
            t = block.transaction
            rows.append({
                'Block_Index'     : block.index,
                'Timestamp'       : block.timestamp,
                'Transaction_ID'  : t.get('transaction_id', ''),
                'Sender'          : t.get('sender', ''),
                'Receiver'        : t.get('receiver', ''),
                'Amount'          : t.get('amount', 0),
                'Currency'        : t.get('currency', 'EUR'),
                'Jurisdiction'    : t.get('jurisdiction', ''),
                'Type'            : t.get('type', ''),
                'Block_Hash'      : block.hash,
                'Previous_Hash'   : block.previous_hash,
                'Integrity_Status': integrity
            })
    return rows
