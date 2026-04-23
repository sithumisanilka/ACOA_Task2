import os
import sys
import subprocess
import threading
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from tkinter import messagebox

# =========================
# PATH SETUP
# =========================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

MODULES = {
    "Module 1": "module1_parallelism.py",
    "Module 2": "module2_scheduling.py",
    "Module 3": "module3_bus.py",
    "Module 4": "module4_cache.py",
    "Module 5": "module5_performance.py",
}

GRAPHS = {
    "Graphs M1": "module1_graphs.py",
    "Graphs M2": "module2_graphs.py",
    "Graphs M3": "module3_graphs.py",
    "Graphs M4": "module4_graphs.py",
}


# =========================
# RUN MODULE FUNCTION
# =========================
def run_script(script_name):
    file_path = os.path.join(CURRENT_DIR, script_name)

    if not os.path.exists(file_path):
        append_output(f"Error: {script_name} not found\n")
        return

    append_output(f"\nRunning {script_name}...\n")

    try:
        process = subprocess.Popen(
            [sys.executable, file_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Read output live
        for line in process.stdout:
            append_output(line)

        for line in process.stderr:
            append_output("ERROR: " + line)

        process.wait()

        append_output(f"\nFinished {script_name}\n")

    except Exception as e:
        append_output(f"Failed: {e}\n")


# =========================
# THREAD WRAPPER
# =========================
def run_in_thread(script_name):
    thread = threading.Thread(target=run_script, args=(script_name,))
    thread.start()


# =========================
# OUTPUT BOX FUNCTION
# =========================
def append_output(text):
    output_box.insert(tk.END, text)
    output_box.see(tk.END)


# =========================
# OPEN FOLDER FUNCTIONS
# =========================
def open_folder(folder_name):
    path = os.path.join(os.path.dirname(CURRENT_DIR), folder_name)

    if os.path.exists(path):
        os.startfile(path)
    else:
        messagebox.showerror("Error", f"{folder_name} folder not found!")


# =========================
# CLEAR OUTPUT
# =========================
def clear_output():
    output_box.delete(1.0, tk.END)


# =========================
# GUI SETUP
# =========================
root = tk.Tk()
root.title("Parallel Computing System GUI")
root.geometry("900x600")

# Title
title = ttk.Label(root, text="Parallel Computing Demonstration", font=("Arial", 18, "bold"))
title.pack(pady=10)

# Frame for buttons
button_frame = ttk.Frame(root)
button_frame.pack(pady=10)

# Module buttons
row = 0
col = 0

for name, script in MODULES.items():
    btn = ttk.Button(
        button_frame,
        text=name,
        width=20,
        command=lambda s=script: run_in_thread(s)
    )
    btn.grid(row=row, column=col, padx=10, pady=10)

    col += 1
    if col > 2:
        col = 0
        row += 1

# Graph buttons
graph_frame = ttk.Frame(root)
graph_frame.pack(pady=10)

for name, script in GRAPHS.items():
    btn = ttk.Button(
        graph_frame,
        text=name,
        width=20,
        command=lambda s=script: run_in_thread(s)
    )
    btn.pack(side=tk.LEFT, padx=10)

# Utility buttons
util_frame = ttk.Frame(root)
util_frame.pack(pady=10)

ttk.Button(util_frame, text="Open Results", command=lambda: open_folder("results")).pack(side=tk.LEFT, padx=10)
ttk.Button(util_frame, text="Open Graphs", command=lambda: open_folder("graphs")).pack(side=tk.LEFT, padx=10)
ttk.Button(util_frame, text="Clear Output", command=clear_output).pack(side=tk.LEFT, padx=10)
ttk.Button(util_frame, text="Exit", command=root.quit).pack(side=tk.LEFT, padx=10)

# Output box
output_box = ScrolledText(root, height=15)
output_box.pack(fill=tk.BOTH, padx=10, pady=10)

# Start GUI
root.mainloop()