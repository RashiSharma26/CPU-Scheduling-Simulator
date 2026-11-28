import streamlit as st
import pandas as pd
import plotly.express as px
from collections import deque


# ============================================================
# FCFS
# ============================================================

def fcfs(processes):

    processes = sorted(
        processes,
        key=lambda x: (x["Arrival Time"], x["Process"])
    )

    current_time = 0
    results = []
    gantt = []

    for process in processes:

        if current_time < process["Arrival Time"]:
            current_time = process["Arrival Time"]

        start = current_time
        current_time += process["Burst Time"]
        completion = current_time

        turnaround = completion - process["Arrival Time"]
        waiting = turnaround - process["Burst Time"]

        results.append({
            "Process": process["Process"],
            "Arrival Time": process["Arrival Time"],
            "Burst Time": process["Burst Time"],
            "Priority": process["Priority"],
            "Completion Time": completion,
            "Turnaround Time": turnaround,
            "Waiting Time": waiting
        })

        gantt.append({
            "Process": process["Process"],
            "Start": start,
            "Finish": completion
        })

    return results, gantt


# ============================================================
# SJF - NON PREEMPTIVE
# ============================================================

def sjf(processes):

    remaining = processes.copy()

    current_time = 0
    results = []
    gantt = []

    while remaining:

        available = [
            p for p in remaining
            if p["Arrival Time"] <= current_time
        ]

        if not available:

            current_time = min(
                p["Arrival Time"]
                for p in remaining
            )

            continue

        process = min(
            available,
            key=lambda x: (
                x["Burst Time"],
                x["Arrival Time"],
                x["Process"]
            )
        )

        start = current_time

        current_time += process["Burst Time"]

        completion = current_time

        turnaround = (
            completion - process["Arrival Time"]
        )

        waiting = (
            turnaround - process["Burst Time"]
        )

        results.append({
            "Process": process["Process"],
            "Arrival Time": process["Arrival Time"],
            "Burst Time": process["Burst Time"],
            "Priority": process["Priority"],
            "Completion Time": completion,
            "Turnaround Time": turnaround,
            "Waiting Time": waiting
        })

        gantt.append({
            "Process": process["Process"],
            "Start": start,
            "Finish": completion
        })

        remaining.remove(process)

    return results, gantt


# ============================================================
# PRIORITY - NON PREEMPTIVE
# ============================================================

def priority_scheduling(processes):

    remaining = processes.copy()

    current_time = 0
    results = []
    gantt = []

    while remaining:

        available = [
            p for p in remaining
            if p["Arrival Time"] <= current_time
        ]

        if not available:

            current_time = min(
                p["Arrival Time"]
                for p in remaining
            )

            continue

        # Smaller number = higher priority
        process = min(
            available,
            key=lambda x: (
                x["Priority"],
                x["Arrival Time"],
                x["Process"]
            )
        )

        start = current_time

        current_time += process["Burst Time"]

        completion = current_time

        turnaround = (
            completion - process["Arrival Time"]
        )

        waiting = (
            turnaround - process["Burst Time"]
        )

        results.append({
            "Process": process["Process"],
            "Arrival Time": process["Arrival Time"],
            "Burst Time": process["Burst Time"],
            "Priority": process["Priority"],
            "Completion Time": completion,
            "Turnaround Time": turnaround,
            "Waiting Time": waiting
        })

        gantt.append({
            "Process": process["Process"],
            "Start": start,
            "Finish": completion
        })

        remaining.remove(process)

    return results, gantt


# ============================================================
# ROUND ROBIN
# ============================================================

def round_robin(processes, quantum):

    sorted_processes = sorted(
        processes,
        key=lambda x: (
            x["Arrival Time"],
            x["Process"]
        )
    )

    remaining_time = {
        p["Process"]: p["Burst Time"]
        for p in sorted_processes
    }

    completion_times = {}

    ready_queue = deque()

    gantt = []

    current_time = 0
    next_process = 0
    total = len(sorted_processes)

    while len(completion_times) < total:

        # Add processes that have arrived
        while (
            next_process < total
            and sorted_processes[next_process]["Arrival Time"]
            <= current_time
        ):

            ready_queue.append(
                sorted_processes[next_process]
            )

            next_process += 1

        # CPU idle
        if not ready_queue:

            if next_process < total:

                current_time = sorted_processes[
                    next_process
                ]["Arrival Time"]

                continue

        process = ready_queue.popleft()

        name = process["Process"]

        start = current_time

        execution_time = min(
            quantum,
            remaining_time[name]
        )

        current_time += execution_time

        remaining_time[name] -= execution_time

        gantt.append({
            "Process": name,
            "Start": start,
            "Finish": current_time
        })

        # Add processes that arrived while CPU was executing
        while (
            next_process < total
            and sorted_processes[next_process]["Arrival Time"]
            <= current_time
        ):

            ready_queue.append(
                sorted_processes[next_process]
            )

            next_process += 1

        # Process unfinished
        if remaining_time[name] > 0:

            ready_queue.append(process)

        # Process finished
        else:

            completion_times[name] = current_time

    results = []

    for process in sorted_processes:

        name = process["Process"]

        completion = completion_times[name]

        turnaround = (
            completion - process["Arrival Time"]
        )

        waiting = (
            turnaround - process["Burst Time"]
        )

        results.append({
            "Process": name,
            "Arrival Time": process["Arrival Time"],
            "Burst Time": process["Burst Time"],
            "Priority": process["Priority"],
            "Completion Time": completion,
            "Turnaround Time": turnaround,
            "Waiting Time": waiting
        })

    return results, gantt


# ============================================================
# PERFORMANCE CALCULATIONS
# ============================================================

def calculate_performance(processes, results, gantt):

    result_df = pd.DataFrame(results)

    avg_waiting = result_df[
        "Waiting Time"
    ].mean()

    avg_turnaround = result_df[
        "Turnaround Time"
    ].mean()

    total_burst = sum(
        p["Burst Time"]
        for p in processes
    )

    # Beginning of simulation
    simulation_start = min(
        0,
        min(p["Arrival Time"] for p in processes)
    )

    # Last finishing time
    simulation_end = max(
        item["Finish"]
        for item in gantt
    )

    total_time = simulation_end - simulation_start

    # CPU busy time is total burst time
    busy_time = total_burst

    idle_time = total_time - busy_time

    if total_time > 0:

        cpu_utilization = (
            busy_time / total_time
        ) * 100

        throughput = (
            len(processes) / total_time
        )

    else:

        cpu_utilization = 0
        throughput = 0

    return {
        "Average Waiting Time": avg_waiting,
        "Average Turnaround Time": avg_turnaround,
        "CPU Utilization": cpu_utilization,
        "Idle Time": idle_time,
        "Total Time": total_time,
        "Throughput": throughput
    }


# ============================================================
# GANTT CHART
# ============================================================

def display_gantt_chart(gantt):

    gantt_df = pd.DataFrame(gantt)

    gantt_df["Duration"] = (
        gantt_df["Finish"] -
        gantt_df["Start"]
    )

    fig = px.bar(
        gantt_df,
        x="Duration",
        y="Process",
        base="Start",
        orientation="h",
        text="Process",
        title="CPU Execution Timeline"
    )

    fig.update_traces(
        textposition="inside"
    )

    fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Process",
        showlegend=False,
        height=400
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# DISPLAY SINGLE ALGORITHM RESULT
# ============================================================

def display_results(
    processes,
    results,
    gantt,
    algorithm_name
):

    result_df = pd.DataFrame(results)

    performance = calculate_performance(
        processes,
        results,
        gantt
    )

    st.success(
        f"{algorithm_name} simulation completed successfully!"
    )

    st.divider()

    # --------------------------------------------------------
    # RESULTS TABLE
    # --------------------------------------------------------

    st.subheader("📊 Scheduling Results")

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # PERFORMANCE
    # --------------------------------------------------------

    st.subheader("📌 Performance Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Average Waiting Time",
            f"{performance['Average Waiting Time']:.2f}"
        )

    with col2:

        st.metric(
            "Average Turnaround Time",
            f"{performance['Average Turnaround Time']:.2f}"
        )

    with col3:

        st.metric(
            "CPU Utilization",
            f"{performance['CPU Utilization']:.2f}%"
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        st.metric(
            "Throughput",
            f"{performance['Throughput']:.3f}"
        )

    with col5:

        st.metric(
            "CPU Idle Time",
            f"{performance['Idle Time']}"
        )

    with col6:

        st.metric(
            "Total Simulation Time",
            f"{performance['Total Time']}"
        )

    # --------------------------------------------------------
    # GANTT
    # --------------------------------------------------------

    st.subheader("📈 Gantt Chart")

    display_gantt_chart(gantt)

    # --------------------------------------------------------
    # EXECUTION ORDER
    # --------------------------------------------------------

    st.write("**Execution Order:**")

    gantt_text = ""

    for item in gantt:

        gantt_text += (
            f"| {item['Process']} "
            f"({item['Start']} → {item['Finish']}) "
        )

    gantt_text += "|"

    st.code(gantt_text)


# ============================================================
# COMPARE ALL ALGORITHMS
# ============================================================

def compare_algorithms(processes, quantum):

    comparison = []

    # --------------------------------------------------------
    # FCFS
    # --------------------------------------------------------

    fcfs_results, fcfs_gantt = fcfs(
        processes
    )

    fcfs_perf = calculate_performance(
        processes,
        fcfs_results,
        fcfs_gantt
    )

    comparison.append({
        "Algorithm": "FCFS",
        **fcfs_perf
    })

    # --------------------------------------------------------
    # SJF
    # --------------------------------------------------------

    sjf_results, sjf_gantt = sjf(
        processes
    )

    sjf_perf = calculate_performance(
        processes,
        sjf_results,
        sjf_gantt
    )

    comparison.append({
        "Algorithm": "SJF",
        **sjf_perf
    })

    # --------------------------------------------------------
    # PRIORITY
    # --------------------------------------------------------

    priority_results, priority_gantt = (
        priority_scheduling(processes)
    )

    priority_perf = calculate_performance(
        processes,
        priority_results,
        priority_gantt
    )

    comparison.append({
        "Algorithm": "Priority",
        **priority_perf
    })

    # --------------------------------------------------------
    # ROUND ROBIN
    # --------------------------------------------------------

    rr_results, rr_gantt = round_robin(
        processes,
        quantum
    )

    rr_perf = calculate_performance(
        processes,
        rr_results,
        rr_gantt
    )

    comparison.append({
        "Algorithm": f"Round Robin (q={quantum})",
        **rr_perf
    })

    return pd.DataFrame(comparison)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="💻",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.title(
    "💻 CPU Scheduling Algorithm Simulator"
)

st.write(
    "Simulate, visualize and compare CPU scheduling algorithms."
)

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header(
    "⚙️ Simulation Settings"
)

algorithm = st.sidebar.selectbox(
    "Select Scheduling Algorithm",
    [
        "FCFS",
        "SJF",
        "Priority Scheduling",
        "Round Robin"
    ]
)


# ============================================================
# TIME QUANTUM
# ============================================================

time_quantum = st.sidebar.number_input(
    "Round Robin Time Quantum",
    min_value=1,
    value=2
)


if algorithm == "Priority Scheduling":

    st.sidebar.info(
        "Smaller number = Higher priority\n\n"
        "Priority 1 > Priority 2 > Priority 3"
    )


# ============================================================
# INPUT
# ============================================================

st.subheader(
    "📋 Process Input"
)

num_processes = st.number_input(
    "Number of Processes",
    min_value=1,
    max_value=10,
    value=4
)

processes = []


for i in range(int(num_processes)):

    st.markdown(
        f"### Process P{i + 1}"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        arrival = st.number_input(
            "Arrival Time",
            min_value=0,
            value=i,
            key=f"arrival_{i}"
        )

    with col2:

        burst = st.number_input(
            "Burst Time",
            min_value=1,
            value=5,
            key=f"burst_{i}"
        )

    with col3:

        priority = st.number_input(
            "Priority",
            min_value=1,
            value=1,
            key=f"priority_{i}"
        )

    processes.append({
        "Process": f"P{i + 1}",
        "Arrival Time": arrival,
        "Burst Time": burst,
        "Priority": priority
    })


# ============================================================
# INPUT TABLE
# ============================================================

st.divider()

st.subheader(
    "📊 Process Table"
)

input_df = pd.DataFrame(processes)

st.dataframe(
    input_df,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# BUTTONS
# ============================================================

st.divider()

button_col1, button_col2 = st.columns(2)


# ============================================================
# RUN SELECTED ALGORITHM
# ============================================================

with button_col1:

    run_button = st.button(
        "▶️ Run Selected Algorithm",
        type="primary",
        use_container_width=True
    )


# ============================================================
# COMPARE BUTTON
# ============================================================

with button_col2:

    compare_button = st.button(
        "📊 Compare All Algorithms",
        use_container_width=True
    )


# ============================================================
# RUN ALGORITHM
# ============================================================

if run_button:

    if algorithm == "FCFS":

        results, gantt = fcfs(
            processes
        )

        display_results(
            processes,
            results,
            gantt,
            "FCFS"
        )

    elif algorithm == "SJF":

        results, gantt = sjf(
            processes
        )

        display_results(
            processes,
            results,
            gantt,
            "SJF"
        )

    elif algorithm == "Priority Scheduling":

        results, gantt = priority_scheduling(
            processes
        )

        display_results(
            processes,
            results,
            gantt,
            "Priority Scheduling"
        )

    elif algorithm == "Round Robin":

        results, gantt = round_robin(
            processes,
            time_quantum
        )

        display_results(
            processes,
            results,
            gantt,
            f"Round Robin (Quantum = {time_quantum})"
        )


# ============================================================
# COMPARE ALGORITHMS
# ============================================================

if compare_button:

    st.success(
        "Algorithm comparison completed!"
    )

    st.divider()

    st.header(
        "🏆 Algorithm Performance Comparison"
    )

    comparison_df = compare_algorithms(
        processes,
        time_quantum
    )

    # --------------------------------------------------------
    # CLEAN TABLE
    # --------------------------------------------------------

    display_comparison = comparison_df.copy()

    numeric_columns = [
        "Average Waiting Time",
        "Average Turnaround Time",
        "CPU Utilization",
        "Throughput"
    ]

    display_comparison[
        numeric_columns
    ] = display_comparison[
        numeric_columns
    ].round(2)

    st.dataframe(
        display_comparison,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # WAITING TIME GRAPH
    # --------------------------------------------------------

    st.subheader(
        "⏳ Average Waiting Time Comparison"
    )

    waiting_fig = px.bar(
        comparison_df,
        x="Algorithm",
        y="Average Waiting Time",
        text_auto=".2f",
        title="Average Waiting Time"
    )

    st.plotly_chart(
        waiting_fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # TURNAROUND GRAPH
    # --------------------------------------------------------

    st.subheader(
        "🔄 Average Turnaround Time Comparison"
    )

    turnaround_fig = px.bar(
        comparison_df,
        x="Algorithm",
        y="Average Turnaround Time",
        text_auto=".2f",
        title="Average Turnaround Time"
    )

    st.plotly_chart(
        turnaround_fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # FIND BEST ALGORITHM
    # --------------------------------------------------------

    best_waiting = comparison_df.loc[
        comparison_df[
            "Average Waiting Time"
        ].idxmin()
    ]

    best_turnaround = comparison_df.loc[
        comparison_df[
            "Average Turnaround Time"
        ].idxmin()
    ]

    st.subheader(
        "🏆 Best Performance"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Lowest Average Waiting Time",
            best_waiting["Algorithm"],
            f"{best_waiting['Average Waiting Time']:.2f}"
        )

    with col2:

        st.metric(
            "Lowest Average Turnaround Time",
            best_turnaround["Algorithm"],
            f"{best_turnaround['Average Turnaround Time']:.2f}"
        )

    st.info(
        "The best scheduling algorithm depends on the "
        "process workload. No single algorithm is always "
        "best for every possible set of processes."
    )


# ============================================================
# THEORY / FORMULAS
# ============================================================

st.divider()

with st.expander(
    "📚 Scheduling Formulas & Concepts"
):

    st.markdown(
        """
### Important Terms

**Arrival Time (AT)**  
Time at which a process enters the ready queue.

**Burst Time (BT)**  
Amount of CPU time required by the process.

**Completion Time (CT)**  
Time at which the process finishes execution.

---

### Turnaround Time

**TAT = CT - AT**

Turnaround time represents the total time spent by
a process in the system.

---

### Waiting Time

**WT = TAT - BT**

Waiting time represents the total time the process
spends waiting for the CPU.

---

### CPU Utilization

**CPU Utilization = (CPU Busy Time / Total Time) × 100**

Higher CPU utilization means the CPU spends less time idle.

---

### Throughput

**Throughput = Number of Completed Processes / Total Time**

It tells us how many processes are completed per unit time.

---

### FCFS

First Come First Serve executes processes according to
their arrival order.

It is a **non-preemptive** scheduling algorithm.

---

### SJF

Shortest Job First selects the available process with
the smallest burst time.

This simulator implements **Non-Preemptive SJF**.

---

### Priority Scheduling

The available process with the highest priority is selected.

In this simulator:

**Smaller priority number = Higher priority**

This implementation is **non-preemptive**.

---

### Round Robin

Round Robin gives each process a fixed amount of CPU time
called the **Time Quantum**.

If the process does not finish within its quantum, it is
preempted and placed at the end of the ready queue.

Therefore, Round Robin is a **preemptive scheduling algorithm**.
"""
    )