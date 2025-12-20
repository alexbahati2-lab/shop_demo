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
    background-color: #D1E5F8FF;
}
h1, h2, h3 {
    color: #235825FF;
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
        df = pd.read_excel(PRODUCT_FILE)
        # Ensure all required columns exist
        for col in ["Unit", "Stock", "Unit_Price"]:
            if col not in df.columns:
                if col == "Stock" or col == "Unit_Price":
                    df[col] = 0.0
                else:
                    df[col] = ""
        df["Stock"] = df["Stock"].astype(float)
        df["Unit_Price"] = df["Unit_Price"].astype(float)
        return df
    return pd.DataFrame(columns=["Product", "Unit", "Stock", "Unit_Price"])

def load_sales():
    if os.path.exists(SALES_FILE):
        df = pd.read_excel(SALES_FILE)
        for col in ["Qty", "Unit_Price", "Total"]:
            if col not in df.columns:
                df[col] = 0.0
        df["Qty"] = df["Qty"].astype(float)
        df["Unit_Price"] = df["Unit_Price"].astype(float)
        df["Total"] = df["Total"].astype(float)
        return df
    return pd.DataFrame(columns=["Date", "Product", "Qty", "Unit_Price", "Total"])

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
        unit = st.selectbox("Unit", ["pcs", "packets", "sachets", "kg", "grams", "litres", ""])
    with col2:
        stock = st.number_input(
            "Opening Stock",
            min_value=0.0,
            step=0.1,
            format="%.2f"
        )
        unit_price = st.number_input(
            "Unit Price (KSh)",
            min_value=0.0,
            step=1.0,
            format="%.2f"
        )

    if st.button("Save Product"):
        if name.strip() == "" or stock <= 0 or unit_price <= 0:
            st.warning("Please enter valid product details")
        else:
            new_row = pd.DataFrame([{
                "Product": name,
                "Unit": unit,
                "Stock": stock,
                "Unit_Price": unit_price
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
        idx = products[products["Product"] == product].index[0]
        unit = products.loc[idx, "Unit"]
        unit_price = products.loc[idx, "Unit_Price"]

        qty = st.number_input(
            f"Quantity Sold ({unit})",
            min_value=0.01,
            step=0.1,
            format="%.2f"
        )

        st.write(f"Unit Price: KSh {unit_price:.2f}")
        st.write(f"Total: KSh {qty * unit_price:.2f}")

        if st.button("Record Sale"):
            if products.loc[idx, "Stock"] < qty:
                st.error("Not enough stock")
            else:
                products.loc[idx, "Stock"] -= qty
                products.to_excel(PRODUCT_FILE, index=False)

                sale = pd.DataFrame([{
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Product": product,
                    "Qty": qty,
                    "Unit_Price": unit_price,
                    "Total": qty * unit_price
                }])

                sales = pd.concat([sales, sale], ignore_index=True)
                sales.to_excel(SALES_FILE, index=False)

                st.success(f"Sale recorded. Total: KSh {qty * unit_price:.2f}")

# ---------------- DAMAGE / LOSS ----------------
elif menu == "⚠️ Damage / Loss":
    st.header("Remove Damaged / Lost Stock")

    if products.empty:
        st.info("No products available.")
    else:
        product = st.selectbox("Select Product", products["Product"])
        idx = products[products["Product"] == product].index[0]
        unit = products.loc[idx, "Unit"]

        qty = st.number_input(
            f"Quantity Damaged / Lost ({unit})",
            min_value=0.01,
            step=0.1,
            format="%.2f"
        )

        if st.button("Remove Stock"):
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
        st.dataframe(products)
        st.metric(
            "Total Products",
            len(products)
        )
        st.metric(
            "Total Stock Quantity",
            f"{products['Stock'].sum():.2f}"
        )

# ---------------- REPORTS ----------------
elif menu == "📊 Reports":
    st.header("Sales Reports")

    if sales.empty:
        st.info("No sales recorded yet.")
    else:
        st.dataframe(sales)
        st.metric(
            "Total Sales (KSh)",
            f"{sales['Total'].sum():,.2f}"
        )

        if st.button("Export Sales Report"):
            sales.to_excel("sales_report.xlsx", index=False)
            st.success("Sales report exported successfully")
