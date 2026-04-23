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
GRAPH_FILE = os.path.join(GRAPHS_DIR, "module4_cache_graph.png")


# =========================
# READ CSV DATA
# =========================
def read_results():
    true_x = []
    true_y = []

    false_x = []
    false_y = []

    padded_x = []
    padded_y = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            scenario = row["Scenario"]
            processes = int(row["Processes"])
            exec_time = float(row["Execution Time (s)"])

            if scenario == "True Sharing":
                true_x.append(processes)
                true_y.append(exec_time)

            elif scenario == "False Sharing":
                false_x.append(processes)
                false_y.append(exec_time)

            elif scenario == "Padded":
                padded_x.append(processes)
                padded_y.append(exec_time)

    return true_x, true_y, false_x, false_y, padded_x, padded_y


# =========================
# PLOT GRAPH
# =========================
def plot_graph():
    true_x, true_y, false_x, false_y, padded_x, padded_y = read_results()

    plt.figure(figsize=(9, 6))

    plt.plot(true_x, true_y, marker='o', label='True Sharing')
    plt.plot(false_x, false_y, marker='o', label='False Sharing')
    plt.plot(padded_x, padded_y, marker='o', label='Padded')

    plt.xlabel("Number of Processes")
    plt.ylabel("Execution Time (s)")
    plt.title("Module 4: Cache Coherence Performance Comparison")
    plt.xticks([2, 4, 8])
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(GRAPH_FILE, dpi=300)
    plt.show()

    print(f"Graph saved to:\n{GRAPH_FILE}")


if __name__ == "__main__":
    plot_graph()