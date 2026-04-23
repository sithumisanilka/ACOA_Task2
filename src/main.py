import os
import sys
import subprocess

# =========================
# PATH SETUP
# =========================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

MODULE_FILES = {
    "1": "module1_parallelism.py",
    "2": "module2_scheduling.py",
    "3": "module3_bus.py",
    "4": "module4_cache.py",
    "5": "module5_performance.py",
    "6": "module1_graphs.py",
    "7": "module2_graphs.py",
    "8": "module3_graphs.py",
    "9": "module4_graphs.py",
}

# Optional descriptions
MENU_TEXT = """
========================================================
 Parallel Computing Demonstration Application
========================================================
1. Run Module 1 - Parallelism Module
2. Run Module 2 - Processor Scheduling Module
3. Run Module 3 - Bus & Communication Module
4. Run Module 4 - Cache Coherence Module
5. Run Module 5 - Performance Evaluation Module
--------------------------------------------------------
6. Generate Module 1 Graphs
7. Generate Module 2 Graphs
8. Generate Module 3 Graphs
9. Generate Module 4 Graphs
--------------------------------------------------------
0. Exit
========================================================
"""


# =========================
# HELPER FUNCTION
# =========================
def run_module(file_name):
    """
    Run a Python module file using the same Python interpreter.
    """
    file_path = os.path.join(CURRENT_DIR, file_name)

    if not os.path.exists(file_path):
        print(f"\nError: File not found -> {file_path}\n")
        return

    print(f"\nRunning {file_name}...\n")

    try:
        result = subprocess.run(
            [sys.executable, file_path],
            check=False
        )

        if result.returncode == 0:
            print(f"\n{file_name} completed successfully.\n")
        else:
            print(f"\n{file_name} finished with errors. Return code: {result.returncode}\n")

    except Exception as e:
        print(f"\nFailed to run {file_name}")
        print(f"Error: {e}\n")


# =========================
# MAIN MENU
# =========================
def main():
    while True:
        print(MENU_TEXT)
        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("\nExiting application. Goodbye!\n")
            break

        elif choice in MODULE_FILES:
            run_module(MODULE_FILES[choice])

        else:
            print("\nInvalid choice. Please enter a number from the menu.\n")


if __name__ == "__main__":
    main()