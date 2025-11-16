# Expense Tracker (Streamlit)

# A simple, resume-ready **Expense Tracker** built with **Python** and **Streamlit**. This project includes:

# * `app.py` — main Streamlit app
# * `expenses.csv` — sample CSV file (empty with header)
# * `requirements.txt` — dependencies
# * `README.md` — setup & run instructions, resume bullets
## 1) `app.py`

# ```python
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

# --- Config ---
st.set_page_config(page_title="Expense Tracker", layout="wide")
# --- Utilities ---

def load_data(path: Path) -> pd.DataFrame:
    # If file exists AND has data
    if path.exists() and path.stat().st_size > 0:
        return pd.read_csv(path, parse_dates=["date"])
    else:
        # Create a new file with correct headers
        df = pd.DataFrame(columns=["date", "category", "amount", "description"])
        save_data(df, path)
        return df
def save_data(df: pd.DataFrame, path: Path):
    df.to_csv(path, index=False)
DATA_PATH = Path("expenses.csv")
# --- Load ---
st.title("💸 Expense Tracker")
st.markdown("Track your daily expenses, view summaries, and visualize category spending.")

df = load_data(DATA_PATH)

# --- Sidebar: Add expense ---
st.sidebar.header("Add a new expense")
with st.sidebar.form(key="expense_form", clear_on_submit=True):
    date = st.date_input("Date", value=datetime.today())
    category = st.selectbox("Category", ["Food","Transport","Groceries","Utilities","Entertainment","Health","Other"])
    amount = st.number_input("Amount (INR)", min_value=0.0, format="%.2f")
    description = st.text_input("Description (optional)")
    submitted = st.form_submit_button("Add expense")

    if submitted:
        new_row = {"date": pd.to_datetime(date).date(), "category": category, "amount": float(amount), "description": description}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        save_data(df, DATA_PATH)
        st.success("Expense added!")

# --- Main layout: two columns ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("All Expenses")
    if df.empty:
        st.info("No expenses yet. Add one from the sidebar.")
    else:
        # ensure date column is datetime
        df["date"] = pd.to_datetime(df["date"], format = "mixed")
        df = df.sort_values(by="date", ascending=False).reset_index(drop=True)
        st.dataframe(df)

        # allow delete rows by index
        st.markdown("**Delete an expense**")
        delete_idx = st.number_input("Enter row index to delete (use index from table)", min_value=0, max_value=len(df)-1, step=1, value=0)
        if st.button("Delete selected row"):
            df = df.drop(df.index[delete_idx]).reset_index(drop=True)
            save_data(df, DATA_PATH)
            st.success("Row deleted. Refresh the app to see changes.")

with col2:
    st.subheader("Summary")
    if df.empty:
        st.write("No data to summarize.")
    else:
        # Monthly summary
        df["year_month"] = df["date"].dt.to_period("M")
        monthly = df.groupby("year_month")["amount"].sum().sort_index()
        monthly_df = monthly.reset_index()
        monthly_df["year_month"] = monthly_df["year_month"].astype(str)
        st.markdown("**Monthly Spending**")
        st.bar_chart(data=monthly_df.set_index("year_month"))

        # Category summary
        cat_summary = df.groupby("category")["amount"].sum().sort_values(ascending=False)
        st.markdown("**Spending by Category**")
        st.bar_chart(cat_summary)

        # Top categories table
        st.table(cat_summary.reset_index().rename(columns={"amount":"total_amount"}))

# --- Export / Download ---
st.markdown("---")
if not df.empty:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download CSV", data=csv, file_name="expenses.csv", mime="text/csv")

# --- Footer ---
st.markdown("---")
st.caption("Built with ❤️ using Python & Streamlit")

