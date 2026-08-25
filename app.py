"""
SchedSync-Master: CPU Scheduling & Memory Paging Telemetry Simulator Dashboard
Author: Ansh Neema
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scheduler import Process, CPUScheduler

# Page Configuration
st.set_page_config(
    page_title="SchedSync-Master | OS Telemetry Simulator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark Glassmorphism & High-Contrast Visuals)
st.markdown("""
<style>
    .main {
        background-color: #0E1117;
        font-family: 'Inter', sans-serif;
    }
    .stMetric {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .metric-card {
        background: linear-gradient(135deg, #1E2640 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        color: white;
        text-align: center;
    }
    .badge-pill {
        background-color: #3B82F6;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    h1, h2, h3 {
        color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# Title Header
col_header, col_badge = st.columns([4, 1])
with col_header:
    st.title("⚡ SchedSync-Master")
    st.caption("Synchronized CPU Scheduling & Memory Paging Telemetry Simulator")
with col_badge:
    st.markdown("<br><span class='badge-pill'>OS Fundamentals v2.0</span>", unsafe_allow_html=True)

st.markdown("---")

# Sidebar Configuration
st.sidebar.header("⚙️ Simulation Settings")

cpu_algo = st.sidebar.selectbox(
    "CPU Scheduling Algorithm",
    ["FCFS", "SJF", "SRTF", "Round Robin", "Priority"],
    index=3
)

quantum = 2
if cpu_algo == "Round Robin":
    quantum = st.sidebar.number_input("Time Quantum", min_value=1, max_value=10, value=2)

st.sidebar.subheader("💾 Memory Subsystem Settings")
paging_algo = st.sidebar.radio("Page Replacement Algorithm", ["LRU", "FIFO"], index=0)
num_frames = st.sidebar.slider("Number of Memory Frames", min_value=2, max_value=6, value=3)
stall_penalty = st.sidebar.slider("Page Fault Stall Penalty (Cycles)", min_value=0, max_value=5, value=2)

# Default Process Configuration
default_data = [
    {"PID": "P1", "Arrival Time": 0, "Burst Time": 6, "Priority": 2, "Page References": "1, 2, 3, 1, 4"},
    {"PID": "P2", "Arrival Time": 1, "Burst Time": 4, "Priority": 1, "Page References": "2, 3, 2, 1, 5"},
    {"PID": "P3", "Arrival Time": 2, "Burst Time": 8, "Priority": 3, "Page References": "5, 4, 1, 2, 3"},
    {"PID": "P4", "Arrival Time": 3, "Burst Time": 3, "Priority": 4, "Page References": "1, 4, 2, 3, 5"},
]

st.subheader("📋 Process Workload Configuration")
edited_df = st.data_editor(
    pd.DataFrame(default_data),
    num_rows="dynamic",
    use_container_width=True,
    key="process_editor"
)

# Parse Processes
processes = []
for idx, row in edited_df.iterrows():
    pid = str(row["PID"]).strip()
    if not pid:
        continue
    arr = int(row["Arrival Time"])
    burst = int(row["Burst Time"])
    prio = int(row["Priority"])
    raw_pages = str(row["Page References"])
    pages = [int(p.strip()) for p in raw_pages.split(",") if p.strip().isdigit()]
    processes.append(Process(pid, arr, burst, prio, pages))

if not processes:
    st.warning("Please add at least one process to run the simulation.")
    st.stop()

# Run Simulation
scheduler = CPUScheduler(processes, num_frames=num_frames, paging_algo=paging_algo, stall_penalty=stall_penalty)
timeline, telemetry = scheduler.run_simulation(cpu_algo, quantum=quantum)

st.markdown("---")

# Telemetry KPI Dashboard
st.subheader("📊 Execution Telemetry & Performance Metrics")
m1, m2, m3, m4, m5, m6 = st.columns(6)

m1.metric("Total Execution", f"{telemetry['Total Execution Time']} Cycles")
m2.metric("Avg Turnaround (TAT)", f"{telemetry['Average Turnaround Time']} s")
m3.metric("Avg Waiting (WT)", f"{telemetry['Average Waiting Time']} s")
m4.metric("CPU Utilization", f"{telemetry['CPU Utilization (%)']}%")
m5.metric("Total Page Faults", telemetry['Total Page Faults'])
m6.metric("Page Hit Rate", f"{telemetry['Page Hit Rate (%)']}%")

# Gantt Chart Visualization
st.markdown("### ⏱️ Synchronized Gantt Chart Execution Timeline")

gantt_df = []
for block in timeline:
    color_cat = "Stall Delay" if "Stall" in block["Process"] else ("CPU Idle" if block["Process"] == "IDLE" else "Execution")
    gantt_df.append({
        "Process": block["Process"],
        "Start": block["Start"],
        "Finish": block["Finish"],
        "Duration": block["Finish"] - block["Start"],
        "Category": color_cat,
        "Page": f"Page {block['Page']}" if block.get("Page") is not None else "N/A"
    })

df_gantt = pd.DataFrame(gantt_df)

fig_gantt = px.timeline(
    df_gantt,
    x_start="Start",
    x_end="Finish",
    y="Process",
    color="Category",
    title=f"CPU Schedule ({cpu_algo}) + Memory Paging ({paging_algo}) Timeline",
    color_discrete_map={
        "Execution": "#3B82F6",
        "Stall Delay": "#EF4444",
        "CPU Idle": "#6B7280"
    },
    hover_data=["Duration", "Page"]
)

fig_gantt.update_yaxes(autorange="reversed")
fig_gantt.update_layout(
    xaxis_title="Time Units (Cycles)",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#F8FAFC",
    height=350
)
st.plotly_chart(fig_gantt, use_container_width=True)

# Detailed Process Telemetry Table
st.markdown("### 📑 Per-Process Metrics Table")
proc_metrics = [p.to_dict() for p in scheduler.processes]
df_proc = pd.DataFrame(proc_metrics)
st.dataframe(df_proc, use_container_width=True)

# Multi-Algorithm Side-by-Side Comparison
st.markdown("---")
st.subheader("⚖️ Algorithm Comparison Benchmark")

comp_results = []
for algo in ["FCFS", "SJF", "SRTF", "Round Robin", "Priority"]:
    temp_sched = CPUScheduler(processes, num_frames=num_frames, paging_algo=paging_algo, stall_penalty=stall_penalty)
    _, t_metrics = temp_sched.run_simulation(algo, quantum=quantum)
    comp_results.append({
        "Algorithm": algo,
        "Avg Waiting Time": t_metrics["Average Waiting Time"],
        "Avg Turnaround Time": t_metrics["Average Turnaround Time"],
        "CPU Utilization (%)": t_metrics["CPU Utilization (%)"],
        "Total Page Faults": t_metrics["Total Page Faults"],
        "Stall Overhead": t_metrics["Stall Time Overhead"]
    })

df_comp = pd.DataFrame(comp_results)

col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    fig_bar = px.bar(
        df_comp,
        x="Algorithm",
        y=["Avg Waiting Time", "Avg Turnaround Time"],
        barmode="group",
        title="Average Waiting & Turnaround Time by Algorithm",
        color_discrete_sequence=["#60A5FA", "#F59E0B"]
    )
    fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#F8FAFC")
    st.plotly_chart(fig_bar, use_container_width=True)

with col_chart2:
    fig_faults = px.bar(
        df_comp,
        x="Algorithm",
        y="Total Page Faults",
        color="Algorithm",
        title="Page Fault Comparison Across CPU Scheduling Strategies",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_faults.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#F8FAFC")
    st.plotly_chart(fig_faults, use_container_width=True)

# Footer
st.markdown("---")
st.caption("⚡ **SchedSync-Master** | Designed for OS Telemetry & Performance Analysis | Python & Streamlit")
