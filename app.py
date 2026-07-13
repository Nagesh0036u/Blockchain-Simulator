import streamlit as st
import hashlib
import json
from datetime import datetime

st.set_page_config(page_title="Genesis Ledger Pro", layout="wide")

# 1. The Upgraded Data Structure (Now with a Nonce)
class Block:
    def __init__(self, index, timestamp, transactions, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    # Proof of Work: Force the hash to start with "00"
    def mine_block(self, difficulty):
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()

def is_chain_valid():
    for i in range(1, len(st.session_state.blockchain)):
        current = st.session_state.blockchain[i]
        previous = st.session_state.blockchain[i-1]
        if current.hash != current.calculate_hash():
            return False
        if current.previous_hash != previous.hash:
            return False
    return True

# 2. Initialize the Blockchain
if 'blockchain' not in st.session_state:
    genesis_block = Block(0, str(datetime.now()), ["Genesis Block Created"], "0")
    st.session_state.blockchain = [genesis_block]
    st.session_state.pending_transactions = []
    st.session_state.difficulty = 2 # Requires hash to start with "00"

st.title("⛓️ Genesis Ledger Pro: Interactive Blockchain")
st.markdown("A localized, immutable ledger featuring Proof of Work and tamper verification.")

# 3. Transaction Entry Form
st.subheader("1. Add a Transaction")
with st.expander("❓ View process overview"):
    st.info("This is like writing a digital check. You are simply stating who is sending money to whom. It gets held in a 'waiting room' (Pending Pool) and doesn't become official until the computer locks it into a block.")

col1, col2, col3 = st.columns(3)
with col1:
    sender = st.text_input("Sender", placeholder="e.g., Alice")
with col2:
    receiver = st.text_input("Receiver", placeholder="e.g., Bob")
with col3:
    amount = st.number_input("Amount", min_value=1, step=1)

if st.button("Submit Transaction"):
    if sender and receiver:
        st.session_state.pending_transactions.append(f"{sender} sent ${amount} to {receiver}")
        st.success("Transaction added to the pending pool!")

st.info(f"Pending Transactions in Pool: {len(st.session_state.pending_transactions)}")
st.divider()

# 4. The Mining Engine (Now with Proof of Work)
st.subheader("2. Mine a New Block")
with st.expander("❓ View process overview"):
    st.info("This is where the computer does hard math to lock your transactions into the ledger forever. It has to guess a random number (Nonce) thousands of times until it finds a valid digital fingerprint. Once it does, the block is sealed!")

if st.button("⛏️ Mine Block (Proof of Work)"):
    if len(st.session_state.pending_transactions) > 0:
        last_block = st.session_state.blockchain[-1]
        new_block = Block(
            index=last_block.index + 1,
            timestamp=str(datetime.now()),
            transactions=st.session_state.pending_transactions,
            previous_hash=last_block.hash
        )
        
        with st.spinner('Mining... computing cryptographic nonce!'):
            new_block.mine_block(st.session_state.difficulty)
            
        st.session_state.blockchain.append(new_block)
        st.session_state.pending_transactions = []
        st.success(f"Block #{new_block.index} Mined Successfully! Nonce found: {new_block.nonce}")
    else:
        st.warning("No pending transactions to mine.")

st.divider()

# 5. Security & Tamper Tools
st.subheader("3. Security Center")
with st.expander("❓ View process overview"):
    st.info("This is our testing ground to prove the chain is unhackable. If a hacker clicks the tamper button to secretly change a past transaction, the mathematical locks (hashes) will instantly break. The 'Verify' button acts as a security scanner to catch them.")

sec_col1, sec_col2 = st.columns(2)
with sec_col1:
    if st.button("🛡️ Verify Ledger Integrity"):
        if is_chain_valid():
            st.success("Ledger is Secure. All cryptographic links match.")
        else:
            st.error("🚨 ALERT: Ledger is Compromised! Cryptographic links are broken.")

with sec_col2:
    if len(st.session_state.blockchain) > 1:
        if st.button("⚠️ Hack Block #1 (Tamper Data)"):
            st.session_state.blockchain[1].transactions = ["HACKER stole $1000"]
            st.warning("You tampered with Block #1. Click 'Verify Ledger Integrity' to see the fallout!")

st.divider()

# 6. Visualizing the Immutable Chain
st.subheader("4. The Cryptographic Chain")
with st.expander("❓ View process overview"):
    st.info("This is the actual blockchain! Every block holds data and has a unique digital fingerprint (Current Hash). It also holds the fingerprint of the block before it (Previous Hash), linking them together like a physical chain. If data changes, the fingerprint changes, and the chain breaks.")

for block in st.session_state.blockchain:
    if block.hash != block.calculate_hash():
        st.error(f"### 🚨 Block #{block.index} (TAMPERED)")
    else:
        st.markdown(f"### Block #{block.index}")
        
    with st.container(border=True):
        st.caption(f"Timestamp: {block.timestamp} | Nonce: {block.nonce}")
        st.write("**Data/Transactions:**")
        for t in block.transactions:
            st.code(t, language="text")
            
        st.write("**Hashes:**")
        st.code(f"Previous Hash: {block.previous_hash}\nCurrent Hash:  {block.hash}", language="text")
        
        if block.index != len(st.session_state.blockchain) - 1:
            st.markdown("<h2 style='text-align: center;'>⬇️</h2>", unsafe_allow_html=True)