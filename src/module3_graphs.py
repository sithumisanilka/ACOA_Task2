import csv
import os
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
GRAPHS_DIR = os.path.join(BASE_DIR, "graphs")

os.makedirs(GRAPHS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module3_bus_results.csv")

EXEC_TIME_GRAPH = os.path.join(GRAPHS_DIR, "module3_execution_time.png")
SPEEDUP_GRAPH = os.path.join(GRAPHS_DIR, "module3_speedup_vs_amdahl.png")
EFFICIENCY_GRAPH = os.path.join(GRAPHS_DIR, "module3_efficiency.png")
CPU_GRAPH = os.path.join(GRAPHS_DIR, "module3_cpu_utilization.png")
BUS_TRANSFER_GRAPH = os.path.join(GRAPHS_DIR, "module3_bus_transfer_time.png")
DEFAULT_BUS_TRANSFER_PER_TRANSFER = 0.01


def amdahl_speedup(num_workers, parallel_fraction=0.80):
    return 1 / ((1 - parallel_fraction) + (parallel_fraction / num_workers))


def read_results():
    data = {
        "Contended": {"x": [], "time": [], "cpu": [], "transfer_time": []},
        "Controlled": {"x": [], "time": [], "cpu": [], "transfer_time": []},
    }

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            scenario = row["Scenario"]
            processes = int(row["Processes"])
            exec_time = float(row["Execution Time (s)"])
            cpu_usage = float(row["CPU Usage (%)"])
            transfer_time_str = row.get("Bus Transfer Time (s)", "")

            if transfer_time_str:
                transfer_time = float(transfer_time_str)
            else:
                completed_transfers = int(row.get("Completed Transfers", 0))
                transfer_time = completed_transfers * DEFAULT_BUS_TRANSFER_PER_TRANSFER

            data[scenario]["x"].append(processes)
            data[scenario]["time"].append(exec_time)
            data[scenario]["cpu"].append(cpu_usage)
            data[scenario]["transfer_time"].append(transfer_time)

    return data


def calculate_speedups(times):
    baseline = times[0]
    return [baseline / t if t != 0 else 0 for t in times]


def calculate_efficiency(speedups, workers):
    return [s / w if w != 0 else 0 for s, w in zip(speedups, workers)]


def plot_execution_time(data):
    plt.figure(figsize=(9, 6))

    plt.plot(data["Contended"]["x"], data["Contended"]["time"], marker='o', label='Contended Bus')
    plt.plot(data["Controlled"]["x"], data["Controlled"]["time"], marker='o', label='Controlled Bus')

    plt.xlabel("Number of Processes")
    plt.ylabel("Execution Time (s)")
    plt.title("Module 3: Execution Time vs Number of Processes")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(EXEC_TIME_GRAPH, dpi=300)
    plt.close()


def plot_speedup_vs_amdahl(data):
    cont_x = data["Contended"]["x"]
    ctrl_x = data["Controlled"]["x"]

    cont_speedup = calculate_speedups(data["Contended"]["time"])
    ctrl_speedup = calculate_speedups(data["Controlled"]["time"])

    amdahl_x = [1, 2, 4, 8]
    amdahl_y = [amdahl_speedup(n, parallel_fraction=0.80) for n in amdahl_x]

    plt.figure(figsize=(9, 6))

    plt.plot(cont_x, cont_speedup, marker='o', label='Contended Bus Speedup')
    plt.plot(ctrl_x, ctrl_speedup, marker='o', label='Controlled Bus Speedup')
    plt.plot(amdahl_x, amdahl_y, marker='o', linestyle='--', label="Amdahl's Law Prediction (p=0.80)")

    plt.xlabel("Number of Processes")
    plt.ylabel("Speedup")
    plt.title("Module 3: Speedup vs Number of Processes with Amdahl's Law")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(SPEEDUP_GRAPH, dpi=300)
    plt.close()


def plot_efficiency(data):
    cont_x = data["Contended"]["x"]
    ctrl_x = data["Controlled"]["x"]

    cont_speedup = calculate_speedups(data["Contended"]["time"])
    ctrl_speedup = calculate_speedups(data["Controlled"]["time"])

    cont_eff = calculate_efficiency(cont_speedup, cont_x)
    ctrl_eff = calculate_efficiency(ctrl_speedup, ctrl_x)

    plt.figure(figsize=(9, 6))

    plt.plot(cont_x, cont_eff, marker='o', label='Contended Bus Efficiency')
    plt.plot(ctrl_x, ctrl_eff, marker='o', label='Controlled Bus Efficiency')

    plt.xlabel("Number of Processes")
    plt.ylabel("Efficiency")
    plt.title("Module 3: Efficiency vs Number of Processes")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(EFFICIENCY_GRAPH, dpi=300)
    plt.close()


def plot_cpu_utilization(data):
    plt.figure(figsize=(9, 6))

    plt.plot(data["Contended"]["x"], data["Contended"]["cpu"], marker='o', label='Contended Bus CPU')
    plt.plot(data["Controlled"]["x"], data["Controlled"]["cpu"], marker='o', label='Controlled Bus CPU')

    plt.xlabel("Number of Processes")
    plt.ylabel("CPU Utilization (%)")
    plt.title("Module 3: CPU Utilization vs Number of Processes")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(CPU_GRAPH, dpi=300)
    plt.close()


def plot_bus_transfer_time(data):
    plt.figure(figsize=(9, 6))

    plt.plot(data["Contended"]["x"], data["Contended"]["transfer_time"], marker='o', label='Contended Bus Transfer Time')
    plt.plot(data["Controlled"]["x"], data["Controlled"]["transfer_time"], marker='o', label='Controlled Bus Transfer Time')

    plt.xlabel("Number of Processes")
    plt.ylabel("Bus Transfer Time (s)")
    plt.title("Module 3: Bus Transfer Time vs Number of Processes")
    plt.xticks([1, 2, 4, 8])
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(BUS_TRANSFER_GRAPH, dpi=300)
    plt.close()


def main():
    if not os.path.exists(CSV_FILE):
        print(f"CSV file not found:\n{CSV_FILE}")
        print("Run module3_bus.py first.")
        return

    data = read_results()

    plot_execution_time(data)
    plot_speedup_vs_amdahl(data)
    plot_efficiency(data)
    plot_cpu_utilization(data)
    plot_bus_transfer_time(data)

    print("All Module 3 graphs created successfully.\n")
    print(f"1. {EXEC_TIME_GRAPH}")
    print(f"2. {SPEEDUP_GRAPH}")
    print(f"3. {EFFICIENCY_GRAPH}")
    print(f"4. {CPU_GRAPH}")
    print(f"5. {BUS_TRANSFER_GRAPH}")


if __name__ == "__main__":
    main()