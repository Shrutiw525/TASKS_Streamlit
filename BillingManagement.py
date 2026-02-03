import streamlit as st
import pymysql
from datetime import date

# ------------------ DB CONNECTION ------------------
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="Shruvan@3",   # ⚠️ avoid hardcoding in real projects
    database="student_db"
)
cursor = conn.cursor()

# ------------------ TABLE CREATION ------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    price INT,
    stock INT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS bills (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,
    bill_date DATE,
    total_amount INT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS bill_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bill_id INT,
    product_id INT,
    quantity INT,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id),
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

conn.commit()

# ------------------ FUNCTIONS ------------------
def add_product(pid, name, price, stock):
    cursor.execute(
        "INSERT INTO products VALUES (%s,%s,%s,%s)",
        (pid, name, price, stock)
    )
    conn.commit()

def get_products():
    cursor.execute("SELECT * FROM products")
    return cursor.fetchall()

def update_stock(product_id, qty):
    cursor.execute(
        "SELECT stock FROM products WHERE id=%s",
        (product_id,)
    )
    stock = cursor.fetchone()[0]

    if qty > stock:
        return False

    cursor.execute(
        "UPDATE products SET stock = stock - %s WHERE id = %s",
        (qty, product_id)
    )
    conn.commit()
    return True

def save_bill(cart, total):
    cursor.execute(
        "INSERT INTO bills (bill_date, total_amount) VALUES (%s,%s)",
        (date.today(), total)
    )
    bill_id = cursor.lastrowid

    for item in cart:
        cursor.execute(
            "INSERT INTO bill_items (bill_id, product_id, quantity) VALUES (%s,%s,%s)",
            (bill_id, item["id"], item["qty"])
        )
    conn.commit()

def daily_sales():
    cursor.execute(
        "SELECT SUM(total_amount) FROM bills WHERE bill_date=%s",
        (date.today(),)
    )
    result = cursor.fetchone()[0]
    return result if result else 0

# ------------------ SESSION STATE ------------------
if "cart" not in st.session_state:
    st.session_state.cart = []

# ------------------ UI ------------------
st.title("🛒 Inventory & Billing Management App")

# -------- ADD PRODUCT --------
st.header("➕ Add Product")

pid = st.number_input("Product ID", step=1)
name = st.text_input("Product Name")
price = st.number_input("Price", step=1)
stock = st.number_input("Stock", step=1)

if st.button("Add Product"):
    add_product(pid, name, price, stock)
    st.success("Product Added Successfully")

# -------- BILLING SECTION --------
st.header("🧾 Billing")

products = get_products()
product_dict = {p[1]: p for p in products}

col1, col2 = st.columns(2)

with col1:
    selected = st.selectbox("Select Product", product_dict.keys())
    qty = st.number_input("Quantity", min_value=1, step=1)

    if st.button("Add to Cart"):
        p = product_dict[selected]
        st.session_state.cart.append({
            "id": p[0],
            "name": p[1],
            "price": p[2],
            "qty": qty
        })
        st.success("Added to Cart")

with col2:
    st.subheader("🛍 Cart")
    total = 0
    bill_text = ""

    for item in st.session_state.cart:
        line_total = item["price"] * item["qty"]
        total += line_total
        bill_text += f"{item['name']} x {item['qty']} = {line_total}\n"
        st.write(f"{item['name']} x {item['qty']} = ₹{line_total}")

    st.write(f"### Total: ₹{total}")

# -------- GENERATE BILL --------
if st.button("Generate Bill"):
    for item in st.session_state.cart:
        if not update_stock(item["id"], item["qty"]):
            st.error(f"Not enough stock for {item['name']}")
            st.stop()

    save_bill(st.session_state.cart, total)
    st.success("✅ Bill Generated Successfully")

    st.download_button(
        "⬇ Download Bill",
        bill_text + f"\nTotal = ₹{total}",
        file_name="bill.txt"
    )

    st.session_state.cart = []

# -------- DAILY SALES --------
st.header("📊 Daily Sales Summary")
st.metric("Today's Total Sales", f"₹{daily_sales()}")
