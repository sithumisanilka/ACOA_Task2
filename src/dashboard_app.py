import os
import sys
import subprocess
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# =========================
# PAGE SETUP
# =========================
st.set_page_config(
    page_title="ACOA - IE2064 - Assignment",
    layout="wide"
)

# =========================
# SESSION STATE
# =========================
if "last_output" not in st.session_state:
    st.session_state.last_output = ""

if "last_status" not in st.session_state:
    st.session_state.last_status = ""

if "last_module" not in st.session_state:
    st.session_state.last_module = "None"

# =========================
# PATHS
# =========================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CURRENT_DIR)
RESULTS_DIR = os.path.join(BASE_DIR, "results")

MODULE1_CSV = os.path.join(RESULTS_DIR, "module1_parallelism_results.csv")
MODULE2_CSV = os.path.join(RESULTS_DIR, "module2_scheduling_results.csv")
MODULE3_CSV = os.path.join(RESULTS_DIR, "module3_bus_results.csv")
MODULE4_CSV = os.path.join(RESULTS_DIR, "module4_cache_results.csv")
MODULE5_CSV = os.path.join(RESULTS_DIR, "module5_summary_results.csv")

MODULE_SCRIPTS = {
    "Module 1 - Parallelism": "module1_parallelism.py",
    "Module 2 - Scheduling": "module2_scheduling.py",
    "Module 3 - Bus": "module3_bus.py",
    "Module 4 - Cache": "module4_cache.py",
    "Module 5 - Performance": "module5_performance.py",
}

# =========================
# CUSTOM STYLE
# =========================
st.markdown(
    """
    <style>
    /* =========================
       LIGHT MODE (unchanged warm theme)
    ========================= */
    html[data-theme="light"] {
        --background-color: #fff8f5;
        --secondary-background-color: #ffffff;
        --text-color: #3a2e2a;
    }

    html[data-theme="light"] .stApp {
        background: linear-gradient(
            180deg,
            #fff8f5 0%,
            #ffeef2 100%
        );
    }

    /* =========================
       DARK MODE (NEW THEME)
       Soft dark + elegant pink accent
    ========================= */
    html[data-theme="dark"] {
        --background-color: #1e1b1b;              /* deep warm dark */
        --secondary-background-color: #2a2525;    /* cards */
        --text-color: #f5eaea;                    /* soft white */
    }

    html[data-theme="dark"] .stApp {
        background: linear-gradient(
            180deg,
            #1e1b1b 0%,
            #2b2224 100%   /* subtle pink tint */
        );
    }

    /* =========================
       CARDS
    ========================= */
    .main-card {
        background: var(--secondary-background-color);
        border: 1px solid rgba(255, 182, 193, 0.25);
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 18px;
    }

    .section-card {
        background: var(--secondary-background-color);
        border: 1px solid rgba(255, 182, 193, 0.18);
        border-radius: 16px;
        padding: 14px 18px;
        margin-top: 8px;
        margin-bottom: 14px;
    }

    /* =========================
       TEXT
    ========================= */
    .small-note {
        color: var(--text-color);
        opacity: 0.8;
        font-size: 0.95rem;
    }

    /* =========================
       TOP LABEL
    ========================= */
    .top-tab-label {
        border: 1px solid rgba(255, 182, 193, 0.35);
        border-radius: 999px;
        padding: 10px 18px;
        margin-bottom: 22px;
        text-align: center;
        font-weight: 600;
        letter-spacing: 0.2px;
        color: var(--text-color);
        background: rgba(255, 182, 193, 0.12);
    }

    /* =========================
       BUTTONS
    ========================= */
    .stButton > button {
        background-color: #3a2c2f;
        color: #f5eaea;
        border-radius: 10px;
        border: 1px solid rgba(255, 182, 193, 0.3);
    }

    .stButton > button:hover {
        background-color: #4a3439;
        color: #ffffff;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# HELPERS
# =========================
def run_script(script_name: str):
    file_path = os.path.join(CURRENT_DIR, script_name)

    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}"

    try:
        result = subprocess.run(
            [sys.executable, file_path],
            capture_output=True,
            text=True
        )
        output = (result.stdout or "") + "\n" + (result.stderr or "")
        return result.returncode == 0, output
    except Exception as e:
        return False, str(e)


def load_csv(path: str):
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def amdahl_speedup(n, p=0.90):
    return 1 / ((1 - p) + (p / n))


def safe_series_values(df, col):
    if df is not None and col in df.columns:
        return df[col].dropna().tolist()
    return []


def add_metric_card(col, label, value):
    with col:
        st.metric(label, value)


def summarize_all(df1, df2, df3, df4):
    total_tests = 0
    all_times = []
    all_speedups = []
    all_efficiencies = []

    for df in [df1, df2, df3, df4]:
        if df is not None:
            total_tests += len(df)

    if df1 is not None:
        all_times.extend(safe_series_values(df1, "Execution Time (s)"))
        all_speedups.extend(safe_series_values(df1, "Speedup"))
        all_efficiencies.extend(safe_series_values(df1, "Efficiency"))

    if df2 is not None:
        all_times.extend(safe_series_values(df2, "Execution Time (s)"))

    if df3 is not None:
        all_times.extend(safe_series_values(df3, "Execution Time (s)"))

    if df4 is not None:
        all_times.extend(safe_series_values(df4, "Execution Time (s)"))
        all_speedups.extend(safe_series_values(df4, "Speedup"))
        all_efficiencies.extend(safe_series_values(df4, "Efficiency"))

    best_execution_time = min(all_times) if all_times else None
    max_speedup = max(all_speedups) if all_speedups else None
    avg_efficiency = (sum(all_efficiencies) / len(all_efficiencies)) if all_efficiencies else None

    return total_tests, best_execution_time, max_speedup, avg_efficiency


# =========================
# PLOT FUNCTIONS
# =========================
def show_module1(df1):
    st.subheader("Module 1 - Parallelism")

    if df1 is None or df1.empty:
        st.warning("Module 1 results file not found.")
        return

    seq = df1[df1["Method"] == "Sequential"] if "Method" in df1.columns else pd.DataFrame()
    thr = df1[df1["Method"] == "Threading"] if "Method" in df1.columns else pd.DataFrame()
    proc = df1[df1["Method"] == "Multiprocessing"] if "Method" in df1.columns else pd.DataFrame()

    c1, c2 = st.columns(2)

    with c1:
        fig = plt.figure(figsize=(7, 4))
        if not seq.empty:
            seq_time = seq["Execution Time (s)"].iloc[0]
            plt.plot([1, 2, 4, 8], [seq_time] * 4, marker="o", label="Sequential")
        if not thr.empty:
            plt.plot(thr["Workers"], thr["Execution Time (s)"], marker="o", label="Threading")
        if not proc.empty:
            plt.plot(proc["Workers"], proc["Execution Time (s)"], marker="o", label="Multiprocessing")
        plt.xlabel("Workers")
        plt.ylabel("Execution Time (s)")
        plt.title("Execution Time vs Workers")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        fig = plt.figure(figsize=(7, 4))
        amdahl_x = [1, 2, 4, 8]
        amdahl_y = [amdahl_speedup(x, 0.90) for x in amdahl_x]
        if not thr.empty:
            plt.plot([1] + thr["Workers"].tolist(), [1.0] + thr["Speedup"].tolist(), marker="o", label="Threading")
        if not proc.empty:
            plt.plot([1] + proc["Workers"].tolist(), [1.0] + proc["Speedup"].tolist(), marker="o", label="Multiprocessing")
        plt.plot(amdahl_x, amdahl_y, marker="o", linestyle="--", label="Amdahl Prediction")
        plt.xlabel("Workers")
        plt.ylabel("Speedup")
        plt.title("Speedup vs Workers")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    c3, c4 = st.columns(2)

    with c3:
        fig = plt.figure(figsize=(7, 4))
        if not thr.empty:
            plt.plot([1] + thr["Workers"].tolist(), [1.0] + thr["Efficiency"].tolist(), marker="o", label="Threading")
        if not proc.empty:
            plt.plot([1] + proc["Workers"].tolist(), [1.0] + proc["Efficiency"].tolist(), marker="o", label="Multiprocessing")
        plt.xlabel("Workers")
        plt.ylabel("Efficiency")
        plt.title("Efficiency vs Workers")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c4:
        fig = plt.figure(figsize=(7, 4))
        if not thr.empty:
            plt.plot(thr["Workers"], thr["CPU Usage (%)"], marker="o", label="Threading")
        if not proc.empty:
            plt.plot(proc["Workers"], proc["CPU Usage (%)"], marker="o", label="Multiprocessing")
        plt.xlabel("Workers")
        plt.ylabel("CPU Utilization (%)")
        plt.title("CPU Utilization vs Workers")
        plt.xticks([2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with st.expander("Show Module 1 data table"):
        st.dataframe(df1, use_container_width=True)


def show_module2(df2):
    st.subheader("Module 2 - Scheduling")

    if df2 is None or df2.empty:
        st.warning("Module 2 results file not found.")
        return

    scenarios = df2["Scenario"].dropna().unique().tolist() if "Scenario" in df2.columns else []
    selected_scenario = st.selectbox("Choose Module 2 Scenario", scenarios, key="m2_scenario")
    filtered = df2[df2["Scenario"] == selected_scenario]

    static_df = filtered[filtered["Method"] == "Static"] if "Method" in filtered.columns else pd.DataFrame()
    dynamic_df = filtered[filtered["Method"] == "Dynamic"] if "Method" in filtered.columns else pd.DataFrame()

    c1, c2 = st.columns(2)

    with c1:
        fig = plt.figure(figsize=(7, 4))
        if not static_df.empty:
            plt.plot(static_df["Processes"], static_df["Execution Time (s)"], marker="o", label="Static")
        if not dynamic_df.empty:
            plt.plot(dynamic_df["Processes"], dynamic_df["Execution Time (s)"], marker="o", label="Dynamic")
        plt.xlabel("Processes")
        plt.ylabel("Execution Time (s)")
        plt.title(f"Execution Time - {selected_scenario}")
        plt.xlim(0.8, 8.2)
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        fig = plt.figure(figsize=(7, 4))
        if not static_df.empty:
            baseline = static_df["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in static_df["Execution Time (s)"]]
            plt.plot(static_df["Processes"], speedups, marker="o", label="Static")
        if not dynamic_df.empty:
            baseline = dynamic_df["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in dynamic_df["Execution Time (s)"]]
            plt.plot(dynamic_df["Processes"], speedups, marker="o", label="Dynamic")
        plt.xlabel("Processes")
        plt.ylabel("Speedup")
        plt.title(f"Speedup - {selected_scenario}")
        plt.xlim(0.8, 8.2)
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    c3, c4 = st.columns(2)

    with c3:
        fig = plt.figure(figsize=(7, 4))
        if not static_df.empty:
            baseline = static_df["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in static_df["Execution Time (s)"]]
            efficiencies = [s / p if p != 0 else 0 for s, p in zip(speedups, static_df["Processes"])]
            plt.plot(static_df["Processes"], efficiencies, marker="o", label="Static")
        if not dynamic_df.empty:
            baseline = dynamic_df["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in dynamic_df["Execution Time (s)"]]
            efficiencies = [s / p if p != 0 else 0 for s, p in zip(speedups, dynamic_df["Processes"])]
            plt.plot(dynamic_df["Processes"], efficiencies, marker="o", label="Dynamic")
        plt.xlabel("Processes")
        plt.ylabel("Efficiency")
        plt.title(f"Efficiency - {selected_scenario}")
        plt.xlim(0.8, 8.2)
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c4:
        fig = plt.figure(figsize=(7, 4))
        if not static_df.empty and "CPU Usage (%)" in static_df.columns:
            plt.plot(static_df["Processes"], static_df["CPU Usage (%)"], marker="o", label="Static")
        if not dynamic_df.empty and "CPU Usage (%)" in dynamic_df.columns:
            plt.plot(dynamic_df["Processes"], dynamic_df["CPU Usage (%)"], marker="o", label="Dynamic")
        plt.xlabel("Processes")
        plt.ylabel("CPU Utilization (%)")
        plt.title(f"CPU Utilization - {selected_scenario}")
        plt.xlim(0.8, 8.2)
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with st.expander("Show Module 2 data table"):
        st.dataframe(filtered, use_container_width=True)


def show_module3(df3):
    st.subheader("Module 3 - Bus & Communication")

    if df3 is None or df3.empty:
        st.warning("Module 3 results file not found.")
        return

    contended = df3[df3["Scenario"] == "Contended"] if "Scenario" in df3.columns else pd.DataFrame()
    controlled = df3[df3["Scenario"] == "Controlled"] if "Scenario" in df3.columns else pd.DataFrame()

    c1, c2 = st.columns(2)

    with c1:
        fig = plt.figure(figsize=(7, 4))
        if not contended.empty:
            plt.plot(contended["Processes"], contended["Execution Time (s)"], marker="o", label="Contended")
        if not controlled.empty:
            plt.plot(controlled["Processes"], controlled["Execution Time (s)"], marker="o", label="Controlled")
        plt.xlabel("Processes")
        plt.ylabel("Execution Time (s)")
        plt.title("Execution Time vs Processes")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        fig = plt.figure(figsize=(7, 4))
        if not contended.empty:
            baseline = contended["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in contended["Execution Time (s)"]]
            plt.plot(contended["Processes"], speedups, marker="o", label="Contended")
        if not controlled.empty:
            baseline = controlled["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in controlled["Execution Time (s)"]]
            plt.plot(controlled["Processes"], speedups, marker="o", label="Controlled")
        amdahl_x = [1, 2, 4, 8]
        amdahl_y = [amdahl_speedup(x, 0.80) for x in amdahl_x]
        plt.plot(amdahl_x, amdahl_y, marker="o", linestyle="--", label="Amdahl Prediction")
        plt.xlabel("Processes")
        plt.ylabel("Speedup")
        plt.title("Speedup vs Processes")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    c3, c4 = st.columns(2)

    with c3:
        fig = plt.figure(figsize=(7, 4))
        if not contended.empty:
            baseline = contended["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in contended["Execution Time (s)"]]
            efficiencies = [s / p if p != 0 else 0 for s, p in zip(speedups, contended["Processes"])]
            plt.plot(contended["Processes"], efficiencies, marker="o", label="Contended")
        if not controlled.empty:
            baseline = controlled["Execution Time (s)"].iloc[0]
            speedups = [baseline / t if t != 0 else 0 for t in controlled["Execution Time (s)"]]
            efficiencies = [s / p if p != 0 else 0 for s, p in zip(speedups, controlled["Processes"])]
            plt.plot(controlled["Processes"], efficiencies, marker="o", label="Controlled")
        plt.xlabel("Processes")
        plt.ylabel("Efficiency")
        plt.title("Efficiency vs Processes")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c4:
        fig = plt.figure(figsize=(7, 4))
        if not contended.empty and "CPU Usage (%)" in contended.columns:
            plt.plot(contended["Processes"], contended["CPU Usage (%)"], marker="o", label="Contended")
        if not controlled.empty and "CPU Usage (%)" in controlled.columns:
            plt.plot(controlled["Processes"], controlled["CPU Usage (%)"], marker="o", label="Controlled")
        plt.xlabel("Processes")
        plt.ylabel("CPU Utilization (%)")
        plt.title("CPU Utilization vs Processes")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    c5, c6 = st.columns(2)

    with c5:
        fig = plt.figure(figsize=(7, 4))
        if not contended.empty:
            if "Bus Transfer Time (s)" in contended.columns:
                cont_transfer_time = contended["Bus Transfer Time (s)"].tolist()
            elif "Completed Transfers" in contended.columns:
                cont_transfer_time = [t * 0.01 for t in contended["Completed Transfers"].tolist()]
            else:
                cont_transfer_time = []

            if cont_transfer_time:
                plt.plot(contended["Processes"], cont_transfer_time, marker="o", label="Contended")

        if not controlled.empty:
            if "Bus Transfer Time (s)" in controlled.columns:
                ctrl_transfer_time = controlled["Bus Transfer Time (s)"].tolist()
            elif "Completed Transfers" in controlled.columns:
                ctrl_transfer_time = [t * 0.01 for t in controlled["Completed Transfers"].tolist()]
            else:
                ctrl_transfer_time = []

            if ctrl_transfer_time:
                plt.plot(controlled["Processes"], ctrl_transfer_time, marker="o", label="Controlled")

        plt.xlabel("Processes")
        plt.ylabel("Bus Transfer Time (s)")
        plt.title("Bus Transfer Time vs Processes")
        plt.xticks([1, 2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c6:
        st.empty()

    with st.expander("Show Module 3 data table"):
        st.dataframe(df3, use_container_width=True)


def show_module4(df4):
    st.subheader("Module 4 - Cache Coherence")

    if df4 is None or df4.empty:
        st.warning("Module 4 results file not found.")
        return

    true_df = df4[df4["Scenario"] == "True Sharing"] if "Scenario" in df4.columns else pd.DataFrame()
    false_df = df4[df4["Scenario"] == "False Sharing"] if "Scenario" in df4.columns else pd.DataFrame()
    padded_df = df4[df4["Scenario"] == "Padded"] if "Scenario" in df4.columns else pd.DataFrame()

    c1, c2 = st.columns(2)

    with c1:
        fig = plt.figure(figsize=(7, 4))
        if not true_df.empty:
            plt.plot(true_df["Processes"], true_df["Execution Time (s)"], marker="o", label="True Sharing")
        if not false_df.empty:
            plt.plot(false_df["Processes"], false_df["Execution Time (s)"], marker="o", label="False Sharing")
        if not padded_df.empty:
            plt.plot(padded_df["Processes"], padded_df["Execution Time (s)"], marker="o", label="Padded")
        plt.xlabel("Processes")
        plt.ylabel("Execution Time (s)")
        plt.title("Execution Time vs Processes")
        plt.xticks([2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        fig = plt.figure(figsize=(7, 4))
        if not true_df.empty and "Speedup" in true_df.columns:
            plt.plot(true_df["Processes"], true_df["Speedup"], marker="o", label="True Sharing")
        if not false_df.empty and "Speedup" in false_df.columns:
            plt.plot(false_df["Processes"], false_df["Speedup"], marker="o", label="False Sharing")
        if not padded_df.empty and "Speedup" in padded_df.columns:
            plt.plot(padded_df["Processes"], padded_df["Speedup"], marker="o", label="Padded")
        amdahl_x = [2, 4, 8]
        amdahl_y = [amdahl_speedup(x, 0.85) for x in amdahl_x]
        plt.plot(amdahl_x, amdahl_y, marker="o", linestyle="--", label="Amdahl Prediction")
        plt.xlabel("Processes")
        plt.ylabel("Speedup")
        plt.title("Speedup vs Processes")
        plt.xticks([2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    c3, c4 = st.columns(2)

    with c3:
        fig = plt.figure(figsize=(7, 4))
        if not true_df.empty and "Efficiency" in true_df.columns:
            plt.plot(true_df["Processes"], true_df["Efficiency"], marker="o", label="True Sharing")
        if not false_df.empty and "Efficiency" in false_df.columns:
            plt.plot(false_df["Processes"], false_df["Efficiency"], marker="o", label="False Sharing")
        if not padded_df.empty and "Efficiency" in padded_df.columns:
            plt.plot(padded_df["Processes"], padded_df["Efficiency"], marker="o", label="Padded")
        plt.xlabel("Processes")
        plt.ylabel("Efficiency")
        plt.title("Efficiency vs Processes")
        plt.xticks([2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with c4:
        fig = plt.figure(figsize=(7, 4))
        if not true_df.empty and "CPU Usage (%)" in true_df.columns:
            plt.plot(true_df["Processes"], true_df["CPU Usage (%)"], marker="o", label="True Sharing")
        if not false_df.empty and "CPU Usage (%)" in false_df.columns:
            plt.plot(false_df["Processes"], false_df["CPU Usage (%)"], marker="o", label="False Sharing")
        if not padded_df.empty and "CPU Usage (%)" in padded_df.columns:
            plt.plot(padded_df["Processes"], padded_df["CPU Usage (%)"], marker="o", label="Padded")
        plt.xlabel("Processes")
        plt.ylabel("CPU Utilization (%)")
        plt.title("CPU Utilization vs Processes")
        plt.xticks([2, 4, 8])
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        st.pyplot(fig)

    with st.expander("Show Module 4 data table"):
        st.dataframe(df4, use_container_width=True)


def show_module5(df5):
    st.subheader("Module 5 - Overall Performance Summary")

    if df5 is None or df5.empty:
        st.warning("Module 5 summary file not found.")
        return

    c1, c2 = st.columns(2)

    with c1:
        if "Module" in df5.columns and "Average Execution Time (s)" in df5.columns:
            fig = plt.figure(figsize=(7, 4))
            plt.bar(df5["Module"], df5["Average Execution Time (s)"])
            plt.xlabel("Module")
            plt.ylabel("Average Execution Time (s)")
            plt.title("Average Execution Time by Module")
            plt.xticks(rotation=15)
            plt.tight_layout()
            st.pyplot(fig)

    with c2:
        if "Module" in df5.columns and "Average CPU Usage (%)" in df5.columns:
            fig = plt.figure(figsize=(7, 4))
            plt.bar(df5["Module"], df5["Average CPU Usage (%)"])
            plt.xlabel("Module")
            plt.ylabel("Average CPU Usage (%)")
            plt.title("Average CPU Usage by Module")
            plt.xticks(rotation=15)
            plt.tight_layout()
            st.pyplot(fig)

    if "Module" in df5.columns and "Average Memory Usage (MB)" in df5.columns:
        fig = plt.figure(figsize=(7, 4))
        plt.bar(df5["Module"], df5["Average Memory Usage (MB)"])
        plt.xlabel("Module")
        plt.ylabel("Average Memory Usage (MB)")
        plt.title("Average Memory Usage by Module")
        plt.xticks(rotation=15)
        plt.tight_layout()
        st.pyplot(fig)

    with st.expander("Show Module 5 data table"):
        st.dataframe(df5, use_container_width=True)


def show_all_modules(df1, df2, df3, df4, df5):
    st.subheader("All Modules Overview")

    total_tests, best_execution_time, max_speedup, avg_efficiency = summarize_all(df1, df2, df3, df4)

    c1, c2, c3, c4 = st.columns(4)
    add_metric_card(c1, "Total Tests", total_tests)
    add_metric_card(c2, "Best Execution Time (s)", f"{best_execution_time:.4f}" if best_execution_time is not None else "N/A")
    add_metric_card(c3, "Max Speedup", f"{max_speedup:.4f}" if max_speedup is not None else "N/A")
    add_metric_card(c4, "Average Efficiency", f"{avg_efficiency:.4f}" if avg_efficiency is not None else "N/A")

    if df5 is not None and not df5.empty and "Module" in df5.columns:
        c5, c6 = st.columns(2)

        with c5:
            if "Average Execution Time (s)" in df5.columns:
                fig = plt.figure(figsize=(7, 4))
                plt.bar(df5["Module"], df5["Average Execution Time (s)"])
                plt.xlabel("Module")
                plt.ylabel("Average Execution Time (s)")
                plt.title("Average Execution Time by Module")
                plt.xticks(rotation=15)
                plt.tight_layout()
                st.pyplot(fig)

        with c6:
            if "Average CPU Usage (%)" in df5.columns:
                fig = plt.figure(figsize=(7, 4))
                plt.bar(df5["Module"], df5["Average CPU Usage (%)"])
                plt.xlabel("Module")
                plt.ylabel("Average CPU Usage (%)")
                plt.title("Average CPU Usage by Module")
                plt.xticks(rotation=15)
                plt.tight_layout()
                st.pyplot(fig)

    if df5 is not None and not df5.empty:
        with st.expander("Show overall summary table"):
            st.dataframe(df5, use_container_width=True)


# =========================
# LOAD DATA
# =========================
df1 = load_csv(MODULE1_CSV)
df2 = load_csv(MODULE2_CSV)
df3 = load_csv(MODULE3_CSV)
df4 = load_csv(MODULE4_CSV)
df5 = load_csv(MODULE5_CSV)

# =========================
# HEADER CARD
# =========================
st.markdown('<div class="top-tab-label">ACOA - IE2064 - Assignment</div>', unsafe_allow_html=True)
st.markdown("## Parallel Computing Dashboard")
st.markdown('<div class="small-note">Run all modules and view generated performance results in-browser.</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns([1.3, 1.8, 1.0])

with col1:
    run_mode = st.selectbox(
        "Run mode",
        ["Quick (load existing results)", "Run selected module"]
    )

with col2:
    selected_module = st.selectbox(
        "Module",
        [
            "All Modules",
            "Module 1 - Parallelism",
            "Module 2 - Scheduling",
            "Module 3 - Bus",
            "Module 4 - Cache",
            "Module 5 - Performance",
        ]
    )

with col3:
    st.write("")
    st.write("")
    run_clicked = st.button("Run Experiment", use_container_width=True)

if run_clicked:
    if run_mode == "Run selected module":
        if selected_module == "All Modules":
            all_outputs = []
            overall_ok = True

            for module_name, script_name in MODULE_SCRIPTS.items():
                ok, output = run_script(script_name)
                overall_ok = overall_ok and ok
                all_outputs.append(f"===== {module_name} =====\n{output}\n")

            final_output = "\n".join(all_outputs)
            st.session_state.last_output = final_output
            st.session_state.last_module = "All Modules"

            if overall_ok:
                st.session_state.last_status = "success"
                st.success("All modules completed successfully.")
            else:
                st.session_state.last_status = "warning"
                st.warning("Some modules finished with errors.")

            df1 = load_csv(MODULE1_CSV)
            df2 = load_csv(MODULE2_CSV)
            df3 = load_csv(MODULE3_CSV)
            df4 = load_csv(MODULE4_CSV)
            df5 = load_csv(MODULE5_CSV)

        else:
            ok, output = run_script(MODULE_SCRIPTS[selected_module])

            st.session_state.last_output = output
            st.session_state.last_module = selected_module

            if ok:
                st.session_state.last_status = "success"
                st.success(f"{selected_module} completed successfully.")
            else:
                st.session_state.last_status = "error"
                st.error(f"{selected_module} finished with errors.")

            df1 = load_csv(MODULE1_CSV)
            df2 = load_csv(MODULE2_CSV)
            df3 = load_csv(MODULE3_CSV)
            df4 = load_csv(MODULE4_CSV)
            df5 = load_csv(MODULE5_CSV)

    else:
        st.info("Quick mode selected. Existing CSV results loaded.")

# =========================
# TERMINAL OUTPUT DROPDOWN
# =========================
if st.session_state.last_output.strip():
    with st.expander(f"Show terminal output - {st.session_state.last_module}", expanded=False):
        st.code(st.session_state.last_output, language="bash")

# =========================
# DYNAMIC CONTENT
# =========================
if selected_module == "All Modules":
    show_all_modules(df1, df2, df3, df4, df5)
elif selected_module == "Module 1 - Parallelism":
    show_module1(df1)
elif selected_module == "Module 2 - Scheduling":
    show_module2(df2)
elif selected_module == "Module 3 - Bus":
    show_module3(df3)
elif selected_module == "Module 4 - Cache":
    show_module4(df4)
elif selected_module == "Module 5 - Performance":
    show_module5(df5)