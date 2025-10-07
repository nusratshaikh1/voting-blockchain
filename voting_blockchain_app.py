import streamlit as st
import hashlib
import json
from time import time

# --- Styling with navy blue theme ---
st.markdown("""
    <style>
    body {
        background-color: #f8f9fa;
        color: #001f3f;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    h1, h2, h3 {
        color: #001f3f;
    }
    .stButton>button {
        background-color: #001f3f;
        color: white;
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: bold;
        cursor: pointer;
    }
    .stButton>button:hover {
        background-color: #004080;
        color: white;
    }
    .stTextInput>div>div>input {
        border: 2px solid #001f3f;
        border-radius: 6px;
        padding: 6px;
    }
    </style>
""", unsafe_allow_html=True)

# --- Blockchain class ---
class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_votes = []
        self.voters = set()
        self.new_block(previous_hash='1', proof=100)

    def new_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'votes': self.current_votes,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.current_votes = []
        self.chain.append(block)
        return block

    def new_vote(self, voter_id, candidate):
        if voter_id in self.voters:
            return False
        self.current_votes.append({'voter_id': voter_id, 'candidate': candidate})
        self.voters.add(voter_id)
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    def proof_of_work(self, last_proof):
        proof = 0
        while not self.valid_proof(last_proof, proof):
            proof += 1
        return proof

    @staticmethod
    def valid_proof(last_proof, proof):
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

# --- Initialize session state ---
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()
if 'users' not in st.session_state:
    st.session_state.users = {}
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ''
if 'page' not in st.session_state:
    st.session_state.page = 'login'  # track current page: 'login', 'register', 'vote'

blockchain = st.session_state.blockchain
users = st.session_state.users

# --- Register Page ---
def register():
    st.header("📝 Register")
    username = st.text_input("Username", key="reg_user")
    password = st.text_input("Password", type='password', key="reg_pass")
    if st.button("Register 🆕"):
        if username in users:
            st.error("🚫 User already exists!")
        elif username.strip() == "" or password.strip() == "":
            st.warning("⚠️ Please enter username and password")
        else:
            users[username] = password
            st.success("✅ Registered successfully! Please login.")
            st.session_state.page = 'login'

    st.write("Already have an account? 👉 [Login](#)")
    if st.button("Go to Login"):
        st.session_state.page = 'login'

# --- Login Page ---
def login():
    st.header("🔐 Login")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type='password', key="login_pass")
    if st.button("Login ▶️"):
        if users.get(username) == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success(f"🎉 Welcome, {username}!")
            st.session_state.page = 'vote'
        else:
            st.error("❌ Invalid username or password")

    st.write("Don't have an account? 👉 [Register](#)")
    if st.button("Go to Register"):
        st.session_state.page = 'register'

# --- Logout ---
def logout():
    st.session_state.logged_in = False
    st.session_state.username = ''
    st.success("👋 Logged out successfully!")
    st.session_state.page = 'login'

# --- Voting Page ---
def vote():
    st.header(f"🗳️ Welcome, {st.session_state.username}!")
    if st.session_state.username in blockchain.voters:
        st.info("✅ You have already voted. Thank you!")
    else:
        candidate = st.selectbox("Choose your candidate", ["", "Alice", "Bob", "Charlie"])
        if st.button("Submit Vote 🗳️"):
            if candidate == "":
                st.warning("⚠️ Please select a candidate")
            else:
                success = blockchain.new_vote(st.session_state.username, candidate)
                if success:
                    st.success("✅ Vote recorded! Please mine the block to confirm.")
                else:
                    st.error("🚫 You have already voted.")

    if st.button("Mine Block (Confirm Votes) ⛏️"):
        last_proof = blockchain.last_block['proof']
        proof = blockchain.proof_of_work(last_proof)
        blockchain.new_block(proof)
        st.success("⛏️ New block mined!")

    if st.button("View Results 📊"):
        st.subheader("📜 Blockchain Results")
        for block in blockchain.chain:
            st.markdown(f"### Block {block['index']}")
            st.write(f"- Timestamp: {block['timestamp']}")
            st.write(f"- Previous Hash: {block['previous_hash']}")
            st.write(f"- Proof: {block['proof']}")
            if block['votes']:
                for vote in block['votes']:
                    st.write(f" - {vote['voter_id']} voted for {vote['candidate']}")
            else:
                st.write("- No votes")
            st.write("---")

    if st.button("Logout 🚪"):
        logout()

# --- Main app logic ---
st.title("🗳️ Voting Blockchain System")

if not st.session_state.logged_in:
    if st.session_state.page == 'login':
        login()
    elif st.session_state.page == 'register':
        register()
else:
    vote()
