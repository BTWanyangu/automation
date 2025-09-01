import tkinter as tk
from tkinter import ttk, scrolledtext
from controller.app_controller import AppController


class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("BlueSky Auto Liker")
        self.root.geometry("700x550")
        self.root.configure(bg="#0d1117")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton",
                        background="#1f6feb",
                        foreground="white",
                        font=("Segoe UI", 10, "bold"),
                        padding=6,
                        borderwidth=0)

        # Input fields for up to 3 creator URLs
        tk.Label(root, text="Creator URL 1:", bg="#0d1117", fg="white").pack(anchor="w", padx=20, pady=2)
        self.url1_entry = tk.Entry(root, width=80)
        self.url1_entry.pack(padx=20, pady=2)

        tk.Label(root, text="Creator URL 2:", bg="#0d1117", fg="white").pack(anchor="w", padx=20, pady=2)
        self.url2_entry = tk.Entry(root, width=80)
        self.url2_entry.pack(padx=20, pady=2)

        tk.Label(root, text="Creator URL 3:", bg="#0d1117", fg="white").pack(anchor="w", padx=20, pady=2)
        self.url3_entry = tk.Entry(root, width=80)
        self.url3_entry.pack(padx=20, pady=2)

        # Followers limit
        tk.Label(root, text="Followers Limit:", bg="#0d1117", fg="white").pack(anchor="w", padx=20, pady=5)
        self.limit_entry = tk.Entry(root, width=20)
        self.limit_entry.pack(padx=20, pady=2)

        # Buttons
        button_frame = tk.Frame(root, bg="#0d1117")
        button_frame.pack(pady=10)

        self.start_button = ttk.Button(button_frame, text="Start", command=self.start)
        self.start_button.grid(row=0, column=0, padx=10)

        self.pause_button = ttk.Button(button_frame, text="Pause", command=self.pause)
        self.pause_button.grid(row=0, column=1, padx=10)

        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop)
        self.stop_button.grid(row=0, column=2, padx=10)

        # Progress bar
        self.progress = ttk.Progressbar(root, length=600, mode="determinate")
        self.progress.pack(pady=10)

        # Logs
        tk.Label(root, text="Logs:", bg="#0d1117", fg="white").pack(anchor="w", padx=20)
        self.log_text = scrolledtext.ScrolledText(root, width=85, height=12, bg="#161b22", fg="white")
        self.log_text.pack(padx=20, pady=5)

        # Controller
        self.controller = AppController(self)

    def start(self):
        urls = [self.url1_entry.get(), self.url2_entry.get(), self.url3_entry.get()]
        urls = [u.strip() for u in urls if u.strip()]
        limit = int(self.limit_entry.get()) if self.limit_entry.get().isdigit() else 10
        self.controller.start(urls, limit)

    def pause(self):
        self.controller.pause()

    def stop(self):
        self.controller.stop()

    def update_progress(self, value, maximum):
        self.progress["maximum"] = maximum
        self.progress["value"] = value

    def log(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)


def run_app():
    root = tk.Tk()
    app = AppGUI(root)
    root.mainloop()

