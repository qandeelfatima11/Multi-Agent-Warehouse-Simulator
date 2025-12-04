# streamlit_app.py
import streamlit as st
import json
import time
import io
import matplotlib.pyplot as plt
import pandas as pd

# Import the simulator runner (make sure streamlit_app.py sits in same folder as main.py)
from main import run_sim

st.set_page_config(page_title="Multi-Agent Warehouse Simulator", layout="wide")

st.title("Multi-Agent Warehouse Simulator — Streamlit Interface")
st.markdown(
    """
Use this UI to run the **centralized** or **auction** simulator (single-run).  
The simulation runs synchronously when you click **Run simulation** — larger scenarios may take time.
"""
)

# Sidebar controls
with st.sidebar.form(key="sim_form"):
    st.header("Simulation controls")
    mode = st.selectbox("Coordination mode", ["centralized", "auction"])
    robots = st.number_input("Number of robots", min_value=1, max_value=50, value=5, step=1)
    packages = st.number_input("Number of packages", min_value=1, max_value=500, value=50, step=1)
    seed = st.number_input("Random seed (0 = random)", value=42, step=1)
    verbose = st.checkbox("Verbose console output", value=False)
    record = st.checkbox("Record delivered-over-time (recommended)", value=True)
    submitted = st.form_submit_button("Run simulation")

# Area to show simulation outputs
output_col, plot_col = st.columns([1, 2])

if submitted:
    # provide feedback
    st.sidebar.success(f"Running {mode} with {robots} robots and {packages} packages (seed={seed})")
    with st.spinner("Simulation running... (this may take some seconds)"):
        # Convert seed 0 to None so behavior is random
        seed_val = None if seed == 0 else int(seed)
        start = time.time()
        # use record_ts=True so we get delivered time-series
        summary, ts = run_sim(mode=mode, num_robots=int(robots), num_packages=int(packages), seed=seed_val, verbose=verbose, record_ts=record)
        elapsed = time.time() - start

    # Show summary
    with output_col:
        st.subheader("Run summary")
        st.json(summary)
        st.markdown(f"**Wall time:** {elapsed:.2f} s")
        # provide download link for summary
        b = io.BytesIO()
        b.write(json.dumps(summary, indent=2).encode("utf-8"))
        b.seek(0)
        st.download_button(label="Download summary JSON", data=b, file_name=f"summary_{mode}.json", mime="application/json")

    # Plot delivered-over-time
    with plot_col:
        st.subheader("Packages delivered over time")
        if record and ts:
            # Convert ts (list of (step, delivered)) into dataframe
            df = pd.DataFrame(ts, columns=["step", "delivered"])
            # Fix: reindex using integer range instead of resample()
            if not df.empty:
                full_index = range(df["step"].min(), df["step"].max() + 1)
                df = df.set_index("step").reindex(full_index).ffill().reset_index()
                df.columns = ["step", "delivered"]

            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(df["step"], df["delivered"], marker="o", linestyle="-")
            ax.set_xlabel("Simulation step")
            ax.set_ylabel("Packages delivered")
            ax.set_title(f"Delivered over time — {mode}")
            ax.grid(True)
            st.pyplot(fig)
        else:
            st.info("No time-series recorded. Check 'Record delivered-over-time' in the sidebar and rerun.")

    st.markdown("---")
    st.subheader("Quick suggestions / next steps")
    st.markdown(
        """
- To compare modes automatically, run `python run_and_plot.py` from the project directory (this script runs both modes and saves a PNG).  
- If you want an animation of robot positions over time, I can add position tracking to the simulator and animate using Matplotlib/Streamlit.  
- To speed up many runs, reduce `packages` or increase `SIM_TICK_SECONDS` in `main.py`.
"""
    )
else:
    st.info("Configure simulation parameters in the left sidebar and click **Run simulation**.")
