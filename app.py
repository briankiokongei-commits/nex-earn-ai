import streamlit as st
import sqlite3
from datetime import date, datetime
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).with_name("nex_earn.db")
TARGET = 2000.0

def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_date TEXT NOT NULL,
        platform TEXT NOT NULL,
        task_name TEXT NOT NULL,
        category TEXT,
        estimated_kes REAL DEFAULT 0,
        actual_kes REAL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'Found',
        task_url TEXT,
        notes TEXT
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS payouts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        payout_date TEXT NOT NULL,
        amount_kes REAL NOT NULL,
        method TEXT NOT NULL,
        reference TEXT,
        status TEXT NOT NULL DEFAULT 'Requested',
        notes TEXT
    )""")
    conn.commit()
    return conn

conn = db()
st.set_page_config(page_title="Nex Earn AI", page_icon="🤖", layout="wide")
st.title("🤖 Nex Earn AI")
st.caption("Microtask opportunity tracker • Kenya • M-Pesa payout ledger")
st.info("MVP mode: this app tracks opportunities and real earnings. It does not auto-watch adverts, fabricate views, submit surveys, or connect to platform accounts.")

with st.sidebar:
    st.header("Daily target")
    target = st.number_input("Target (KSh)", min_value=100, value=2000, step=100)
    st.caption("Targets are goals, not guaranteed income.")
    st.divider()
    st.markdown("**Platform checks**")
    st.markdown("- Confirm Kenya registration is open.")
    st.markdown("- Confirm your own payout method.")
    st.markdown("- Never pay to unlock tasks.")

today = date.today().isoformat()
tasks = pd.read_sql_query("SELECT * FROM tasks ORDER BY task_date DESC, id DESC", conn)
payouts = pd.read_sql_query("SELECT * FROM payouts ORDER BY payout_date DESC, id DESC", conn)

today_df = tasks[(tasks.task_date == today) & (tasks.status.isin(["Completed", "Paid"]))]
today_earned = float(today_df.actual_kes.sum()) if not today_df.empty else 0.0
pending = float(tasks[tasks.status == "Pending approval"].actual_kes.sum()) if not tasks.empty else 0.0
paid_out = float(payouts[payouts.status == "Paid"].amount_kes.sum()) if not payouts.empty else 0.0
col1, col2, col3, col4 = st.columns(4)
col1.metric("Today's confirmed earnings", f"KSh {today_earned:,.0f}", f"{today_earned/target*100:.0f}% of target")
col2.metric("Daily target", f"KSh {target:,.0f}")
col3.metric("Pending approval", f"KSh {pending:,.0f}")
col4.metric("M-Pesa payouts marked paid", f"KSh {paid_out:,.0f}")

st.subheader("Daily progress")
st.progress(min(today_earned / target, 1.0))
st.caption(f"KSh {max(target-today_earned, 0):,.0f} remaining to today's target. Only completed/paid tasks count as confirmed earnings.")

tab1, tab2, tab3, tab4 = st.tabs(["Add opportunity", "Task ledger", "M-Pesa payouts", "Platform checklist"])

with tab1:
    st.subheader("Log a task or earning opportunity")
    with st.form("task_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        platform = c1.text_input("Platform", placeholder="e.g. Clickworker")
        task_name = c2.text_input("Task name", placeholder="e.g. Image labelling task")
        c3, c4, c5 = st.columns(3)
        task_date = c3.date_input("Date", value=date.today())
        category = c4.selectbox("Category", ["AI data task", "Survey", "Ad/reward", "Testing", "Writing/transcription", "Other"])
        status = c5.selectbox("Status", ["Found", "In progress", "Pending approval", "Completed", "Paid", "Rejected"])
        c6, c7 = st.columns(2)
        estimated = c6.number_input("Expected value (KSh)", min_value=0.0, step=10.0)
        actual = c7.number_input("Actual confirmed value (KSh)", min_value=0.0, step=10.0)
        url = st.text_input("Task URL (optional)")
        notes = st.text_area("Notes (eligibility, time taken, payout conditions)")
        submitted = st.form_submit_button("Save task", type="primary")
        if submitted:
            if not platform.strip() or not task_name.strip():
                st.error("Enter both a platform and task name.")
            else:
                conn.execute("""INSERT INTO tasks
                    (task_date, platform, task_name, category, estimated_kes, actual_kes, status, task_url, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (task_date.isoformat(), platform.strip(), task_name.strip(), category, estimated, actual, status, url.strip(), notes.strip()))
                conn.commit()
                st.success("Task saved.")
                st.rerun()

with tab2:
    st.subheader("Task ledger")
    if tasks.empty:
        st.write("No tasks logged yet. Add your first opportunity in the previous tab.")
    else:
        view = tasks.copy()
        view["task_url"] = view["task_url"].fillna("")
        st.dataframe(view[["task_date","platform","task_name","category","estimated_kes","actual_kes","status","task_url"]], use_container_width=True, hide_index=True)
        csv = view.to_csv(index=False).encode("utf-8")
        st.download_button("Download task ledger (CSV)", csv, "nex_earn_tasks.csv", "text/csv")
        st.markdown("**Update a task status**")
        ids = view.id.tolist()
        selected = st.selectbox("Task ID", ids)
        new_status = st.selectbox("New status", ["Found", "In progress", "Pending approval", "Completed", "Paid", "Rejected"], key="update_status")
        new_actual = st.number_input("Actual value (KSh)", min_value=0.0, step=10.0, key="update_actual")
        if st.button("Update selected task"):
            conn.execute("UPDATE tasks SET status=?, actual_kes=? WHERE id=?", (new_status, new_actual, int(selected)))
            conn.commit()
            st.success("Task updated.")
            st.rerun()

with tab3:
    st.subheader("Record a withdrawal")
    with st.form("payout_form", clear_on_submit=True):
        pdate = st.date_input("Payout date", value=date.today())
        amount = st.number_input("Amount (KSh)", min_value=1.0, step=50.0)
        method = st.selectbox("Payment method", ["M-Pesa", "PayPal", "Payoneer", "Bank transfer", "Other"])
        reference = st.text_input("Transaction/reference ID (do not enter PIN)")
        pstatus = st.selectbox("Payout status", ["Requested", "Processing", "Paid", "Failed"])
        pnotes = st.text_input("Notes")
        save_payout = st.form_submit_button("Save payout")
        if save_payout:
            conn.execute("""INSERT INTO payouts (payout_date, amount_kes, method, reference, status, notes)
                VALUES (?, ?, ?, ?, ?, ?)""", (pdate.isoformat(), amount, method, reference.strip(), pstatus, pnotes.strip()))
            conn.commit()
            st.success("Payout recorded.")
            st.rerun()
    if not payouts.empty:
        st.dataframe(payouts, use_container_width=True, hide_index=True)
        st.download_button("Download payout ledger (CSV)", payouts.to_csv(index=False).encode("utf-8"), "nex_earn_payouts.csv", "text/csv")
    st.warning("This is a manual M-Pesa ledger, not a live Safaricom integration. Never enter your M-Pesa PIN or OTP here.")

with tab4:
    st.subheader("Platform onboarding checklist")
    platforms = [
        ("CrowdGen", "https://crowdgen.com/", "Check whether projects are open to Kenyan contributors and inspect payout options in your account."),
        ("Clickworker", "https://www.clickworker.com/", "Registration and payment methods vary by country; check Payment details before doing work."),
        ("ySense", "https://www.ysense.com/", "Check available offers and withdrawal methods for Kenya before investing time."),
        ("Microworkers", "https://www.microworkers.com/", "Complete identity verification and confirm current withdrawal methods and minimums."),
        ("TELUS Digital AI", "https://www.telusdigital.com/careers/ai-community", "Look for Kenya-eligible AI community roles; these are often project-based.")
    ]
    for name, link, note in platforms:
        with st.expander(name):
            st.write(note)
            st.markdown(f"[Open official website]({link})")
    st.caption("This checklist is a starting point, not confirmation that any platform currently accepts Kenyan applicants or pays directly to M-Pesa.")

st.divider()
st.caption("Nex Earn AI MVP • Data is stored in nex_earn.db beside this app. Back up that file regularly. Cloud deployments may have ephemeral local storage; use a managed database before relying on cloud persistence.")
