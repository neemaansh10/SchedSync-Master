# ⚡ SchedSync-Master

> **Synchronized CPU Scheduling & Memory Paging Telemetry Simulator**  
> *Built with Python, Streamlit, Plotly, and OS Systems Telemetry Logic.*

---

## 📌 Overview

**SchedSync-Master** is a high-performance Operating Systems simulator designed to model how low-level OS subsystems interact under workload pressure. Unlike standard isolated algorithm visualizers, **SchedSync-Master** synchronizes **CPU Execution Scheduling** with **Memory Paging / Virtual Memory Management**. 

When a process accesses a page not currently resident in memory frames (a **Page Fault**), the simulator dynamically introduces a configurable **hardware stall penalty** into the CPU execution timeline. This accurately models real-world OS micro-architectural delays, cache misses, and page-in latency.

---

## ✨ Key Features

- **CPU Scheduling Algorithms Supported:**
  - First-Come, First-Served (**FCFS**)
  - Shortest Job First (**SJF** - Non-preemptive)
  - Shortest Remaining Time First (**SRTF** - Preemptive SJF)
  - Round Robin (**RR** - with configurable Time Quantum)
  - Priority Scheduling (Lower number = Higher Priority)

- **Memory Paging & Page Replacement Algorithms:**
  - Least Recently Used (**LRU**)
  - First-In, First-Out (**FIFO**)
  - Configurable Memory Frame capacity & Page Fault stall penalty cycles.

- **Real-Time Telemetry & Performance Analysis:**
  - Interactive **Plotly Gantt Chart** timeline showing Process Execution, Stall Delays, and CPU Idle periods.
  - Live metric computation: **Average Waiting Time (WT)**, **Average Turnaround Time (TAT)**, **Average Response Time (RT)**, **CPU Utilization %**, **Total Page Faults**, and **Page Hit Rate %**.
  - Side-by-side **Multi-Algorithm Benchmark Engine** comparing all CPU strategies across metrics.

---

## 🛠️ Tech Stack & Dependencies

- **Language:** Python 3.9+
- **UI Framework:** Streamlit
- **Visualization:** Plotly, Pandas
- **Core Concepts:** Operating Systems, Virtual Memory, CPU Scheduling, Telemetry & Performance Profiling

---

## 🚀 Quick Start & Installation

### 1. Clone the Repository
```bash
git clone git@github.com:neemaansh10/SchedSync-Master.git
cd SchedSync-Master
```

### 2. Create Virtual Environment & Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Launch the Simulator Dashboard
```bash
streamlit run app.py
```

---

## 📊 System Architecture & Telemetry Flow

```
+-------------------+      +-----------------------+      +--------------------------+
|  Process Workload | ---> |  CPU Scheduler Engine | ---> | Memory Paging Simulator  |
|  (Burst & Pages)  |      |  (FCFS/SJF/RR/SRTF)   |      |  (LRU / FIFO Frames)     |
+-------------------+      +-----------------------+      +--------------------------+
                                       |                               |
                                       v                               v
                           +-------------------------------------------------------+
                           |  Synchronized Gantt Chart & Telemetry KPI Dashboard   |
                           +-------------------------------------------------------+
```

---

## 📜 Author & License

Developed by **Ansh Neema** ([@neemaansh10](https://github.com/neemaansh10))  
Licensed under the MIT License.
