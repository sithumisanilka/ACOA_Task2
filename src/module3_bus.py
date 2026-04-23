import time
import os
import csv
import random
import multiprocessing as mp
import psutil

# =========================
# CONFIGURATION
# =========================
PROCESS_COUNTS = [1, 2, 4, 8]
TRANSFERS_PER_PROCESS = 50
BUS_TRANSFER_TIME = 0.01   # seconds per transfer on the bus
BACKOFF_MIN = 0.001
BACKOFF_MAX = 0.005

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

CSV_FILE = os.path.join(RESULTS_DIR, "module3_bus_results.csv")


# =========================
# BUS WORKER - CONTENDED
# =========================
def contended_bus_worker(bus_lock, transfers, shared_counter):
    """
    Each process tries to access the bus directly.
    No extra contention control is used.
    """
    for _ in range(transfers):
        with bus_lock:
            time.sleep(BUS_TRANSFER_TIME)  # simulate data transfer time
            with shared_counter.get_lock():
                shared_counter.value += 1


# =========================
# BUS WORKER - CONTROLLED
# =========================
def controlled_bus_worker(bus_lock, transfers, shared_counter):
    """
    Each process waits a random backoff time before retrying bus access.
    This simulates simple contention control / arbitration delay.
    """
    for _ in range(transfers):
        acquired = False

        while not acquired:
            acquired = bus_lock.acquire(block=False)

            if acquired:
                try:
                    time.sleep(BUS_TRANSFER_TIME)
                    with shared_counter.get_lock():
                        shared_counter.value += 1
                finally:
                    bus_lock.release()
            else:
                time.sleep(random.uniform(BACKOFF_MIN, BACKOFF_MAX))


# =========================
# RUN CONTENDED SCENARIO
# =========================
def run_contended(num_processes):
    bus_lock = mp.Lock()
    shared_counter = mp.Value('i', 0)
    processes = []

    start = time.perf_counter()

    for _ in range(num_processes):
        p = mp.Process(
            target=contended_bus_worker,
            args=(bus_lock, TRANSFERS_PER_PROCESS, shared_counter)
        )
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end = time.perf_counter()
    return end - start, shared_counter.value


# =========================
# RUN CONTROLLED SCENARIO
# =========================
def run_controlled(num_processes):
    bus_lock = mp.Lock()
    shared_counter = mp.Value('i', 0)
    processes = []

    start = time.perf_counter()

    for _ in range(num_processes):
        p = mp.Process(
            target=controlled_bus_worker,
            args=(bus_lock, TRANSFERS_PER_PROCESS, shared_counter)
        )
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end = time.perf_counter()
    return end - start, shared_counter.value


# =========================
# RESOURCE MEASUREMENT
# =========================
def measure_resources(run_function, *args):
    process = psutil.Process(os.getpid())

    psutil.cpu_percent(interval=None)
    start_mem = process.memory_info().rss / (1024 * 1024)  # MB

    exec_time, transfer_count = run_function(*args)

    cpu_usage = psutil.cpu_percent(interval=0.2)
    end_mem = process.memory_info().rss / (1024 * 1024)  # MB

    memory_usage = max(start_mem, end_mem)

    return exec_time, cpu_usage, memory_usage, transfer_count


# =========================
# SAVE RESULTS
# =========================
def save_results(results):
    headers = [
        "Scenario",
        "Processes",
        "Execution Time (s)",
        "Bus Transfer Time (s)",
        "CPU Usage (%)",
        "Memory Usage (MB)",
        "Completed Transfers"
    ]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(results)


# =========================
# PRINT TABLE
# =========================
def print_results_table(results):
    print("\n" + "=" * 100)
    print(f"{'Scenario':<15}{'Processes':<12}{'Time (s)':<15}{'Transfer Time (s)':<20}{'CPU (%)':<12}{'Memory (MB)':<15}{'Transfers':<12}")
    print("=" * 100)

    for row in results:
        scenario, processes, exec_time, bus_transfer_time, cpu, memory, transfers = row
        print(f"{scenario:<15}{processes:<12}{exec_time:<15.4f}{bus_transfer_time:<20.4f}{cpu:<12.2f}{memory:<15.2f}{transfers:<12}")

    print("=" * 100)


# =========================
# MAIN
# =========================
def main():
    print("\nModule 3 - Bus & Communication Module")
    print("Comparing Contended Bus vs Controlled Bus Access\n")

    results = []

    for p in PROCESS_COUNTS:
        print(f"Running with {p} processes...")

        # Contended
        cont_time, cont_cpu, cont_mem, cont_transfers = measure_resources(run_contended, p)
        print(f"  Contended bus done: {cont_time:.4f} s")
        cont_transfer_time = cont_transfers * BUS_TRANSFER_TIME

        results.append([
            "Contended",
            p,
            round(cont_time, 4),
            round(cont_transfer_time, 4),
            round(cont_cpu, 2),
            round(cont_mem, 2),
            cont_transfers
        ])

        # Controlled
        ctrl_time, ctrl_cpu, ctrl_mem, ctrl_transfers = measure_resources(run_controlled, p)
        print(f"  Controlled bus done: {ctrl_time:.4f} s\n")
        ctrl_transfer_time = ctrl_transfers * BUS_TRANSFER_TIME

        results.append([
            "Controlled",
            p,
            round(ctrl_time, 4),
            round(ctrl_transfer_time, 4),
            round(ctrl_cpu, 2),
            round(ctrl_mem, 2),
            ctrl_transfers
        ])

        # Validation
        expected_transfers = p * TRANSFERS_PER_PROCESS
        if cont_transfers != expected_transfers:
            print(f"Warning: Contended transfer count mismatch for {p} processes!")

        if ctrl_transfers != expected_transfers:
            print(f"Warning: Controlled transfer count mismatch for {p} processes!")

    save_results(results)
    print_results_table(results)

    print(f"\nResults saved to:\n{CSV_FILE}")


if __name__ == "__main__":
    mp.freeze_support()
    main()