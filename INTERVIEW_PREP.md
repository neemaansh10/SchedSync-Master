# 🚀 SchedSync-Master: Complete Technical Specification & Interview Preparation Guide

This document provides an in-depth, technical explanation of Computer Science concepts, System Architecture, Code Implementation details, and expected Microsoft Technical Interview Q&A for **SchedSync-Master**.

---

## TABLE OF CONTENTS
1. [Core Operating System Concepts](#1-core-operating-system-concepts)
2. [SchedSync-Master System Architecture](#2-schedsync-master-system-architecture)
3. [Algorithmic & Code Implementation Deep-Dive](#3-algorithmic--code-implementation-deep-dive)
4. [Complexity Analysis (Time & Space)](#4-complexity-analysis-time--space)
5. [Microsoft Interview Questions & Answers](#5-microsoft-interview-questions--answers)

---

## 1. CORE OPERATING SYSTEM CONCEPTS

### 1.1 CPU & Process Execution Lifecycle
* **Central Processing Unit (CPU):** The physical hardware execution unit containing the Arithmetic Logic Unit (ALU), registers, and execution pipeline.
* **Process:** An executing instance of a computer program. A process consists of:
  * **Text Segment:** Executable machine code instructions.
  * **Data Segment:** Global and static variables.
  * **Heap:** Dynamically allocated memory allocated at runtime.
  * **Stack:** Function call frames, local variables, and return addresses.
* **Context Switching:** The process by which the OS CPU scheduler saves the hardware state (registers, Program Counter, Stack Pointer) of a currently running process and restores the saved state of another process to resume its execution.

### 1.2 CPU Scheduling Mechanics
* **Arrival Time ($AT$):** The timestamp at which a process enters the Ready Queue.
* **Burst Time ($BT$):** The total CPU time required by a process for complete execution.
* **Completion Time ($CT$):** The timestamp at which a process finishes execution.
* **Turnaround Time ($TAT$):** Total elapsed time from arrival to completion.  
  $$\text{TAT} = \text{CT} - \text{AT}$$
* **Waiting Time ($WT$):** Total time spent by a process sitting in the Ready Queue.  
  $$\text{WT} = \text{TAT} - \text{BT}$$
* **Response Time ($RT$):** Time elapsed between process arrival and its first execution on the CPU.  
  $$\text{RT} = \text{First Executed Time} - \text{AT}$$

### 1.3 Virtual Memory, Paging, and Page Faults
* **Virtual Memory:** Memory management abstraction that provides processes with a contiguous virtual address space, independent of physical RAM layout.
* **Page & Frame:**
  * **Page:** Fixed-size logical memory block (typically 4 KB).
  * **Page Frame:** Fixed-size physical memory block in RAM of identical size to a page.
* **Page Table:** OS data structure mapping virtual page numbers (VPN) to physical frame numbers (PFN).
* **Page Fault:** An interrupt raised by the Memory Management Unit (MMU) hardware when a process attempts to access a virtual page that is not currently mapped to physical RAM (i.e., Present bit = 0 in Page Table).
* **Page Fault Stall Penalty:** When a page fault occurs, the OS must issue a disk I/O operation (Page-In) to load the page from secondary storage into physical RAM. Disk access latency (milliseconds) is orders of magnitude slower than RAM access (nanoseconds). The CPU execution pipeline for that process stalls during this fetch phase.

---

## 2. SCHEDSYNC-MASTER SYSTEM ARCHITECTURE

```
+-----------------------------------------------------------------------------------+
|                                SCHEDSYNC-MASTER                                   |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
                      +-------------------------------------+
                      |           Process Workload          |
                      |  (PID, Arrival, Burst, Page Stream) |
                      +-------------------------------------+
                                         |
                                         v
   +----------------------------------------------------------------------------+
   |                       CPUScheduler Engine Loop                             |
   |                                                                            |
   |   At time step t:                                                          |
   |   1. Select candidate Process via Scheduling Strategy (FCFS/SJF/SRTF/RR/Prio)|
   |   2. Extract referenced Virtual Page number: Page_ID                        |
   |   3. Query MemorySimulator.access_page(Page_ID, t)                        |
   +----------------------------------------------------------------------------+
                               /                     \
                   [Page Hit] /                       \ [Page Fault]
                             v                         v
              +----------------------------+  +---------------------------------+
              | Execute 1 CPU Clock Cycle  |  | 1. Record Page Fault Event      |
              | Time += 1                  |  | 2. Inject Stall Penalty Block  |
              +----------------------------+  |    Time += Stall_Penalty        |
                                              | 3. Execute Page Replacement     |
                                              |    (LRU or FIFO algorithm)      |
                                              | 4. Resume CPU Execution Cycle   |
                                              +---------------------------------+
                                         |
                                         v
                      +-------------------------------------+
                      |  Synchronized Gantt Chart Timeline  |
                      |  & Performance Telemetry Profiler   |
                      +-------------------------------------+
```

---

## 3. ALGORITHMIC & CODE IMPLEMENTATION DEEP-DIVE

### 3.1 Data Structures Used (`scheduler.py`)

1. **`Process` Data Class:**
   Encapsulates state attributes (`arrival_time`, `burst_time`, `remaining_time`, `pages`) and tracks calculated performance telemetry (`completion_time`, `turnaround_time`, `waiting_time`, `page_faults`, `page_hits`).

2. **`MemorySimulator` Class:**
   * **`frames` (`List[Optional[int]]`):** Array of size $N$ representing physical memory frame slots.
   * **`fifo_queue` (`List[int]`):** Queue tracking insertion order of pages for FIFO page replacement.
   * **`usage_history` (`List[int]`):** Doubly-linked/List structure tracking recency of page accesses for LRU page replacement. When a page is hit or inserted, it is moved to the end of `usage_history`.

3. **`CPUScheduler` Synchronized Loop:**
   Synchronizes CPU scheduling state machines with memory frame lookups at every discrete clock cycle $t$.

### 3.2 Key Synchronization Code Logic

```python
# Excerpt from CPUScheduler execution step
page_accessed = p.pages[step % len(p.pages)]
hit = memory.access_page(page_accessed, current_time)

if not hit:
    # Page Fault Event: Incur microarchitectural stall delay
    p.page_faults += 1
    timeline.append({
        "Process": f"{p.pid} (Stall)",
        "Start": current_time,
        "Finish": current_time + self.stall_penalty,
        "Type": "Stall",
        "Page": page_accessed,
        "Fault": True
    })
    current_time += self.stall_penalty
else:
    p.page_hits += 1

# Proceed with CPU Execution Cycle
timeline.append({
    "Process": p.pid,
    "Start": current_time,
    "Finish": current_time + 1,
    "Type": "Execution",
    "Page": page_accessed,
    "Fault": False
})
current_time += 1
```

---

## 4. COMPLEXITY ANALYSIS (TIME & SPACE)

| Subsystem / Algorithm | Time Complexity | Space Complexity | Notes |
| :--- | :--- | :--- | :--- |
| **FCFS Scheduling** | $O(N \log N + \text{Total Burst Time})$ | $O(N + \text{Timeline Blocks})$ | Sorting processes by arrival time dominates setup. |
| **SJF (Non-Preemptive)**| $O(N^2 + \text{Total Burst Time})$ | $O(N)$ | $O(N)$ lookup for minimum burst time among available processes. |
| **SRTF (Preemptive)** | $O(T \cdot N)$ | $O(N)$ | Evaluated at each time step $T$; can be optimized to $O(T \log N)$ using a Min-Heap. |
| **Round Robin (RR)** | $O(T)$ | $O(N)$ | FIFO Ready Queue operations run in $O(1)$ time. |
| **FIFO Page Replacement**| $O(1)$ per access | $O(F)$ where $F$ = Frame count | Queue push/pop operations. |
| **LRU Page Replacement** | $O(F)$ per access (List search) | $O(F)$ | Can be optimized to $O(1)$ using a Hash Map + Doubly Linked List (std::list / OrderedDict). |

---

## 5. MICROSOFT INTERVIEW QUESTIONS & ANSWERS

### Q1: "Walk me through how you synchronized CPU scheduling with Memory Paging in SchedSync-Master."
**Answer:**  
> "Standard OS simulators evaluate CPU scheduling and page replacement independently. In `SchedSync-Master`, I coupled the two subsystems inside a single simulation loop. At each discrete CPU time step, when candidate process $P_i$ executes a burst cycle, the scheduler extracts its current virtual page reference from $P_i$'s page stream and queries `MemorySimulator.access_page()`. If a page hit occurs, execution proceeds in $1$ clock cycle. If a page fault occurs, `access_page()` triggers either LRU or FIFO page replacement, and the scheduler injects a $K$-cycle stall penalty block into the timeline, advancing the clock before resuming execution. This models hardware pipeline stalls caused by page fault I/O latency."

---

### Q2: "How would you optimize the LRU Page Replacement implementation from $O(F)$ to $O(1)$?"
**Answer:**  
> "Currently, `usage_history` uses a linear list search to move hit pages to the end. In production or optimized C++, I would implement LRU using a **Hash Map paired with a Doubly-Linked List** (`std::list` + `std::unordered_map<int, std::list<int>::iterator>`):
> * The **Doubly Linked List** maintains pages ordered by access recency (Head = Least Recently Used, Tail = Most Recently Used).
> * The **Hash Map** maps each Page ID to its node iterator in the doubly-linked list.
> * On **Page Hit**: Look up iterator in $O(1)$ time via Hash Map, splice the node to the tail of the linked list in $O(1)$.
> * On **Page Fault**: Delete the head node (LRU victim) from linked list and map in $O(1)$, insert new page at tail and map in $O(1)$."

---

### Q3: "What is Belady’s Anomaly, and can it occur in your simulator?"
**Answer:**  
> "Belady’s Anomaly is a counter-intuitive phenomenon in memory management where **increasing the number of physical memory frames results in MORE page faults** for certain page reference strings.
> * It occurs in **FIFO (First-In, First-Out)** page replacement because FIFO is not a stack-based algorithm.
> * It **never** occurs in **LRU (Least Recently Used)** or Optimal page replacement because LRU satisfies the Stack Property (the set of pages in an $N$-frame system is always a subset of pages in an $(N+1)$-frame system)."

---

### Q4: "What is Context Switching Overhead, and how does it relate to your CPU Scheduler?"
**Answer:**  
> "Context switching overhead is the CPU cycles wasted saving CPU register state, updating control block structures, and flushing TLB (Translation Lookaside Buffer) caches when switching execution from Process $A$ to Process $B$. In algorithms like **Round Robin** with a very small Time Quantum ($Q$), context switching overhead dominates CPU time, lowering net CPU utilization. In `SchedSync-Master`, we measure CPU Utilization % to demonstrate how small time quanta or frequent page fault stalls decrease effective CPU throughput."

---

### Q5: "How does your simulator calculate Turnaround Time and Waiting Time?"
**Answer:**  
> "Turnaround Time ($TAT$) is the total time elapsed from process arrival to final completion:
> $$\text{TAT} = \text{Completion Time} - \text{Arrival Time}$$
> Waiting Time ($WT$) is the net time spent waiting in the ready queue without consuming CPU cycles:
> $$\text{WT} = \text{Turnaround Time} - \text{Burst Time}$$
> In our simulator, stall delays from page faults extend the overall Completion Time, which directly increases Turnaround Time and effective Waiting Time."
