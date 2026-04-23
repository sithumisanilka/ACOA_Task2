import csv
import os
import matplotlib.pyplot as plt

# =========================
# PATH SETUP
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
GRAPHS_DIR = os.path.join(BASE_DIR, "graphs")

os.makedirs(GRAPHS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module1_parallelism_results.csv")

EXEC_TIME_GRAPH = os.path.join(GRAPHS_DIR, "module1_execution_time.png")
SPEEDUP_GRAPH = os.path.join(GRAPHS_DIR, "module1_speedup_vs_amdahl.png")
EFFICIENCY_GRAPH = os.path.join(GRAPHS_DIR, "module1_efficiency.png")
CPU_GRAPH = os.path.join(GRAPHS_DIR, "module1_cpu_utilization.png")


# =========================
# AMDahl'S LAW
# =========================
def amdahl_speedup(num_workers, parallel_fraction=0.90):
    """
    Amdahl's Law:
    Speedup = 1 / ((1 - p) + p / n)

    where:
    p = parallel fraction
    n = number of workers
    """
    return 1 / ((1 - parallel_fraction) + (parallel_fraction / num_workers))


# =========================
# READ CSV DATA
# =========================
def read_results():
    sequential_time = None

    thread_workers = []
    thread_times = []
    thread_speedups = []
    thread_efficiencies = []
    thread_cpu = []

    process_workers = []
    process_times = []
    process_speedups = []
    process_efficiencies = []
    process_cpu = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            method = row["Method"]
            workers = int(row["Workers"])
            exec_time = float(row["Execution Time (s)"])
            speedup = float(row["Speedup"])
            efficiency = float(row["Efficiency"])
            cpu_usage = float(row["CPU Usage (%)"])

            if method == "Sequential":
                sequential_time = exec_time

            elif method == "Threading":
                thread_workers.append(workers)
                thread_times.append(exec_time)
                thread_speedups.append(speedup)
                thread_efficiencies.append(efficiency)
                thread_cpu.append(cpu_usage)

            elif method == "Multiprocessing":
                process_workers.append(workers)
                process_times.append(exec_time)
                process_speedups.append(speedup)
                process_efficiencies.append(efficiency)
                process_cpu.append(cpu_usage)

    return {
        "sequential_time": sequential_time,
        "thread_workers": thread_workers,
        "thread_times": thread_times,
        "thread_speedups": thread_speedups,
        "thread_efficiencies": thread_efficiencies,
        "thread_cpu": thread_cpu,
        "process_workers": process_workers,
        "process_times": process_times,
        "process_speedups": process_speedups,
        "process_efficiencies": process_efficiencies,
        "process_cpu": process_cpu,
    }


# =========================
# GRAPH 1: EXECUTION TIME
# =========================
def plot_execution_time(data):
    plt.figure(figsize=(9, 6))

    # Sequential baseline repeated for comparison
    baseline_x = [1, 2, 4, 8]
    baseline_y = [data["sequential_time"]] * 4

    plt.plot(baseline_x, baseline_y, marker='o', label='Sequential')
    plt.plot(data["thread_workers"], data["thread_times"], marker='o', label='Threading')
    plt.plot(data["process_workers"], data["process_times"], marker='o', label='Multiprocessing')

    plt.xlabel("Number of Workers")
    plt.ylabel("Execution Time (s)")
    plt.title("Execution Time vs Number of Workers")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(EXEC_TIME_GRAPH, dpi=300)
    plt.close()


# =========================
# GRAPH 2: SPEEDUP VS AMDAHL
# =========================
def plot_speedup_vs_amdahl(data):
    plt.figure(figsize=(9, 6))

    amdahl_x = [1, 2, 4, 8]
    amdahl_y = [amdahl_speedup(n, parallel_fraction=0.90) for n in amdahl_x]

    # Add sequential point for both real curves
    thread_x = [1] + data["thread_workers"]
    thread_y = [1.0] + data["thread_speedups"]

    process_x = [1] + data["process_workers"]
    process_y = [1.0] + data["process_speedups"]

    plt.plot(thread_x, thread_y, marker='o', label='Threading Speedup')
    plt.plot(process_x, process_y, marker='o', label='Multiprocessing Speedup')
    plt.plot(amdahl_x, amdahl_y, marker='o', linestyle='--', label="Amdahl's Law Prediction (p=0.90)")

    plt.xlabel("Number of Workers")
    plt.ylabel("Speedup")
    plt.title("Speedup vs Number of Workers with Amdahl's Law")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(SPEEDUP_GRAPH, dpi=300)
    plt.close()


# =========================
# GRAPH 3: EFFICIENCY
# =========================
def plot_efficiency(data):
    plt.figure(figsize=(9, 6))

    # Add sequential point
    thread_x = [1] + data["thread_workers"]
    thread_y = [1.0] + data["thread_efficiencies"]

    process_x = [1] + data["process_workers"]
    process_y = [1.0] + data["process_efficiencies"]

    plt.plot(thread_x, thread_y, marker='o', label='Threading Efficiency')
    plt.plot(process_x, process_y, marker='o', label='Multiprocessing Efficiency')

    plt.xlabel("Number of Workers")
    plt.ylabel("Efficiency")
    plt.title("Efficiency vs Number of Workers")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(EFFICIENCY_GRAPH, dpi=300)
    plt.close()


# =========================
# GRAPH 4: CPU UTILIZATION
# =========================
def plot_cpu_utilization(data):
    plt.figure(figsize=(9, 6))

    # Sequential CPU point repeated for baseline visibility
    # We can read it again from CSV by storing later if needed,
    # but for now only compare threading and multiprocessing.
    plt.plot(data["thread_workers"], data["thread_cpu"], marker='o', label='Threading CPU Usage')
    plt.plot(data["process_workers"], data["process_cpu"], marker='o', label='Multiprocessing CPU Usage')

    plt.xlabel("Number of Workers")
    plt.ylabel("CPU Utilization (%)")
    plt.title("CPU Utilization vs Number of Workers")
    plt.xticks([2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(CPU_GRAPH, dpi=300)
    plt.close()


# =========================
# MAIN
# =========================
def main():
    if not os.path.exists(CSV_FILE):
        print(f"CSV file not found:\n{CSV_FILE}")
        print("Run module1_parallelism.py first.")
        return

    data = read_results()

    plot_execution_time(data)
    plot_speedup_vs_amdahl(data)
    plot_efficiency(data)
    plot_cpu_utilization(data)

    print("All Module 1 graphs created successfully.\n")
    print(f"1. {EXEC_TIME_GRAPH}")
    print(f"2. {SPEEDUP_GRAPH}")
    print(f"3. {EFFICIENCY_GRAPH}")
    print(f"4. {CPU_GRAPH}")


if __name__ == "__main__":
    main()