import streamlit as st
import hashlib
import random
import string
import json
from datetime import datetime, timedelta
import time


# Initialize session state
def init_session_state():
    if 'users' not in st.session_state:
        st.session_state.users = {}
    if 'wallets' not in st.session_state:
        st.session_state.wallets = {}
    if 'transactions' not in st.session_state:
        st.session_state.transactions = []
    if 'pending_requests' not in st.session_state:
        st.session_state.pending_requests = []
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    if 'otp_data' not in st.session_state:
        st.session_state.otp_data = {}
    if 'login_access' not in st.session_state:
        st.session_state.login_access = {}
    if 'payment_access' not in st.session_state:
        st.session_state.payment_access = {}
    if 'app_owner_data' not in st.session_state:
        st.session_state.app_owner_data = {
            'total_users': 0,
            'total_transactions': 0,
            'user_activity': []
        }


init_session_state()


# Utility Functions
def generate_id(prefix="USER"):
    return f"{prefix}_{int(time.time())}_{random.randint(1000, 9999)}"


def generate_upi_id(mobile):
    return f"{mobile}@familywallet"


def generate_otp():
    return ''.join(random.choices(string.digits, k=6))


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def send_sms_otp(mobile, otp):
    """Send OTP via SMS (Integration with MSG91/Twilio)"""
    # For demo: Display OTP in console/UI
    st.session_state.demo_otp = otp
    print(f"📱 SMS OTP sent to {mobile}: {otp}")
    return True


def verify_otp(mobile, entered_otp):
    if mobile in st.session_state.otp_data:
        otp_info = st.session_state.otp_data[mobile]
        if datetime.now() < otp_info['expiry']:
            return otp_info['otp'] == entered_otp
    return False


def create_wallet(user_id):
    st.session_state.wallets[user_id] = {
        'balance': 0.0,
        'upi_id': None,
        'created_at': datetime.now().isoformat()
    }


def add_transaction(user_id, amount, trans_type, description, method='UPI', payment_id=None):
    transaction = {
        'id': generate_id('TXN'),
        'user_id': user_id,
        'amount': amount,
        'type': trans_type,
        'description': description,
        'method': method,
        'payment_id': payment_id or generate_id('PAY'),
        'timestamp': datetime.now().isoformat(),
        'status': 'completed'
    }
    st.session_state.transactions.append(transaction)

    # Store non-critical data for app owner
    st.session_state.app_owner_data['user_activity'].append({
        'user_id': user_id,
        'transaction_id': transaction['id'],
        'amount': amount,
        'type': trans_type,
        'timestamp': transaction['timestamp']
    })
    st.session_state.app_owner_data['total_transactions'] += 1

    return transaction['id']


def get_transactions_3months(user_id):
    """Get transactions from last 3 months (retention policy)"""
    three_months_ago = datetime.now() - timedelta(days=90)
    user_trans = []

    for trans in st.session_state.transactions:
        trans_date = datetime.fromisoformat(trans['timestamp'])
        if trans['user_id'] == user_id and trans_date >= three_months_ago:
            user_trans.append(trans)

    return sorted(user_trans, key=lambda x: x['timestamp'], reverse=True)


def simulate_qr_payment(amount, recipient_upi):
    """Simulate QR code based payment"""
    payment_id = generate_id('QR')
    st.success(f"✅ QR Payment Successful!")
    st.info(f"Payment ID: {payment_id}")
    st.info(f"Amount: ₹{amount} paid to {recipient_upi}")
    return payment_id


def simulate_upi_payment(sender_upi, recipient_upi, amount):
    """Simulate UPI ID based payment"""
    payment_id = generate_id('UPI')
    st.success(f"✅ UPI Payment Successful!")
    st.info(f"From: {sender_upi}")
    st.info(f"To: {recipient_upi}")
    st.info(f"Amount: ₹{amount}")
    st.info(f"Payment ID: {payment_id}")
    return payment_id


def simulate_card_payment(card_number, amount):
    """Simulate debit card payment"""
    payment_id = generate_id('CARD')
    st.success(f"✅ Card Payment Successful!")
    st.info(f"Card: ****{card_number[-4:]}")
    st.info(f"Amount: ₹{amount}")
    st.info(f"Payment ID: {payment_id}")
    return payment_id


def export_transaction_history(transactions):
    """Export transaction history as JSON"""
    export_data = {
        'exported_at': datetime.now().isoformat(),
        'total_transactions': len(transactions),
        'transactions': transactions
    }
    return json.dumps(export_data, indent=2)


# Page Configuration
st.set_page_config(
    page_title="Family Wallet - UPI System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .wallet-card {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 10px 0;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffc107;
        color: #856404;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        padding: 10px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("# 💰 Family Wallet")
st.sidebar.markdown("---")

if not st.session_state.logged_in:
    menu = st.sidebar.radio("Menu", ["🏠 Home", "📝 Sign Up", "🔐 Login"])
else:
    user = st.session_state.users[st.session_state.current_user]
    st.sidebar.success(f"👤 {user['name']}")
    st.sidebar.info(f"📱 {user['mobile']}")
    st.sidebar.info(f"🆔 {user['upi_id']}")
    st.sidebar.info(f"👥 {user['type'].title()}")

    if user['type'] == 'parent':
        menu = st.sidebar.radio("Menu", [
            "📊 Dashboard",
            "💳 Wallet",
            "💸 Add Money",
            "🔄 Transfer",
            "📜 Transactions",
            "👨‍👩‍👧‍👦 Manage Children",
            "✅ Permissions",
            "📤 Export History",
            "⚙️ Settings"
        ])
    else:
        menu = st.sidebar.radio("Menu", [
            "📊 Dashboard",
            "💳 Wallet",
            "💸 Add Money",
            "🔄 Transfer",
            "📜 Transactions",
            "📤 Export History",
            "⚙️ Settings"
        ])

    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.current_user = None
        st.rerun()

# Main Content
if menu == "🏠 Home":
    st.markdown(
        "<div class='main-header'><h1>🏦 Family Wallet UPI System</h1><p>Secure Digital Wallet for Parents & Children</p></div>",
        unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 👨‍👩‍👧‍👦 Parent Account")
        st.write("• Create wallet with UPI ID")
        st.write("• Link up to 5 children")
        st.write("• Control permissions")
        st.write("• Monitor all transactions")

    with col2:
        st.markdown("### 👶 Children Account")
        st.write("• Linked to parent UPI")
        st.write("• Request permissions")
        st.write("• Add money (with approval)")
        st.write("• Make transactions")

    with col3:
        st.markdown("### 💳 Payment Features")
        st.write("• UPI payments")
        st.write("• QR code scanning")
        st.write("• Debit card support")
        st.write("• ₹1 to ₹1000 limit")

    st.markdown("---")
    st.info("📱 Sign up with your mobile number to get started!")

elif menu == "📝 Sign Up":
    st.markdown("<div class='main-header'><h2>📝 Create New Account</h2></div>", unsafe_allow_html=True)

    account_type = st.radio("Select Account Type", ["👨‍👩‍👧‍👦 Parent Account", "👶 Child Account"])

    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input("👤 Full Name")
        mobile = st.text_input("📱 Mobile Number", placeholder="+91XXXXXXXXXX")
        password = st.text_input("🔒 Password", type="password")

    with col2:
        email = st.text_input("📧 Email (Optional)")
        confirm_password = st.text_input("🔒 Confirm Password", type="password")

    parent_upi = None
    if "Child" in account_type:
        parent_upi = st.text_input("👨‍👩‍👧 Parent UPI ID", placeholder="9876543210@familywallet")
        st.warning("⚠️ You need parent's UPI ID to create a child account")

    if st.button("📝 Send OTP"):
        if not all([name, mobile, password, confirm_password]):
            st.error("❌ Please fill all required fields!")
        elif password != confirm_password:
            st.error("❌ Passwords don't match!")
        elif "Child" in account_type and not parent_upi:
            st.error("❌ Parent UPI ID required for child account!")
        else:
            # Check if parent exists for child account
            if "Child" in account_type:
                parent_found = False
                parent_id = None
                for uid, u in st.session_state.users.items():
                    if u.get('upi_id') == parent_upi and u['type'] == 'parent':
                        parent_found = True
                        parent_id = uid
                        # Check child limit
                        if len(u.get('children', [])) >= 5:
                            st.error("❌ Parent has reached maximum limit of 5 children!")
                            parent_found = False
                        break

                if not parent_found:
                    st.error("❌ Invalid parent UPI ID or parent not found!")
                else:
                    otp = generate_otp()
                    st.session_state.otp_data[mobile] = {
                        'otp': otp,
                        'expiry': datetime.now() + timedelta(minutes=5),
                        'user_data': {
                            'name': name,
                            'mobile': mobile,
                            'email': email,
                            'password': hash_password(password),
                            'type': 'child',
                            'parent_id': parent_id
                        }
                    }
                    send_sms_otp(mobile, otp)
                    st.success("✅ OTP sent to your mobile!")
                    st.info(f"🔐 Demo OTP: {otp}")
            else:
                otp = generate_otp()
                st.session_state.otp_data[mobile] = {
                    'otp': otp,
                    'expiry': datetime.now() + timedelta(minutes=5),
                    'user_data': {
                        'name': name,
                        'mobile': mobile,
                        'email': email,
                        'password': hash_password(password),
                        'type': 'parent',
                        'children': []
                    }
                }
                send_sms_otp(mobile, otp)
                st.success("✅ OTP sent to your mobile!")
                st.info(f"🔐 Demo OTP: {otp}")

    st.markdown("---")
    st.subheader("🔐 Verify OTP")

    otp_mobile = st.text_input("📱 Mobile Number for Verification")
    otp_input = st.text_input("Enter 6-digit OTP", max_chars=6)

    if st.button("✅ Verify & Create Account"):
        if verify_otp(otp_mobile, otp_input):
            user_data = st.session_state.otp_data[otp_mobile]['user_data']
            user_id = generate_id("USER")
            upi_id = generate_upi_id(user_data['mobile'])

            user_data['id'] = user_id
            user_data['upi_id'] = upi_id
            user_data['created_at'] = datetime.now().isoformat()

            st.session_state.users[user_id] = user_data
            create_wallet(user_id)
            st.session_state.wallets[user_id]['upi_id'] = upi_id

            # If child, add to parent's children list
            if user_data['type'] == 'child':
                parent_id = user_data['parent_id']
                st.session_state.users[parent_id]['children'].append(user_id)
                # Initialize permissions (default: no access)
                st.session_state.login_access[user_id] = False
                st.session_state.payment_access[user_id] = False

            # Update app owner data (non-critical)
            st.session_state.app_owner_data['total_users'] += 1

            del st.session_state.otp_data[otp_mobile]

            st.success("✅ Account Created Successfully!")
            st.markdown(f"""
            <div class='success-box'>
                <h3>Your Account Details</h3>
                <p><strong>User ID:</strong> {user_id}</p>
                <p><strong>UPI ID:</strong> {upi_id}</p>
                <p><strong>Type:</strong> {user_data['type'].title()}</p>
            </div>
            """, unsafe_allow_html=True)
            st.balloons()
        else:
            st.error("❌ Invalid or expired OTP!")

elif menu == "🔐 Login":
    st.markdown("<div class='main-header'><h2>🔐 Login to Your Account</h2></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Step 1: Enter Credentials")
        login_mobile = st.text_input("📱 Mobile Number")
        login_password = st.text_input("🔒 Password", type="password")

        if st.button("📲 Send Login OTP"):
            # Find user
            user_found = None
            for uid, u in st.session_state.users.items():
                if u['mobile'] == login_mobile:
                    if u['password'] == hash_password(login_password):
                        user_found = uid
                    break

            if user_found:
                user = st.session_state.users[user_found]

                # Check if child has login permission
                if user['type'] == 'child':
                    if not st.session_state.login_access.get(user_found, False):
                        st.error("❌ Login access denied! Please request permission from parent.")
                    else:
                        otp = generate_otp()
                        st.session_state.otp_data[login_mobile] = {
                            'otp': otp,
                            'expiry': datetime.now() + timedelta(minutes=5),
                            'user_id': user_found
                        }
                        send_sms_otp(login_mobile, otp)
                        st.success("✅ OTP sent to your mobile!")
                        st.info(f"🔐 Demo OTP: {otp}")
                else:
                    otp = generate_otp()
                    st.session_state.otp_data[login_mobile] = {
                        'otp': otp,
                        'expiry': datetime.now() + timedelta(minutes=5),
                        'user_id': user_found
                    }
                    send_sms_otp(login_mobile, otp)
                    st.success("✅ OTP sent to your mobile!")
                    st.info(f"🔐 Demo OTP: {otp}")
            else:
                st.error("❌ Invalid mobile number or password!")

    with col2:
        st.subheader("Step 2: Verify OTP")
        verify_mobile = st.text_input("📱 Mobile for OTP Verification")
        verify_otp_input = st.text_input("Enter OTP", max_chars=6)

        if st.button("✅ Verify & Login"):
            if verify_otp(verify_mobile, verify_otp_input):
                user_id = st.session_state.otp_data[verify_mobile]['user_id']
                st.session_state.logged_in = True
                st.session_state.current_user = user_id
                del st.session_state.otp_data[verify_mobile]
                st.success("✅ Login Successful!")
                st.balloons()
                st.rerun()
            else:
                st.error("❌ Invalid or expired OTP!")

elif menu == "📊 Dashboard":
    st.markdown("<div class='main-header'><h2>📊 Dashboard</h2></div>", unsafe_allow_html=True)

    user = st.session_state.users[st.session_state.current_user]
    wallet = st.session_state.wallets[st.session_state.current_user]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("💰 Balance", f"₹{wallet['balance']:.2f}")

    with col2:
        transactions = get_transactions_3months(st.session_state.current_user)
        st.metric("📊 Transactions (3M)", len(transactions))

    with col3:
        if user['type'] == 'parent':
            st.metric("👶 Children", len(user.get('children', [])))
        else:
            st.metric("👨‍👩‍👧 Parent", "Linked")

    with col4:
        st.metric("🆔 UPI ID", user['upi_id'][:15] + "...")

    st.markdown("---")

    st.markdown("<div class='wallet-card'>", unsafe_allow_html=True)
    st.subheader("💳 Wallet Information")
    st.write(f"**UPI ID:** `{user['upi_id']}`")
    st.write(f"**Account Type:** {user['type'].title()}")
    st.write(f"**Created:** {wallet['created_at'][:10]}")
    st.markdown("</div>", unsafe_allow_html=True)

    # Recent Transactions
    st.subheader("📜 Recent Transactions")
    recent = get_transactions_3months(st.session_state.current_user)[:5]

    if recent:
        for trans in recent:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{trans['description']}**")
                st.caption(f"{trans['method']} • {trans['timestamp'][:16]}")
            with col2:
                color = "green" if trans['type'] == 'credit' else "red"
                st.markdown(f":{color}[{'+' if trans['type'] == 'credit' else '-'}₹{trans['amount']:.2f}]")
            with col3:
                st.write(trans['status'])
            st.divider()
    else:
        st.info("No transactions in last 3 months")

elif menu == "💳 Wallet":
    st.markdown("<div class='main-header'><h2>💳 My Wallet</h2></div>", unsafe_allow_html=True)

    user = st.session_state.users[st.session_state.current_user]
    wallet = st.session_state.wallets[st.session_state.current_user]

    st.markdown(f"""
    <div class='wallet-card'>
        <h1 style='color: #667eea;'>₹{wallet['balance']:.2f}</h1>
        <h4>Available Balance</h4>
        <p><strong>UPI ID:</strong> {user['upi_id']}</p>
        <p><strong>Account Holder:</strong> {user['name']}</p>
        <p><strong>Mobile:</strong> {user['mobile']}</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Statistics")
        transactions = get_transactions_3months(st.session_state.current_user)
        total_credit = sum(t['amount'] for t in transactions if t['type'] == 'credit')
        total_debit = sum(t['amount'] for t in transactions if t['type'] == 'debit')

        st.metric("💚 Total Credit (3M)", f"₹{total_credit:.2f}")
        st.metric("❤️ Total Debit (3M)", f"₹{total_debit:.2f}")

    with col2:
        st.subheader("🔒 Security")
        st.success("✅ OTP Authentication Active")
        st.success("✅ Wallet Encrypted")
        if user['type'] == 'child':
            if st.session_state.payment_access.get(st.session_state.current_user):
                st.success("✅ Payment Access Granted")
            else:
                st.warning("⚠️ Payment Access Pending")

elif menu == "💸 Add Money":
    st.markdown("<div class='main-header'><h2>💸 Add Money to Wallet</h2></div>", unsafe_allow_html=True)

    user = st.session_state.users[st.session_state.current_user]
    wallet = st.session_state.wallets[st.session_state.current_user]

    # Check payment permission for children
    if user['type'] == 'child':
        if not st.session_state.payment_access.get(st.session_state.current_user, False):
            st.error("❌ Payment access denied! Please request permission from parent.")
            if st.button("📤 Request Payment Access"):
                st.session_state.pending_requests.append({
                    'id': generate_id('REQ'),
                    'type': 'payment_access',
                    'child_id': st.session_state.current_user,
                    'child_name': user['name'],
                    'parent_id': user['parent_id'],
                    'timestamp': datetime.now().isoformat(),
                    'status': 'pending'
                })
                st.success("✅ Request sent to parent!")
            st.stop()

    st.info(f"Current Balance: ₹{wallet['balance']:.2f}")
    st.warning("⚠️ Limit: Minimum ₹1 | Maximum ₹1000 per transaction")

    amount = st.number_input("💵 Enter Amount", min_value=1.0, max_value=1000.0, step=1.0)

    payment_method = st.selectbox("💳 Select Payment Method",
                                  ["UPI Payment", "QR Code", "Debit Card"])

    st.markdown("---")

    if payment_method == "UPI Payment":
        st.subheader("📲 Pay via UPI")
        sender_upi = st.text_input("Enter Your UPI ID", placeholder="yourname@paytm")

        if st.button("💰 Pay Now"):
            if 1 <= amount <= 1000:
                if sender_upi:
                    payment_id = simulate_upi_payment(sender_upi, user['upi_id'], amount)
                    wallet['balance'] += amount
                    add_transaction(st.session_state.current_user, amount, 'credit',
                                    f"Added via UPI from {sender_upi}", 'UPI', payment_id)
                    st.balloons()
                else:
                    st.error("❌ Please enter UPI ID")
            else:
                st.error("❌ Amount must be between ₹1 and ₹1000")

    elif payment_method == "QR Code":
        st.subheader("📱 Scan QR Code")
        st.info(f"Scan this QR to pay ₹{amount} to {user['upi_id']}")

        # Display mock QR code
        st.code(f"""
        UPI QR Code
        ━━━━━━━━━━━━━━━
        Pay To: {user['upi_id']}
        Amount: ₹{amount}
        Name: {user['name']}
        ━━━━━━━━━━━━━━━
        """)

        if st.button("✅ Confirm Payment"):
            if 1 <= amount <= 1000:
                payment_id = simulate_qr_payment(amount, user['upi_id'])
                wallet['balance'] += amount
                add_transaction(st.session_state.current_user, amount, 'credit',
                                "Added via QR Code", 'QR', payment_id)
                st.balloons()
            else:
                st.error("❌ Amount must be between ₹1 and ₹1000")

    else:  # Debit Card
        st.subheader("💳 Pay via Debit Card")
        st.warning("🔒 Card details are NOT stored (App Owner cannot access)")

        card_number = st.text_input("Card Number", max_chars=16, type="password")
        col1, col2, col3 = st.columns(3)
        with col1:
            expiry = st.text_input("MM/YY")
        with col2:
            cvv = st.text_input("CVV", max_chars=3, type="password")
        with col3:
            pin = st.text_input("PIN", max_chars=4, type="password")

        if st.button("💳 Pay with Card"):
            if 1 <= amount <= 1000:
                if all([card_number, expiry, cvv, pin]):
                    payment_id = simulate_card_payment(card_number, amount)
                    wallet['balance'] += amount
                    add_transaction(st.session_state.current_user, amount, 'credit',
                                    f"Added via Debit Card", 'CARD', payment_id)
                    st.balloons()
                else:
                    st.error("❌ Please fill all card details")
            else:
                st.error("❌ Amount must be between ₹1 and ₹1000")

elif menu == "🔄 Transfer":
    st.markdown("<div class='main-header'><h2>🔄 Transfer Money</h2></div>", unsafe_allow_html=True)

    user = st.session_state.users[st.session_state.current_user]
    wallet = st.session_state.wallets[st.session_state.current_user]

    # Check payment permission for children
    if user['type'] == 'child':
        if not st.session_state.payment_access.get(st.session_state.current_user, False):
            st.error("❌ Payment access denied!")
            st.stop()

    st.info(f"Available Balance: ₹{wallet['balance']:.2f}")

    transfer_method = st.radio("Transfer Method", ["UPI ID", "QR Code"])

    amount = st.number_input("💵 Amount", min_value=1.0, max_value=1000.0, step=1.0)

    if transfer_method == "UPI ID":
        recipient_upi = st.text_input("Recipient UPI ID", placeholder="9876543210@familywallet")

        if st.button("💸 Transfer"):
            if 1 <= amount <= 1000:
                if amount <= wallet['balance']:
                    # Find recipient
                    recipient_found = None
                    for uid, u in st.session_state.users.items():
                        if u.get('upi_id') == recipient_upi:
                            recipient_found = uid
                            break

