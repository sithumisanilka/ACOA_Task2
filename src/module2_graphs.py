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

CSV_FILE = os.path.join(RESULTS_DIR, "module2_scheduling_results.csv")


# =========================
# AMDAHL'S LAW
# =========================
def amdahl_speedup(num_workers, parallel_fraction=0.85):
    return 1 / ((1 - parallel_fraction) + (parallel_fraction / num_workers))


# =========================
# READ CSV (SORTED)
# =========================
def read_results():
    data = {}

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            scenario = row["Scenario"]
            method = row["Method"]
            processes = int(row["Processes"])
            exec_time = float(row["Execution Time (s)"])
            cpu_usage = float(row["CPU Usage (%)"])

            if scenario not in data:
                data[scenario] = {
                    "Static": {"x": [], "time": [], "cpu": []},
                    "Dynamic": {"x": [], "time": [], "cpu": []},
                }

            data[scenario][method]["x"].append(processes)
            data[scenario][method]["time"].append(exec_time)
            data[scenario][method]["cpu"].append(cpu_usage)

    # 🔥 SORT DATA (VERY IMPORTANT)
    for scenario in data:
        for method in ["Static", "Dynamic"]:
            combined = list(zip(
                data[scenario][method]["x"],
                data[scenario][method]["time"],
                data[scenario][method]["cpu"]
            ))

            combined.sort()  # sort by processes

            x, time, cpu = zip(*combined)
            data[scenario][method]["x"] = list(x)
            data[scenario][method]["time"] = list(time)
            data[scenario][method]["cpu"] = list(cpu)

    return data


# =========================
# CALCULATE SPEEDUP (FIXED BASELINE)
# =========================
def calculate_speedups(times):
    baseline = times[0]  # now this is 1-process
    return [baseline / t if t != 0 else 0 for t in times]


# =========================
# CALCULATE EFFICIENCY
# =========================
def calculate_efficiency(speedups, workers):
    return [s / w if w != 0 else 0 for s, w in zip(speedups, workers)]


# =========================
# GRAPH 1: EXECUTION TIME
# =========================
def plot_execution_time(scenario, scenario_data):
    plt.figure(figsize=(9, 6))

    plt.plot(scenario_data["Static"]["x"], scenario_data["Static"]["time"], marker='o', label='Static')
    plt.plot(scenario_data["Dynamic"]["x"], scenario_data["Dynamic"]["time"], marker='o', label='Dynamic')

    plt.xlabel("Number of Processes")
    plt.ylabel("Execution Time (s)")
    plt.title(f"{scenario}: Execution Time vs Processes")
    plt.xlim(0.8, 8.2)
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    filename = os.path.join(GRAPHS_DIR, f"{scenario.lower().replace(' ', '_')}_execution_time.png")
    plt.savefig(filename, dpi=300)
    plt.close()


# =========================
# GRAPH 2: SPEEDUP
# =========================
def plot_speedup_vs_amdahl(scenario, scenario_data):
    static_x = scenario_data["Static"]["x"]
    dynamic_x = scenario_data["Dynamic"]["x"]

    static_speedup = calculate_speedups(scenario_data["Static"]["time"])
    dynamic_speedup = calculate_speedups(scenario_data["Dynamic"]["time"])

    amdahl_x = [1, 2, 4, 8]
    amdahl_y = [amdahl_speedup(n) for n in amdahl_x]

    plt.figure(figsize=(9, 6))

    plt.plot(static_x, static_speedup, marker='o', label='Static')
    plt.plot(dynamic_x, dynamic_speedup, marker='o', label='Dynamic')
    plt.plot(amdahl_x, amdahl_y, marker='o', linestyle='--', label="Amdahl")

    plt.xlabel("Processes")
    plt.ylabel("Speedup")
    plt.title(f"{scenario}: Speedup vs Processes")
    plt.xlim(0.8, 8.2)
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    filename = os.path.join(GRAPHS_DIR, f"{scenario.lower().replace(' ', '_')}_speedup.png")
    plt.savefig(filename, dpi=300)
    plt.close()


# =========================
# GRAPH 3: EFFICIENCY
# =========================
def plot_efficiency(scenario, scenario_data):
    static_x = scenario_data["Static"]["x"]
    dynamic_x = scenario_data["Dynamic"]["x"]

    static_speedup = calculate_speedups(scenario_data["Static"]["time"])
    dynamic_speedup = calculate_speedups(scenario_data["Dynamic"]["time"])

    static_eff = calculate_efficiency(static_speedup, static_x)
    dynamic_eff = calculate_efficiency(dynamic_speedup, dynamic_x)

    plt.figure(figsize=(9, 6))

    plt.plot(static_x, static_eff, marker='o', label='Static')
    plt.plot(dynamic_x, dynamic_eff, marker='o', label='Dynamic')

    plt.xlabel("Processes")
    plt.ylabel("Efficiency")
    plt.title(f"{scenario}: Efficiency vs Processes")
    plt.xlim(0.8, 8.2)
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    filename = os.path.join(GRAPHS_DIR, f"{scenario.lower().replace(' ', '_')}_efficiency.png")
    plt.savefig(filename, dpi=300)
    plt.close()


# =========================
# GRAPH 4: CPU
# =========================
def plot_cpu_utilization(scenario, scenario_data):
    plt.figure(figsize=(9, 6))

    plt.plot(scenario_data["Static"]["x"], scenario_data["Static"]["cpu"], marker='o', label='Static')
    plt.plot(scenario_data["Dynamic"]["x"], scenario_data["Dynamic"]["cpu"], marker='o', label='Dynamic')

    plt.xlabel("Processes")
    plt.ylabel("CPU (%)")
    plt.title(f"{scenario}: CPU Utilization")
    plt.xlim(0.8, 8.2)
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    filename = os.path.join(GRAPHS_DIR, f"{scenario.lower().replace(' ', '_')}_cpu.png")
    plt.savefig(filename, dpi=300)
    plt.close()


# =========================
# MAIN
# =========================
def main():
    if not os.path.exists(CSV_FILE):
        print("Run module2_scheduling.py first.")
        return

    data = read_results()

    for scenario, scenario_data in data.items():
        plot_execution_time(scenario, scenario_data)
        plot_speedup_vs_amdahl(scenario, scenario_data)
        plot_efficiency(scenario, scenario_data)
        plot_cpu_utilization(scenario, scenario_data)

    print("Graphs updated successfully.")


if __name__ == "__main__":
    main()