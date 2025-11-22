import streamlit as st
import pandas as pd
import json
from pathlib import Path

DATA_FILE = Path("data.json")

# -------------------------------------------------------
# LOAD & SAVE DATA
# -------------------------------------------------------
def load_data():
    if not DATA_FILE.exists():
        return {"transactions": [], "budgets": {}}

    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


def add_transaction(t_type, category, description, amount):
    data = load_data()

    if not category.strip():
        category = "Misc"

    new_entry = {
        "date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
        "type": t_type,
        "category": category,
        "description": description,
        "amount": float(amount)
    }

    data.setdefault("transactions", []).append(new_entry)
    save_data(data)


# -------------------------------------------------------
# LOAD EXISTING DATA
# -------------------------------------------------------
data = load_data()
transactions = pd.DataFrame(data.get("transactions", []))

# Ensure missing columns exist
for col in ["date", "type", "category", "description", "amount"]:
    if col not in transactions.columns:
        transactions[col] = "" if col != "amount" else 0.0

budgets = data.get("budgets", {})

# -------------------------------------------------------
# STREAMLIT PAGE SETTINGS
# -------------------------------------------------------
st.set_page_config(page_title="Finance Dashboard", layout="centered")

st.markdown("""
<style>
.card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

st.title("💰 Personal Finance Dashboard")

# -------------------------------------------------------
# SECTION: ADD INCOME / EXPENSE
# -------------------------------------------------------
st.markdown("## ➕ Add Income / Expense")

with st.container():
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # -------------------- INCOME FORM -------------------- #
    with col1:
        st.markdown("### Add Income")
        with st.form("income_form"):
            inc_category = st.text_input("Category (e.g., Salary)")
            inc_desc = st.text_input("Description")
            inc_amount = st.number_input("Amount", min_value=0.0, step=0.01)
            inc_submit = st.form_submit_button("Add Income")

            if inc_submit:
                add_transaction("income", inc_category, inc_desc, inc_amount)
                st.success("Income added!")
                st.experimental_rerun()

    # -------------------- EXPENSE FORM -------------------- #
    with col2:
        st.markdown("### Add Expense")
        with st.form("expense_form"):
            exp_category = st.text_input("Category (e.g., Food)")
            exp_desc = st.text_input("Description")
            exp_amount = st.number_input("Amount ", min_value=0.0, step=0.01)
            exp_submit = st.form_submit_button("Add Expense")

            if exp_submit:
                add_transaction("expense", exp_category, exp_desc, exp_amount)
                st.error("Expense added!")
                st.experimental_rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------------------------------------
# SECTION: BALANCE
# -------------------------------------------------------
st.markdown("## 📊 Current Balance")

income_total = transactions[transactions["type"] == "income"]["amount"].sum() if not transactions.empty else 0
expenses_total = transactions[transactions["type"] == "expense"]["amount"].sum() if not transactions.empty else 0
balance = income_total - expenses_total

with st.container():
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.markdown(f"<h1 style='text-align:center;'>${balance:,.2f}</h1>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    col1.markdown(f"<h3 style='color:green;'>Income: ${income_total:,.2f}</h3>", unsafe_allow_html=True)
    col2.markdown(f"<h3 style='color:red;'>Expenses: ${expenses_total:,.2f}</h3>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------------------------------------
# SECTION: BUDGET STATUS
# -------------------------------------------------------
st.markdown("## 📁 Budget Status")

if budgets:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    for category, budget_amount in budgets.items():
        spent = transactions[
            (transactions["category"] == category) &
            (transactions["type"] == "expense")
        ]["amount"].sum() if not transactions.empty else 0

        percent = (spent / budget_amount) * 100 if budget_amount > 0 else 0

        if percent < 70:
            color = "green"
        elif percent < 100:
            color = "yellow"
        else:
            color = "red"

        st.write(f"### {category}")
        st.write(f"**Budget:** ${budget_amount:,.2f} — **Spent:** ${spent:,.2f}")

        st.progress(min(percent / 100, 1.0))
        st.markdown(
            f"<p style='color:{color}; font-weight:bold;'>Used: {percent:.1f}%</p>",
            unsafe_allow_html=True
        )
        st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)

else:
    st.info("No budgets set yet.")

# -------------------------------------------------------
# SECTION: RECENT TRANSACTIONS
# -------------------------------------------------------
st.markdown("## 🧾 Recent Transactions")

if not transactions.empty:
    df = transactions.sort_values("date", ascending=False).head(10).copy()

    def highlight_type(val):
        if val == "income":
            return "color: green; font-weight:bold;"
        else:
            return "color: red; font-weight:bold;"

    st.markdown("<div class='card'>", unsafe_allow_html=True)

    st.dataframe(
        df.style.applymap(highlight_type, subset=["type"])
    )

    st.markdown("</div>", unsafe_allow_html=True)

else:
    st.info("No transactions recorded yet.")

