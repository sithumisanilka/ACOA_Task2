import csv
import os
import statistics
import matplotlib.pyplot as plt

# =========================
# PATH SETUP
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
GRAPHS_DIR = os.path.join(BASE_DIR, "graphs")

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(GRAPHS_DIR, exist_ok=True)

MODULE1_CSV = os.path.join(RESULTS_DIR, "module1_parallelism_results.csv")
MODULE2_CSV = os.path.join(RESULTS_DIR, "module2_scheduling_results.csv")
MODULE3_CSV = os.path.join(RESULTS_DIR, "module3_bus_results.csv")
MODULE4_CSV = os.path.join(RESULTS_DIR, "module4_cache_results.csv")

SUMMARY_CSV = os.path.join(RESULTS_DIR, "module5_summary_results.csv")

GRAPH1 = os.path.join(GRAPHS_DIR, "module5_avg_execution_time.png")
GRAPH2 = os.path.join(GRAPHS_DIR, "module5_avg_cpu_usage.png")
GRAPH3 = os.path.join(GRAPHS_DIR, "module5_avg_memory_usage.png")
GRAPH4 = os.path.join(GRAPHS_DIR, "module5_module1_speedup_comparison.png")
GRAPH5 = os.path.join(GRAPHS_DIR, "module5_module1_efficiency_comparison.png")


# =========================
# HELPER FUNCTIONS
# =========================
def file_exists(path):
    return os.path.exists(path)


def safe_mean(values):
    return statistics.mean(values) if values else 0.0


def print_divider(length=95):
    print("=" * length)


# =========================
# MODULE 1 LOADER
# =========================
def load_module1():
    if not file_exists(MODULE1_CSV):
        print(f"Warning: {MODULE1_CSV} not found.")
        return None

    execution_times = []
    cpu_usages = []
    memory_usages = []

    threading_workers = []
    threading_speedups = []
    threading_efficiencies = []

    multiprocessing_workers = []
    multiprocessing_speedups = []
    multiprocessing_efficiencies = []

    with open(MODULE1_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            method = row["Method"]
            workers = int(row["Workers"])
            exec_time = float(row["Execution Time (s)"])
            cpu = float(row["CPU Usage (%)"])
            memory = float(row["Memory Usage (MB)"])

            execution_times.append(exec_time)
            cpu_usages.append(cpu)
            memory_usages.append(memory)

            if method == "Threading":
                threading_workers.append(workers)
                threading_speedups.append(float(row["Speedup"]))
                threading_efficiencies.append(float(row["Efficiency"]))

            elif method == "Multiprocessing":
                multiprocessing_workers.append(workers)
                multiprocessing_speedups.append(float(row["Speedup"]))
                multiprocessing_efficiencies.append(float(row["Efficiency"]))

    return {
        "module": "Module 1 - Parallelism",
        "avg_time": safe_mean(execution_times),
        "avg_cpu": safe_mean(cpu_usages),
        "avg_memory": safe_mean(memory_usages),
        "threading_workers": threading_workers,
        "threading_speedups": threading_speedups,
        "threading_efficiencies": threading_efficiencies,
        "multiprocessing_workers": multiprocessing_workers,
        "multiprocessing_speedups": multiprocessing_speedups,
        "multiprocessing_efficiencies": multiprocessing_efficiencies,
    }


# =========================
# MODULE 2 LOADER
# =========================
def load_module2():
    if not file_exists(MODULE2_CSV):
        print(f"Warning: {MODULE2_CSV} not found.")
        return None

    execution_times = []
    cpu_usages = []
    memory_usages = []

    with open(MODULE2_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            execution_times.append(float(row["Execution Time (s)"]))
            cpu_usages.append(float(row["CPU Usage (%)"]))
            memory_usages.append(float(row["Memory Usage (MB)"]))

    return {
        "module": "Module 2 - Scheduling",
        "avg_time": safe_mean(execution_times),
        "avg_cpu": safe_mean(cpu_usages),
        "avg_memory": safe_mean(memory_usages),
    }


# =========================
# MODULE 3 LOADER
# =========================
def load_module3():
    if not file_exists(MODULE3_CSV):
        print(f"Warning: {MODULE3_CSV} not found.")
        return None

    execution_times = []
    cpu_usages = []
    memory_usages = []

    with open(MODULE3_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            execution_times.append(float(row["Execution Time (s)"]))
            cpu_usages.append(float(row["CPU Usage (%)"]))
            memory_usages.append(float(row["Memory Usage (MB)"]))

    return {
        "module": "Module 3 - Bus",
        "avg_time": safe_mean(execution_times),
        "avg_cpu": safe_mean(cpu_usages),
        "avg_memory": safe_mean(memory_usages),
    }


# =========================
# MODULE 4 LOADER
# =========================
def load_module4():
    if not file_exists(MODULE4_CSV):
        print(f"Warning: {MODULE4_CSV} not found.")
        return None

    execution_times = []
    cpu_usages = []
    memory_usages = []

    with open(MODULE4_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            execution_times.append(float(row["Execution Time (s)"]))
            cpu_usages.append(float(row["CPU Usage (%)"]))
            # Module 4 may or may not have memory, depending on which version you used.
            if "Memory Usage (MB)" in row and row["Memory Usage (MB)"].strip() != "":
                memory_usages.append(float(row["Memory Usage (MB)"]))

    return {
        "module": "Module 4 - Cache Coherence",
        "avg_time": safe_mean(execution_times),
        "avg_cpu": safe_mean(cpu_usages),
        "avg_memory": safe_mean(memory_usages),
    }


# =========================
# SAVE SUMMARY CSV
# =========================
def save_summary_csv(summary_rows):
    headers = ["Module", "Average Execution Time (s)", "Average CPU Usage (%)", "Average Memory Usage (MB)"]

    with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(summary_rows)


# =========================
# PRINT SUMMARY TABLE
# =========================
def print_summary(summary_rows):
    print("\nModule 5 - Performance Evaluation Summary")
    print_divider(95)
    print(f"{'Module':<32}{'Avg Time (s)':<18}{'Avg CPU (%)':<18}{'Avg Memory (MB)':<18}")
    print_divider(95)

    for row in summary_rows:
        module, avg_time, avg_cpu, avg_memory = row
        print(f"{module:<32}{avg_time:<18.4f}{avg_cpu:<18.2f}{avg_memory:<18.2f}")

    print_divider(95)


# =========================
# GRAPH 1: AVG EXECUTION TIME
# =========================
def plot_avg_execution_time(summary_rows):
    modules = [row[0] for row in summary_rows]
    avg_times = [row[1] for row in summary_rows]

    plt.figure(figsize=(10, 6))
    plt.bar(modules, avg_times)
    plt.xlabel("Module")
    plt.ylabel("Average Execution Time (s)")
    plt.title("Module 5: Average Execution Time by Module")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(GRAPH1, dpi=300)
    plt.close()


# =========================
# GRAPH 2: AVG CPU USAGE
# =========================
def plot_avg_cpu_usage(summary_rows):
    modules = [row[0] for row in summary_rows]
    avg_cpu = [row[2] for row in summary_rows]

    plt.figure(figsize=(10, 6))
    plt.bar(modules, avg_cpu)
    plt.xlabel("Module")
    plt.ylabel("Average CPU Usage (%)")
    plt.title("Module 5: Average CPU Usage by Module")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(GRAPH2, dpi=300)
    plt.close()


# =========================
# GRAPH 3: AVG MEMORY USAGE
# =========================
def plot_avg_memory_usage(summary_rows):
    modules = [row[0] for row in summary_rows]
    avg_memory = [row[3] for row in summary_rows]

    plt.figure(figsize=(10, 6))
    plt.bar(modules, avg_memory)
    plt.xlabel("Module")
    plt.ylabel("Average Memory Usage (MB)")
    plt.title("Module 5: Average Memory Usage by Module")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(GRAPH3, dpi=300)
    plt.close()


# =========================
# GRAPH 4: MODULE 1 SPEEDUP COMPARISON
# =========================
def plot_module1_speedup(module1_data):
    if module1_data is None:
        return

    plt.figure(figsize=(9, 6))
    plt.plot(module1_data["threading_workers"], module1_data["threading_speedups"], marker='o', label='Threading Speedup')
    plt.plot(module1_data["multiprocessing_workers"], module1_data["multiprocessing_speedups"], marker='o', label='Multiprocessing Speedup')
    plt.xlabel("Number of Workers")
    plt.ylabel("Speedup")
    plt.title("Module 5: Module 1 Speedup Comparison")
    plt.xticks([2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH4, dpi=300)
    plt.close()


# =========================
# GRAPH 5: MODULE 1 EFFICIENCY COMPARISON
# =========================
def plot_module1_efficiency(module1_data):
    if module1_data is None:
        return

    plt.figure(figsize=(9, 6))
    plt.plot(module1_data["threading_workers"], module1_data["threading_efficiencies"], marker='o', label='Threading Efficiency')
    plt.plot(module1_data["multiprocessing_workers"], module1_data["multiprocessing_efficiencies"], marker='o', label='Multiprocessing Efficiency')
    plt.xlabel("Number of Workers")
    plt.ylabel("Efficiency")
    plt.title("Module 5: Module 1 Efficiency Comparison")
    plt.xticks([2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH5, dpi=300)
    plt.close()


# =========================
# MAIN
# =========================
def main():
    module1 = load_module1()
    module2 = load_module2()
    module3 = load_module3()
    module4 = load_module4()

    loaded_modules = [m for m in [module1, module2, module3, module4] if m is not None]

    if not loaded_modules:
        print("No module result files found. Run Modules 1-4 first.")
        return

    summary_rows = []
    for module in loaded_modules:
        summary_rows.append([
            module["module"],
            round(module["avg_time"], 4),
            round(module["avg_cpu"], 2),
            round(module["avg_memory"], 2),
        ])

    save_summary_csv(summary_rows)
    print_summary(summary_rows)

    plot_avg_execution_time(summary_rows)
    plot_avg_cpu_usage(summary_rows)
    plot_avg_memory_usage(summary_rows)
    plot_module1_speedup(module1)
    plot_module1_efficiency(module1)

    print("\nSummary CSV saved to:")
    print(SUMMARY_CSV)

    print("\nGraphs saved to:")
    print(GRAPH1)
    print(GRAPH2)
    print(GRAPH3)
    if module1 is not None:
        print(GRAPH4)
        print(GRAPH5)


if __name__ == "__main__":
    main()