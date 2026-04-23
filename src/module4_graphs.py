import csv
import os
import matplotlib.pyplot as plt

# =========================
# PATHS
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
GRAPHS_DIR = os.path.join(BASE_DIR, "graphs")

os.makedirs(GRAPHS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module4_cache_results.csv")

EXEC_TIME_GRAPH = os.path.join(GRAPHS_DIR, "module4_execution_time.png")
SPEEDUP_GRAPH = os.path.join(GRAPHS_DIR, "module4_speedup_vs_amdahl.png")
EFFICIENCY_GRAPH = os.path.join(GRAPHS_DIR, "module4_efficiency.png")
CPU_GRAPH = os.path.join(GRAPHS_DIR, "module4_cpu_utilization.png")


# =========================
# AMDahl'S LAW
# =========================
def amdahl_speedup(num_workers, parallel_fraction=0.85):
    return 1 / ((1 - parallel_fraction) + (parallel_fraction / num_workers))


# =========================
# READ CSV
# =========================
def read_results():
    true_x, true_t, true_s, true_e, true_cpu = [], [], [], [], []
    false_x, false_t, false_s, false_e, false_cpu = [], [], [], [], []
    padded_x, padded_t, padded_s, padded_e, padded_cpu = [], [], [], [], []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            scenario = row["Scenario"]
            processes = int(row["Processes"])
            exec_time = float(row["Execution Time (s)"])
            speedup = float(row["Speedup"])
            efficiency = float(row["Efficiency"])
            cpu_usage = float(row["CPU Usage (%)"])

            if scenario == "True Sharing":
                true_x.append(processes)
                true_t.append(exec_time)
                true_s.append(speedup)
                true_e.append(efficiency)
                true_cpu.append(cpu_usage)

            elif scenario == "False Sharing":
                false_x.append(processes)
                false_t.append(exec_time)
                false_s.append(speedup)
                false_e.append(efficiency)
                false_cpu.append(cpu_usage)

            elif scenario == "Padded":
                padded_x.append(processes)
                padded_t.append(exec_time)
                padded_s.append(speedup)
                padded_e.append(efficiency)
                padded_cpu.append(cpu_usage)

    return {
        "true_x": true_x,
        "true_t": true_t,
        "true_s": true_s,
        "true_e": true_e,
        "true_cpu": true_cpu,
        "false_x": false_x,
        "false_t": false_t,
        "false_s": false_s,
        "false_e": false_e,
        "false_cpu": false_cpu,
        "padded_x": padded_x,
        "padded_t": padded_t,
        "padded_s": padded_s,
        "padded_e": padded_e,
        "padded_cpu": padded_cpu,
    }


# =========================
# GRAPH 1: EXECUTION TIME
# =========================
def plot_execution_time(data):
    plt.figure(figsize=(9, 6))

    plt.plot(data["true_x"], data["true_t"], marker='o', label='True Sharing')
    plt.plot(data["false_x"], data["false_t"], marker='o', label='False Sharing')
    plt.plot(data["padded_x"], data["padded_t"], marker='o', label='Padded')

    plt.xlabel("Number of Processes")
    plt.ylabel("Execution Time (s)")
    plt.title("Module 4: Execution Time vs Number of Processes")
    plt.xticks([2, 4, 8])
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

    amdahl_x = [2, 4, 8]
    amdahl_y = [amdahl_speedup(n, parallel_fraction=0.85) for n in amdahl_x]

    plt.plot(data["true_x"], data["true_s"], marker='o', label='True Sharing Speedup')
    plt.plot(data["false_x"], data["false_s"], marker='o', label='False Sharing Speedup')
    plt.plot(data["padded_x"], data["padded_s"], marker='o', label='Padded Speedup')
    plt.plot(amdahl_x, amdahl_y, marker='o', linestyle='--', label="Amdahl's Law Prediction (p=0.85)")

    plt.xlabel("Number of Processes")
    plt.ylabel("Speedup")
    plt.title("Module 4: Speedup vs Number of Processes with Amdahl's Law")
    plt.xticks([2, 4, 8])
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

    plt.plot(data["true_x"], data["true_e"], marker='o', label='True Sharing Efficiency')
    plt.plot(data["false_x"], data["false_e"], marker='o', label='False Sharing Efficiency')
    plt.plot(data["padded_x"], data["padded_e"], marker='o', label='Padded Efficiency')

    plt.xlabel("Number of Processes")
    plt.ylabel("Efficiency")
    plt.title("Module 4: Efficiency vs Number of Processes")
    plt.xticks([2, 4, 8])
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

    plt.plot(data["true_x"], data["true_cpu"], marker='o', label='True Sharing CPU')
    plt.plot(data["false_x"], data["false_cpu"], marker='o', label='False Sharing CPU')
    plt.plot(data["padded_x"], data["padded_cpu"], marker='o', label='Padded CPU')

    plt.xlabel("Number of Processes")
    plt.ylabel("CPU Utilization (%)")
    plt.title("Module 4: CPU Utilization vs Number of Processes")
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
        print("Run module4_cache.py first.")
        return

    data = read_results()

    plot_execution_time(data)
    plot_speedup_vs_amdahl(data)
    plot_efficiency(data)
    plot_cpu_utilization(data)

    print("All Module 4 graphs created successfully.\n")
    print(f"1. {EXEC_TIME_GRAPH}")
    print(f"2. {SPEEDUP_GRAPH}")
    print(f"3. {EFFICIENCY_GRAPH}")
    print(f"4. {CPU_GRAPH}")


if __name__ == "__main__":
    main()