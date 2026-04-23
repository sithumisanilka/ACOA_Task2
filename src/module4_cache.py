import time
import os
import csv
import multiprocessing as mp
import psutil
from multiprocessing.sharedctypes import RawArray

# =========================
# CONFIGURATION
# =========================
ITER_TRUE = 200_000
ITER_FP = 2_000_000
PROCESS_COUNTS = [2, 4, 8]
PADDING = 32

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module4_cache_results.csv")


# =========================
# TRUE SHARING
# =========================
def true_sharing_worker(shared_value, iterations):
    for _ in range(iterations):
        with shared_value.get_lock():
            shared_value.value += 1


def run_true_sharing(num_processes):
    shared_value = mp.Value('i', 0)
    processes = []

    start = time.perf_counter()

    for _ in range(num_processes):
        p = mp.Process(target=true_sharing_worker, args=(shared_value, ITER_TRUE))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end = time.perf_counter()
    return end - start


# =========================
# FALSE SHARING
# =========================
def false_sharing_worker(shared_array, index, iterations):
    for _ in range(iterations):
        shared_array[index] += 1


def run_false_sharing(num_processes):
    shared_array = RawArray('i', num_processes)
    processes = []

    start = time.perf_counter()

    for i in range(num_processes):
        p = mp.Process(target=false_sharing_worker, args=(shared_array, i, ITER_FP))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end = time.perf_counter()
    return end - start


# =========================
# PADDED
# =========================
def padded_worker(shared_array, index, iterations):
    real_index = index * PADDING
    for _ in range(iterations):
        shared_array[real_index] += 1


def run_padded(num_processes):
    size = num_processes * PADDING
    shared_array = RawArray('i', size)
    processes = []

    start = time.perf_counter()

    for i in range(num_processes):
        p = mp.Process(target=padded_worker, args=(shared_array, i, ITER_FP))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end = time.perf_counter()
    return end - start


# =========================
# METRICS
# =========================
def calculate_speedup(baseline_time, parallel_time):
    if parallel_time == 0:
        return 0.0
    return baseline_time / parallel_time


def calculate_efficiency(speedup, workers):
    if workers == 0:
        return 0.0
    return speedup / workers


def measure_with_cpu(run_function, *args):
    psutil.cpu_percent(interval=None)
    start = time.perf_counter()
    exec_time = run_function(*args)
    end = time.perf_counter()

    cpu_usage = psutil.cpu_percent(interval=0.2)

    # run_function already returns elapsed time, so use that
    # but keep this structure easy to understand
    _ = end - start

    return exec_time, cpu_usage


# =========================
# SAVE RESULTS
# =========================
def save_results(results):
    headers = [
        "Scenario",
        "Processes",
        "Execution Time (s)",
        "Speedup",
        "Efficiency",
        "CPU Usage (%)"
    ]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(results)


# =========================
# PRINT TABLE
# =========================
def print_table(results):
    print("\n" + "=" * 95)
    print(f"{'Scenario':<18}{'Processes':<12}{'Time (s)':<15}{'Speedup':<15}{'Efficiency':<15}{'CPU (%)':<12}")
    print("=" * 95)

    for scenario, proc, t, speedup, efficiency, cpu in results:
        print(f"{scenario:<18}{proc:<12}{t:<15.4f}{speedup:<15.4f}{efficiency:<15.4f}{cpu:<12.2f}")

    print("=" * 95)


# =========================
# MAIN
# =========================
def main():
    print("\nModule 4 - Cache Coherence Demonstration")
    print("Testing True Sharing vs False Sharing vs Padded")
    print(f"ITER_TRUE = {ITER_TRUE:,}, ITER_FP = {ITER_FP:,}, PADDING = {PADDING}\n")

    results = []

    # Baseline is 2-process run for each scenario, because this module has no sequential version
    true_baseline = None
    false_baseline = None
    padded_baseline = None

    for p in PROCESS_COUNTS:
        print(f"Running with {p} processes...")

        t_true, cpu_true = measure_with_cpu(run_true_sharing, p)
        print(f"  True Sharing done:  {t_true:.4f}s")

        t_false, cpu_false = measure_with_cpu(run_false_sharing, p)
        print(f"  False Sharing done: {t_false:.4f}s")

        t_padded, cpu_padded = measure_with_cpu(run_padded, p)
        print(f"  Padded done:        {t_padded:.4f}s\n")

        if p == 2:
            true_baseline = t_true
            false_baseline = t_false
            padded_baseline = t_padded

        true_speedup = calculate_speedup(true_baseline, t_true)
        true_eff = calculate_efficiency(true_speedup, p)

        false_speedup = calculate_speedup(false_baseline, t_false)
        false_eff = calculate_efficiency(false_speedup, p)

        padded_speedup = calculate_speedup(padded_baseline, t_padded)
        padded_eff = calculate_efficiency(padded_speedup, p)

        results.append(("True Sharing", p, round(t_true, 4), round(true_speedup, 4), round(true_eff, 4), round(cpu_true, 2)))
        results.append(("False Sharing", p, round(t_false, 4), round(false_speedup, 4), round(false_eff, 4), round(cpu_false, 2)))
        results.append(("Padded", p, round(t_padded, 4), round(padded_speedup, 4), round(padded_eff, 4), round(cpu_padded, 2)))

    save_results(results)
    print_table(results)
    print(f"\nResults saved to:\n{CSV_FILE}")


if __name__ == "__main__":
    mp.freeze_support()
    main()