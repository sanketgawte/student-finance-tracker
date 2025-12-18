import streamlit as st
import pandas as pd
import os
import plotly.express as px
from datetime import date

# --- 1. CONFIGURATION (Professional Student Mode) ---
DATA_FILE = "finance_data.csv"
CATEGORIES = [
    "🍔 Food & Canteen",
    "⛽ Petrol / Transport",
    "📚 Books / Stationery",
    "💻 Internet / Online Courses",
    "👕 Clothing / Personal",
    "🏥 Health / Medical",
    "💰 Savings / Emergency Fund",
    "📝 College Fees / Xerox"
]

# --- 2. DATA FUNCTIONS ---
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=["Date", "Category", "Amount", "Note"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- 3. UI LAYOUT ---
st.set_page_config(page_title="My Wallet", page_icon="💳", layout="wide")

st.title("💳 Student Budget Tracker")
st.caption("Track every rupee. Save for your future.")

# Load Data
df = load_data()

# --- SIDEBAR: ADD EXPENSE ---
st.sidebar.header("➕ Add Expense")
with st.sidebar.form("expense_form", clear_on_submit=True):
    date_input = st.date_input("Date", date.today())
    category = st.selectbox("Category", CATEGORIES)
    amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
    note = st.text_input("Note", placeholder="e.g. Data Structures Book")
    
    submitted = st.form_submit_button("Save Entry")
    
    if submitted:
        new_data = {
            "Date": str(date_input), 
            "Category": category, 
            "Amount": amount, 
            "Note": note
        }
        new_row = pd.DataFrame([new_data])
        df = pd.concat([df, new_row], ignore_index=True)
        save_data(df)
        st.toast(f"✅ Saved ₹{amount}")

# --- DASHBOARD ---
if not df.empty:
    # Processing
    df["Date"] = pd.to_datetime(df["Date"])
    df["Amount"] = pd.to_numeric(df["Amount"])
    
    # Filter: Current Month Only
    current_month_str = date.today().strftime("%Y-%m")
    current_month_name = date.today().strftime("%B")
    
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    monthly_df = df[df["Month"] == current_month_str]
    
    # Calculate Totals
    total_spent = monthly_df["Amount"].sum()
    
    # --- METRICS ROW ---
    col1, col2, col3 = st.columns(3)
    col1.metric(f"📉 Total Spent ({current_month_name})", f"₹ {total_spent:,.2f}")
    
    # Find biggest expense category
    if not monthly_df.empty:
        top_cat = monthly_df.groupby("Category")["Amount"].sum().idxmax()
        top_amt = monthly_df.groupby("Category")["Amount"].sum().max()
        col2.metric("⚠️ Highest Category", top_cat, delta=f"-₹{top_amt}")
    else:
        col2.metric("⚠️ Highest Category", "None")
        
    col3.metric("🧾 Transactions", len(monthly_df))
    
    st.divider()

    # --- CHARTS ---
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("📅 Daily Spending")
        if not monthly_df.empty:
            daily_spend = monthly_df.groupby("Date")["Amount"].sum().reset_index()
            st.bar_chart(daily_spend, x="Date", y="Amount", color="#FF4B4B")
        else:
            st.info("No data for this month.")

    with c2:
        st.subheader("🍩 Where is money going?")
        if not monthly_df.empty:
            cat_spend = monthly_df.groupby("Category")["Amount"].sum().reset_index()
            fig = px.pie(cat_spend, values='Amount', names='Category', hole=0.4)
            fig.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add expenses to see the breakdown.")

    # --- HISTORY TABLE ---
    st.subheader("📜 Transaction History")
    st.dataframe(df.sort_values("Date", ascending=False), use_container_width=True)

else:
    st.info("👈 Use the sidebar to add your first expense!")