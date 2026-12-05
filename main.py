import threading
import queue
import tkinter as tk
from tkinter import ttk, messagebox
from browser import RepostCleaner

APP_TITLE = "TikTok Repost Cleaner"

class App:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("760x570")
        self.root.minsize(680, 500)
        self.events = queue.Queue()
        self.worker = None
        self.cleaner = None
        self.running = False

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="TikTok Repost Cleaner", font=("Segoe UI", 21, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Manual login • Repost scan • Confirmed removal • Progress log",
            foreground="#666"
        ).pack(anchor="w", pady=(2, 16))

        form = ttk.LabelFrame(outer, text="Account", padding=12)
        form.pack(fill="x")
        ttk.Label(form, text="TikTok username (without @):").grid(row=0, column=0, sticky="w")
        self.username = tk.StringVar()
        ttk.Entry(form, textvariable=self.username, width=38).grid(row=0, column=1, sticky="ew", padx=10)
        form.columnconfigure(1, weight=1)

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=12)
        self.open_btn = ttk.Button(buttons, text="1. Open TikTok & Login", command=self.open_browser)
        self.open_btn.pack(side="left")
        self.scan_btn = ttk.Button(buttons, text="2. Scan Reposts", command=self.scan, state="disabled")
        self.scan_btn.pack(side="left", padx=8)
        self.clean_btn = ttk.Button(buttons, text="3. Remove All Reposts", command=self.remove_all, state="disabled")
        self.clean_btn.pack(side="left")
        self.close_btn = ttk.Button(buttons, text="Close Browser", command=self.close_browser, state="disabled")
        self.close_btn.pack(side="right")

        info = (
            "How to use:\n"
            "1) Enter your username and open TikTok.\n"
            "2) Log in yourself in Chrome. Complete any CAPTCHA/OTP yourself.\n"
            "3) Open your profile and click the Reposts tab manually.\n"
            "4) Return here and choose Scan Reposts. Review the count before removal.\n"
            "5) Choose Remove All Reposts and confirm. The tool processes one video at a time."
        )
        ttk.Label(outer, text=info, justify="left", wraplength=700).pack(anchor="w", pady=(4, 12))

        self.progress = ttk.Progressbar(outer, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(2, 8))
        self.status = tk.StringVar(value="Ready")
        ttk.Label(outer, textvariable=self.status).pack(anchor="w")

        log_frame = ttk.LabelFrame(outer, text="Activity log", padding=8)
        log_frame.pack(fill="both", expand=True, pady=(10, 0))
        self.log = tk.Text(log_frame, height=12, wrap="word", state="disabled", font=("Consolas", 9))
        self.log.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        scroll.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=scroll.set)

        self.root.after(150, self.poll_events)
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

    def write_log(self, message):
        self.log.configure(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def emit(self, kind, value):
        self.events.put((kind, value))

    def poll_events(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "log":
                    self.write_log(value)
                elif kind == "status":
                    self.status.set(value)
                elif kind == "scan_done":
                    count = value
                    self.scan_btn.configure(state="normal")
                    self.clean_btn.configure(state=("normal" if count else "disabled"))
                    self.progress.configure(maximum=max(count, 1), value=0)
                    self.status.set(f"Scan complete: {count} repost link(s) found")
                elif kind == "progress":
                    current, total = value
                    self.progress.configure(maximum=max(total, 1), value=current)
                    self.status.set(f"Processed {current}/{total}")
                elif kind == "finished":
                    self.running = False
                    self.open_btn.configure(state="normal")
                    self.scan_btn.configure(state="normal")
                    self.clean_btn.configure(state="normal" if self.cleaner and self.cleaner.links else "disabled")
                    self.close_btn.configure(state="normal" if self.cleaner else "disabled")
        except queue.Empty:
            pass
        self.root.after(150, self.poll_events)

    def open_browser(self):
        username = self.username.get().strip().lstrip("@")
        if not username:
            messagebox.showwarning("Username required", "Enter your TikTok username first.")
            return
        if self.running:
            return
        self.running = True
        self.open_btn.configure(state="disabled")
        self.emit("status", "Starting Chrome...")
        def task():
            try:
                self.cleaner = RepostCleaner(self.emit)
                self.cleaner.open(username)
                self.emit("log", "Chrome opened. Log in manually, then open your profile's Reposts tab.")
                self.emit("status", "Waiting for manual login and navigation")
                self.emit("scan_done", 0)
                self.emit("finished", None)
            except Exception as e:
                self.emit("log", f"ERROR: {e}")
                self.emit("status", "Could not open browser")
                self.emit("finished", None)
        threading.Thread(target=task, daemon=True).start()

    def scan(self):
        if not self.cleaner or not self.cleaner.driver:
            return
        if self.running:
            return
        self.running = True
        self.scan_btn.configure(state="disabled")
        def task():
            try:
                count = self.cleaner.scan_current_reposts()
                self.emit("log", f"Found {count} candidate video link(s).")
                self.emit("scan_done", count)
            except Exception as e:
                self.emit("log", f"SCAN ERROR: {e}")
                self.emit("status", "Scan failed")
                self.emit("finished", None)
        threading.Thread(target=task, daemon=True).start()

    def remove_all(self):
        if not self.cleaner or not self.cleaner.links:
            return
        count = len(self.cleaner.links)
        ok = messagebox.askyesno(
            "Confirm bulk removal",
            f"The scan found {count} candidate link(s).\n\n"
            "This will attempt to remove the repost status for each link on your account.\n"
            "Continue?"
        )
        if not ok:
            return
        self.running = True
        self.clean_btn.configure(state="disabled")
        self.scan_btn.configure(state="disabled")
        def task():
            try:
                self.cleaner.remove_all()
            except Exception as e:
                self.emit("log", f"REMOVAL ERROR: {e}")
                self.emit("status", "Removal stopped")
            finally:
                self.emit("finished", None)
        threading.Thread(target=task, daemon=True).start()

    def close_browser(self):
        if self.cleaner:
            try:
                self.cleaner.close()
            except Exception:
                pass
            self.cleaner = None
        self.close_btn.configure(state="disabled")
        self.scan_btn.configure(state="disabled")
        self.clean_btn.configure(state="disabled")
        self.emit("status", "Browser closed")

    def on_exit(self):
        if self.cleaner:
            try:
                self.cleaner.close()
            except Exception:
                pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
