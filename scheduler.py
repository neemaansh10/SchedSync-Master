"""
SchedSync-Master: CPU Scheduling & Memory Paging Telemetry Simulator Core Logic
Author: Ansh Neema
"""

from typing import List, Dict, Tuple, Optional
import copy

class Process:
    def __init__(self, pid: str, arrival_time: int, burst_time: int, priority: int = 0, pages: Optional[List[int]] = None):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.pages = pages if pages is not None else []
        
        # Performance Metrics
        self.start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1
        self.page_faults = 0
        self.page_hits = 0

    def to_dict(self) -> Dict:
        return {
            "Process ID": self.pid,
            "Arrival Time": self.arrival_time,
            "Burst Time": self.burst_time,
            "Priority": self.priority,
            "Completion Time": self.completion_time,
            "Turnaround Time": self.turnaround_time,
            "Waiting Time": self.waiting_time,
            "Response Time": self.response_time,
            "Page Faults": self.page_faults,
            "Page Hits": self.page_hits,
        }


class MemorySimulator:
    def __init__(self, num_frames: int, algorithm: str = "LRU", page_fault_penalty: int = 2):
        self.num_frames = num_frames
        self.algorithm = algorithm.upper()  # "FIFO" or "LRU"
        self.penalty = page_fault_penalty
        self.frames: List[Optional[int]] = [None] * num_frames
        self.usage_history: List[int] = []  # For LRU
        self.fifo_queue: List[int] = []    # For FIFO
        self.total_faults = 0
        self.total_hits = 0

    def access_page(self, page: int, current_time: int) -> bool:
        """
        Returns True if Page Hit, False if Page Fault.
        """
        if page in self.frames:
            self.total_hits += 1
            if self.algorithm == "LRU":
                if page in self.usage_history:
                    self.usage_history.remove(page)
                self.usage_history.append(page)
            return True
        
        # Page Fault
        self.total_faults += 1
        if None in self.frames:
            # Empty frame available
            idx = self.frames.index(None)
            self.frames[idx] = page
            self.fifo_queue.append(page)
            self.usage_history.append(page)
        else:
            # Replacement needed
            if self.algorithm == "FIFO":
                victim = self.fifo_queue.pop(0)
                idx = self.frames.index(victim)
                self.frames[idx] = page
                self.fifo_queue.append(page)
            elif self.algorithm == "LRU":
                victim = self.usage_history.pop(0)
                idx = self.frames.index(victim)
                self.frames[idx] = page
                self.usage_history.append(page)
        return False


class CPUScheduler:
    def __init__(self, processes: List[Process], num_frames: int = 3, paging_algo: str = "LRU", stall_penalty: int = 1):
        self.original_processes = copy.deepcopy(processes)
        self.processes = copy.deepcopy(processes)
        self.num_frames = num_frames
        self.paging_algo = paging_algo
        self.stall_penalty = stall_penalty

    def reset(self):
        self.processes = copy.deepcopy(self.original_processes)

    def run_simulation(self, cpu_algo: str, quantum: int = 2) -> Tuple[List[Dict], Dict]:
        """
        Runs CPU scheduling synchronized with Memory Paging.
        Returns execution timeline blocks and overall telemetry metrics.
        """
        self.reset()
        memory = MemorySimulator(self.num_frames, self.paging_algo, self.stall_penalty)
        
        timeline: List[Dict] = []
        current_time = 0
        n = len(self.processes)

        if cpu_algo == "FCFS":
            procs = sorted(self.processes, key=lambda x: x.arrival_time)
            for p in procs:
                if current_time < p.arrival_time:
                    timeline.append({
                        "Process": "IDLE",
                        "Start": current_time,
                        "Finish": p.arrival_time,
                        "Type": "Idle",
                        "Page": None,
                        "Fault": False
                    })
                    current_time = p.arrival_time
                
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time

                for step in range(p.burst_time):
                    fault_occurred = False
                    page_accessed = None
                    if p.pages:
                        page_accessed = p.pages[step % len(p.pages)]
                        hit = memory.access_page(page_accessed, current_time)
                        if not hit:
                            fault_occurred = True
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

                    timeline.append({
                        "Process": p.pid,
                        "Start": current_time,
                        "Finish": current_time + 1,
                        "Type": "Execution",
                        "Page": page_accessed,
                        "Fault": fault_occurred
                    })
                    current_time += 1
                
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time

        elif cpu_algo == "SJF":
            completed_set = set()
            while len(completed_set) < n:
                available = [p for p in self.processes if p.arrival_time <= current_time and p.pid not in completed_set]
                if not available:
                    next_arr = min(p.arrival_time for p in self.processes if p.pid not in completed_set)
                    timeline.append({
                        "Process": "IDLE",
                        "Start": current_time,
                        "Finish": next_arr,
                        "Type": "Idle",
                        "Page": None,
                        "Fault": False
                    })
                    current_time = next_arr
                    continue
                
                p = min(available, key=lambda x: x.burst_time)
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time

                for step in range(p.burst_time):
                    page_accessed = None
                    fault_occurred = False
                    if p.pages:
                        page_accessed = p.pages[step % len(p.pages)]
                        hit = memory.access_page(page_accessed, current_time)
                        if not hit:
                            fault_occurred = True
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

                    timeline.append({
                        "Process": p.pid,
                        "Start": current_time,
                        "Finish": current_time + 1,
                        "Type": "Execution",
                        "Page": page_accessed,
                        "Fault": fault_occurred
                    })
                    current_time += 1
                
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                completed_set.add(p.pid)

        elif cpu_algo == "SRTF":
            completed_set = set()
            while len(completed_set) < n:
                available = [p for p in self.processes if p.arrival_time <= current_time and p.pid not in completed_set]
                if not available:
                    next_arr = min(p.arrival_time for p in self.processes if p.pid not in completed_set)
                    timeline.append({
                        "Process": "IDLE",
                        "Start": current_time,
                        "Finish": next_arr,
                        "Type": "Idle",
                        "Page": None,
                        "Fault": False
                    })
                    current_time = next_arr
                    continue
                
                p = min(available, key=lambda x: x.remaining_time)
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time
                
                step = p.burst_time - p.remaining_time
                page_accessed = None
                fault_occurred = False
                if p.pages:
                    page_accessed = p.pages[step % len(p.pages)]
                    hit = memory.access_page(page_accessed, current_time)
                    if not hit:
                        fault_occurred = True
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

                timeline.append({
                    "Process": p.pid,
                    "Start": current_time,
                    "Finish": current_time + 1,
                    "Type": "Execution",
                    "Page": page_accessed,
                    "Fault": fault_occurred
                })
                current_time += 1
                p.remaining_time -= 1

                if p.remaining_time == 0:
                    p.completion_time = current_time
                    p.turnaround_time = p.completion_time - p.arrival_time
                    p.waiting_time = p.turnaround_time - p.burst_time
                    completed_set.add(p.pid)

        elif cpu_algo == "Round Robin":
            rq: List[Process] = []
            visited = set()
            
            def add_arrived(ct):
                for p in sorted(self.processes, key=lambda x: x.arrival_time):
                    if p.arrival_time <= ct and p.pid not in visited:
                        rq.append(p)
                        visited.add(p.pid)
            
            add_arrived(current_time)
            
            while rq or len(visited) < n:
                if not rq:
                    next_arr = min(p.arrival_time for p in self.processes if p.pid not in visited)
                    timeline.append({
                        "Process": "IDLE",
                        "Start": current_time,
                        "Finish": next_arr,
                        "Type": "Idle",
                        "Page": None,
                        "Fault": False
                    })
                    current_time = next_arr
                    add_arrived(current_time)
                    continue

                p = rq.pop(0)
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time
                
                exec_time = min(quantum, p.remaining_time)
                
                for _ in range(exec_time):
                    step = p.burst_time - p.remaining_time
                    page_accessed = None
                    fault_occurred = False
                    if p.pages:
                        page_accessed = p.pages[step % len(p.pages)]
                        hit = memory.access_page(page_accessed, current_time)
                        if not hit:
                            fault_occurred = True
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

                    timeline.append({
                        "Process": p.pid,
                        "Start": current_time,
                        "Finish": current_time + 1,
                        "Type": "Execution",
                        "Page": page_accessed,
                        "Fault": fault_occurred
                    })
                    current_time += 1
                    p.remaining_time -= 1
                    add_arrived(current_time)

                if p.remaining_time > 0:
                    rq.append(p)
                else:
                    p.completion_time = current_time
                    p.turnaround_time = p.completion_time - p.arrival_time
                    p.waiting_time = p.turnaround_time - p.burst_time

        elif cpu_algo == "Priority":
            completed_set = set()
            while len(completed_set) < n:
                available = [p for p in self.processes if p.arrival_time <= current_time and p.pid not in completed_set]
                if not available:
                    next_arr = min(p.arrival_time for p in self.processes if p.pid not in completed_set)
                    timeline.append({
                        "Process": "IDLE",
                        "Start": current_time,
                        "Finish": next_arr,
                        "Type": "Idle",
                        "Page": None,
                        "Fault": False
                    })
                    current_time = next_arr
                    continue
                
                p = min(available, key=lambda x: (x.priority, x.arrival_time))
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time

                for step in range(p.burst_time):
                    page_accessed = None
                    fault_occurred = False
                    if p.pages:
                        page_accessed = p.pages[step % len(p.pages)]
                        hit = memory.access_page(page_accessed, current_time)
                        if not hit:
                            fault_occurred = True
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

                    timeline.append({
                        "Process": p.pid,
                        "Start": current_time,
                        "Finish": current_time + 1,
                        "Type": "Execution",
                        "Page": page_accessed,
                        "Fault": fault_occurred
                    })
                    current_time += 1

                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                completed_set.add(p.pid)

        # Merge contiguous blocks for clean Gantt rendering
        merged_timeline = []
        for block in timeline:
            if merged_timeline and merged_timeline[-1]["Process"] == block["Process"] and merged_timeline[-1]["Type"] == block["Type"]:
                merged_timeline[-1]["Finish"] = block["Finish"]
            else:
                merged_timeline.append(block.copy())

        avg_tat = sum(p.turnaround_time for p in self.processes) / n
        avg_wt = sum(p.waiting_time for p in self.processes) / n
        avg_rt = sum(p.response_time for p in self.processes) / n
        total_stalls = sum(b["Finish"] - b["Start"] for b in timeline if b["Type"] == "Stall")
        total_idle = sum(b["Finish"] - b["Start"] for b in timeline if b["Type"] == "Idle")
        cpu_utilization = ((current_time - total_idle) / current_time * 100) if current_time > 0 else 0

        telemetry = {
            "Total Execution Time": current_time,
            "Average Turnaround Time": round(avg_tat, 2),
            "Average Waiting Time": round(avg_wt, 2),
            "Average Response Time": round(avg_rt, 2),
            "CPU Utilization (%)": round(cpu_utilization, 2),
            "Total Page Faults": memory.total_faults,
            "Total Page Hits": memory.total_hits,
            "Page Hit Rate (%)": round((memory.total_hits / (memory.total_hits + memory.total_faults) * 100) if (memory.total_hits + memory.total_faults) > 0 else 0, 2),
            "Stall Time Overhead": total_stalls,
            "Idle Time": total_idle
        }

        return merged_timeline, telemetry
