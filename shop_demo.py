import streamlit as st
import pandas as pd
from datetime import datetime
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart Shop Manager",
    layout="wide"
)

# ---------------- UI THEME ----------------
st.markdown("""
<style>
body {
    background-color: #f4f6f8;
}
h1, h2, h3 {
    color: #2e7d32;
}
.stButton>button {
    background-color: #2e7d32;
    color: white;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: bold;
}
.stButton>button:hover {
    background-color: #1b5e20;
}
.stTable {
    background-color: white;
}
</style>
""", unsafe_allow_html=True)

st.title("🛒 Smart Shop Manager")
st.caption("Simple stock & sales control for small shops")

# ---------------- FILE HELPERS ----------------
PRODUCT_FILE = "products.xlsx"
SALES_FILE = "sales.xlsx"

def load_products():
    if os.path.exists(PRODUCT_FILE):
        return pd.read_excel(PRODUCT_FILE)
    return pd.DataFrame(columns=["Product", "Stock"])

def load_sales():
    if os.path.exists(SALES_FILE):
        return pd.read_excel(SALES_FILE)
    return pd.DataFrame(columns=["Date", "Product", "Qty", "Price", "Total"])

products = load_products()
sales = load_sales()

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio(
    "📱 Menu",
    ["➕ Add Product", "💰 Sell Product", "⚠️ Damage / Loss", "📦 View Stock", "📊 Reports"]
)

# ---------------- ADD PRODUCT ----------------
if menu == "➕ Add Product":
    st.header("Add New Product")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Product Name")
    with col2:
        stock = st.number_input("Starting Stock", min_value=0)

    if st.button("Save Product"):
        if name.strip() == "" or stock <= 0:
            st.warning("Please enter valid product details")
        else:
            new_row = pd.DataFrame([{
                "Product": name,
                "Stock": stock
            }])
            products = pd.concat([products, new_row], ignore_index=True)
            products.to_excel(PRODUCT_FILE, index=False)
            st.success("Product added successfully")

# ---------------- SELL PRODUCT ----------------
elif menu == "💰 Sell Product":
    st.header("Sell Product")

    if products.empty:
        st.info("No products available. Add products first.")
    else:
        product = st.selectbox("Select Product", products["Product"])
        qty = st.number_input("Quantity Sold", min_value=1)
        price = st.number_input("Price per Item (KSh)", min_value=0.0)

        if st.button("Record Sale"):
            idx = products[products["Product"] == product].index[0]

            if products.loc[idx, "Stock"] < qty:
                st.error("Not enough stock")
            else:
                products.loc[idx, "Stock"] -= qty
                products.to_excel(PRODUCT_FILE, index=False)

                sale = pd.DataFrame([{
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Product": product,
                    "Qty": qty,
                    "Price": price,
                    "Total": qty * price
                }])

                sales = pd.concat([sales, sale], ignore_index=True)
                sales.to_excel(SALES_FILE, index=False)

                st.success(f"Sale recorded. Total: KSh {qty * price}")

# ---------------- DAMAGE / LOSS ----------------
elif menu == "⚠️ Damage / Loss":
    st.header("Remove Damaged / Lost Stock")

    if products.empty:
        st.info("No products available.")
    else:
        product = st.selectbox("Select Product", products["Product"])
        qty = st.number_input("Quantity Damaged / Lost", min_value=1)

        if st.button("Remove Stock"):
            idx = products[products["Product"] == product].index[0]

            if products.loc[idx, "Stock"] < qty:
                st.error("Quantity exceeds available stock")
            else:
                products.loc[idx, "Stock"] -= qty
                products.to_excel(PRODUCT_FILE, index=False)
                st.success("Stock updated successfully")

# ---------------- VIEW STOCK ----------------
elif menu == "📦 View Stock":
    st.header("Current Stock Levels")

    if products.empty:
        st.info("No stock available.")
    else:
        st.table(products)
        st.metric("Total Products", len(products))
        st.metric("Total Stock Items", int(products["Stock"].sum()))

# ---------------- REPORTS ----------------
elif menu == "📊 Reports":
    st.header("Sales Reports")

    if sales.empty:
        st.info("No sales recorded yet.")
    else:
        st.dataframe(sales)

        st.metric("Total Sales (KSh)", int(sales["Total"].sum()))

        if st.button("Export Sales Report"):
            sales.to_excel("sales_report.xlsx", index=False)
            st.success("Sales report exported successfully")
