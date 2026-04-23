import time
import os
import csv
import multiprocessing as mp
import psutil

# =========================
# CONFIGURATION
# =========================
PROCESS_COUNTS = [1, 2, 4, 8]   # ✅ added 1

# Different workload cases
TASK_SCENARIOS = {
    "Balanced": [2_000_000] * 8,
    "Moderate Imbalance": [500_000, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000, 3_500_000, 4_000_000],
    "Heavy Imbalance": [200_000, 300_000, 400_000, 500_000, 600_000, 700_000, 8_000_000, 10_000_000]
}

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module2_scheduling_results.csv")


# =========================
# CPU-BOUND TASK
# =========================
def compute_task(work_units):
    total = 0
    for i in range(work_units):
        total += (i * i) % 97
    return total


# =========================
# STATIC LOAD BALANCING
# =========================
def static_worker(task_chunk):
    total = 0
    for task in task_chunk:
        total += compute_task(task)
    return total


def split_tasks_static(tasks, num_processes):
    chunks = [[] for _ in range(num_processes)]
    for i, task in enumerate(tasks):
        chunks[i % num_processes].append(task)
    return chunks


def run_static(tasks, num_processes):
    # ✅ handle sequential case properly
    if num_processes == 1:
        return sum(compute_task(t) for t in tasks)

    task_chunks = split_tasks_static(tasks, num_processes)

    with mp.Pool(processes=num_processes) as pool:
        results = pool.map(static_worker, task_chunks)

    return sum(results)


# =========================
# DYNAMIC LOAD BALANCING
# =========================
def dynamic_worker(task):
    return compute_task(task)


def run_dynamic(tasks, num_processes):
    # ✅ handle sequential case properly
    if num_processes == 1:
        return sum(compute_task(t) for t in tasks)

    with mp.Pool(processes=num_processes) as pool:
        results = pool.map(dynamic_worker, tasks, chunksize=1)

    return sum(results)


# =========================
# RESOURCE MEASUREMENT
# =========================
def measure_resources(run_function, *args):
    process = psutil.Process(os.getpid())

    psutil.cpu_percent(interval=None)
    start_mem = process.memory_info().rss / (1024 * 1024)
    start_time = time.perf_counter()

    result = run_function(*args)

    end_time = time.perf_counter()
    cpu_usage = psutil.cpu_percent(interval=0.2)
    end_mem = process.memory_info().rss / (1024 * 1024)

    execution_time = end_time - start_time
    memory_usage = max(start_mem, end_mem)

    return result, execution_time, cpu_usage, memory_usage


# =========================
# SAVE RESULTS
# =========================
def save_results(results):
    headers = [
        "Scenario",
        "Method",
        "Processes",
        "Execution Time (s)",
        "CPU Usage (%)",
        "Memory Usage (MB)",
        "Result Check"
    ]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(results)


# =========================
# PRINT TABLE
# =========================
def print_results_table(results):
    print("\n" + "=" * 110)
    print(f"{'Scenario':<22}{'Method':<12}{'Processes':<12}{'Time (s)':<15}{'CPU (%)':<15}{'Memory (MB)':<15}")
    print("=" * 110)

    for row in results:
        scenario, method, processes, exec_time, cpu, memory, _ = row
        print(f"{scenario:<22}{method:<12}{processes:<12}{exec_time:<15.4f}{cpu:<15.2f}{memory:<15.2f}")

    print("=" * 110)


# =========================
# MAIN
# =========================
def main():
    print("\nModule 2 - Processor Scheduling Module")
    print("Comparing Static vs Dynamic Load Balancing\n")

    results = []

    for scenario_name, tasks in TASK_SCENARIOS.items():
        print(f"Scenario: {scenario_name}")
        print(f"Tasks: {tasks}\n")

        for p in PROCESS_COUNTS:
            # Static
            static_result, static_time, static_cpu, static_mem = measure_resources(run_static, tasks, p)
            print(f"Static ({p} processes) completed in {static_time:.4f} s")

            results.append([
                scenario_name,
                "Static",
                p,
                round(static_time, 4),
                round(static_cpu, 2),
                round(static_mem, 2),
                static_result
            ])

            # Dynamic
            dynamic_result, dynamic_time, dynamic_cpu, dynamic_mem = measure_resources(run_dynamic, tasks, p)
            print(f"Dynamic ({p} processes) completed in {dynamic_time:.4f} s\n")

            results.append([
                scenario_name,
                "Dynamic",
                p,
                round(dynamic_time, 4),
                round(dynamic_cpu, 2),
                round(dynamic_mem, 2),
                dynamic_result
            ])

            # Validation
            if static_result != dynamic_result:
                print("Warning: Static and Dynamic results do not match!\n")

    save_results(results)
    print_results_table(results)

    print(f"\nResults saved to:\n{CSV_FILE}")


if __name__ == "__main__":
    mp.freeze_support()
    main()