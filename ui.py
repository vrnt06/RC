# app_ui.py
import streamlit as st
import race_condition_engine as engine

st.set_page_config(
    page_title="OS Race Condition Case Study", page_icon="⚡", layout="centered"
)

st.title("⚡ OS Race Condition Interactive Case Study")
st.caption("Explore thread collision states, critical sections, and mutual exclusion locks (Mutex).")

# -----------------------------
# Case Study Context Setup
# -----------------------------
st.info(
    "**Scenario Background:** A mobile app features a shared variable tracking **Wallet Balance** or "
    "**In-App Inventory Items**. Two background execution loops handle asynchronous updates concurrently."
)

# -----------------------------
# Interactive Parameters Sidebar / Form Layout
# -----------------------------
with st.form("simulation_form"):
    st.write("### 🎛️ Configure Race Configuration Environment")
    
    initial_balance = st.number_input("Initial Global Resource Value", min_value=0, value=100, step=10)
    
    col1, col2 = st.columns(2)
    with col1:
        t1_ops = st.slider("Thread A (UI App) Increment Cycles", min_value=1, max_value=5, value=2)
    with col2:
        t2_ops = st.slider("Thread B (Network Sync) Increment Cycles", min_value=1, max_value=5, value=3)
        
    use_mutex = st.toggle("Apply Mutual Exclusion (Mutex) Lock Synchronization", value=False)
    
    submit = st.form_submit_button("Fire Concurrent Simulation Threads", use_container_width=True)

# -----------------------------
# Execution & Calculation Pipeline
# -----------------------------
logs, final_val, expected_val, corrupted = engine.simulate_race_condition(
    initial_balance, t1_ops, t2_ops, use_mutex
)

# -----------------------------
# Analytics Dashboard Cards
# -----------------------------
st.write("### 📊 Memory Space Metrics Output")
m_col1, m_col2, m_col3 = st.columns(3)

m_col1.metric("Expected Legal Value", f"{expected_val}")
m_col2.metric(
    label="Actual Computed Value", 
    value=f"{final_val}", 
    delta=None if final_val == expected_val else f"{final_val - expected_val} (Loss)",
    delta_color="normal" if final_val == expected_val else "inverse"
)

if corrupted:
    m_col3.error("❌ Data State Corrupted")
else:
    m_col3.success("✅ State Valid & Secure")

# -----------------------------
# FIXED Visual Timeline Interleaving Tracker
# -----------------------------
st.write("### ⏱️ Thread Step Interleaving Timeline visualization")

timeline_html = (
    '<div style="display: flex; flex-direction: row; gap: 10px; '
    'overflow-x: auto; padding: 12px 0; width: 100%;">'
)

for idx, step in enumerate(logs):
    thread_name = step["Active Thread"]
    op = step["Operation"]
    
    # Visual mapping styles based on thread priority types
    border_color = "#ff6b6b" if "Thread A" in thread_name else "#4ecdc4"
    bg_color = "#1e293b"
    
    if op == "WRITE":
        bg_color = "#2e1e24" if corrupted and not use_mutex else "#1c2e24"

    timeline_html += f"""
    <div style="
        min-width: 130px; 
        background-color: {bg_color}; 
        border: 2px solid {border_color}; 
        border-radius: 8px; 
        padding: 8px; 
        text-align: center;
        color: white;
    ">
        <span style="font-size: 10px; opacity: 0.6; display:block;">STEP {idx + 1}</span>
        <strong style="font-size: 11px; display: block; margin: 4px 0; color: {border_color};">{thread_name.split()[0]}</strong>
        <span style="font-size: 12px; font-weight: bold; display:block; letter-spacing: 1px;">{op}</span>
        <span style="font-size: 10px; display:block; margin-top:4px; opacity: 0.8;">Global: {step['Global Variable State']}</span>
    </div>
    """
timeline_html += "</div>"

# Use st.html directly to prevent raw text leak output 
st.html(timeline_html)

# -----------------------------
# Step-by-Step Interactive Case Log 
# -----------------------------
st.write("### 📝 Instruction Pointer Micro-Operations Audit Trail")
st.dataframe(logs, use_container_width=True, hide_index=True)

# Educational Takeaway Callout Box
st.write("### 🎓 Case Study Takeaway Analysis")
if corrupted:
    st.warning(
        "**What went wrong?** Because no execution locks were applied, Thread B read the value *before* "
        "Thread A could write back its modifications. Thread B modified data based on stale reference parameters, "
        "overwriting Thread A's computations completely. This is a classic **Lost Update Anomaly**."
    )
else:
    st.success(
        "**Why did it pass?** By engaging the **Mutex Lock**, Thread A completely isolated the critical code path block "
        "resource area. Thread B was safely blocked from reading or writing until Thread A finished its lifecycle cycle, "
        "preventing data corruption entirely."
    )