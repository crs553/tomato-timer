import tkinter as tk
import winsound
from tkinter import ttk


class TomatoTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("Tomato Timer")
        self.root.resizable(False, False)

        self.work_minutes = 25
        self.break_minutes = 5
        self.total_sessions = 4

        self.remaining_seconds = self.work_minutes * 60
        self.current_session = 1
        self.is_work_time = True
        self.is_running = False
        self.is_paused = False
        self.timer_id = None

        self._build_ui()
        self._update_display()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=20)
        main.grid(row=0, column=0)

        ttk.Label(main, text="Tomato Timer", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=3, pady=(0, 15)
        )

        self.time_var = tk.StringVar()
        ttk.Label(main, textvariable=self.time_var, font=("Segoe UI", 48, "bold")).grid(
            row=1, column=0, columnspan=3, pady=10
        )

        self.status_var = tk.StringVar()
        ttk.Label(main, textvariable=self.status_var, font=("Segoe UI", 12)).grid(
            row=2, column=0, columnspan=3, pady=(0, 15)
        )

        btn_frame = ttk.Frame(main)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=(0, 20))

        self.start_btn = ttk.Button(
            btn_frame, text="Start", command=self.start_timer, width=10
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.pause_btn = ttk.Button(
            btn_frame, text="Pause", command=self.pause_timer, width=10
        )
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        self.pause_btn.config(state=tk.DISABLED)

        self.reset_btn = ttk.Button(
            btn_frame, text="Reset", command=self.reset_timer, width=10
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        ttk.Separator(main, orient="horizontal").grid(
            row=4, column=0, columnspan=3, sticky="ew", pady=(0, 15)
        )

        ttk.Label(main, text="Settings", font=("Segoe UI", 12, "bold")).grid(
            row=5, column=0, columnspan=3, pady=(0, 10)
        )

        ttk.Label(main, text="Work (min):").grid(
            row=6, column=0, sticky="e", padx=(0, 5)
        )
        self.work_var = tk.IntVar(value=self.work_minutes)
        ttk.Spinbox(main, from_=1, to=120, textvariable=self.work_var, width=5).grid(
            row=6, column=1, sticky="w"
        )

        ttk.Label(main, text="Break (min):").grid(
            row=7, column=0, sticky="e", padx=(0, 5)
        )
        self.break_var = tk.IntVar(value=self.break_minutes)
        ttk.Spinbox(main, from_=1, to=60, textvariable=self.break_var, width=5).grid(
            row=7, column=1, sticky="w"
        )

        ttk.Label(main, text="Sessions:").grid(row=8, column=0, sticky="e", padx=(0, 5))
        self.sessions_var = tk.IntVar(value=self.total_sessions)
        ttk.Spinbox(main, from_=1, to=99, textvariable=self.sessions_var, width=5).grid(
            row=8, column=1, sticky="w"
        )

        self.apply_btn = ttk.Button(
            main, text="Apply Settings", command=self.apply_settings
        )
        self.apply_btn.grid(row=9, column=0, columnspan=3, pady=(10, 0))

    def _update_display(self):
        mins = self.remaining_seconds // 60
        secs = self.remaining_seconds % 60
        self.time_var.set(f"{mins:02d}:{secs:02d}")
        phase = "Work" if self.is_work_time else "Break"
        self.status_var.set(
            f"{phase} \u2022 Session {self.current_session}/{self.total_sessions}"
        )

    def start_timer(self):
        if self.is_paused:
            self.is_paused = False
            self.is_running = True
            self.pause_btn.config(text="Pause")
            self._tick()
            return
        if self.is_running:
            return
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.apply_btn.config(state=tk.DISABLED)
        self._tick()

    def _tick(self):
        if not self.is_running or self.is_paused:
            return
        if self.remaining_seconds <= 0:
            self._session_complete()
            return
        self.remaining_seconds -= 1
        self._update_display()
        self.timer_id = self.root.after(1000, self._tick)

    def pause_timer(self):
        if not self.is_running:
            return
        if self.is_paused:
            self.is_paused = False
            self.pause_btn.config(text="Pause")
            self._tick()
        else:
            self.is_paused = True
            self.pause_btn.config(text="Resume")

    def reset_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.is_running = False
        self.is_paused = False
        self.current_session = 1
        self.is_work_time = True
        self.remaining_seconds = self.work_minutes * 60
        self._update_display()
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="Pause")
        self.apply_btn.config(state=tk.NORMAL)

    def apply_settings(self):
        self.work_minutes = self.work_var.get()
        self.break_minutes = self.break_var.get()
        self.total_sessions = self.sessions_var.get()
        self.reset_timer()

    def _session_complete(self):
        self.is_running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.pause_btn.config(state=tk.DISABLED, text="Pause")

        try:
            winsound.MessageBeep(winsound.MB_OK)
        except Exception:
            pass

        self._show_popup()

    def _show_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Timer Complete")
        popup.resizable(False, False)
        popup.attributes("-topmost", True)
        popup.grab_set()

        phase = self.is_work_time
        emoji = "Work" if phase else "Break"
        ttk.Label(popup, text=f"{emoji} Complete!", font=("Segoe UI", 16, "bold")).pack(
            pady=(15, 5)
        )

        msg = "Time for a break!" if self.is_work_time else "Back to work!"
        ttk.Label(popup, text=msg, font=("Segoe UI", 11)).pack(pady=(0, 15))

        is_done = self.current_session >= self.total_sessions and not self.is_work_time

        if is_done:
            ttk.Label(popup, text="All sessions complete!", font=("Segoe UI", 11)).pack(
                pady=(0, 10)
            )
            ttk.Button(popup, text="Finish", command=lambda: self._finish(popup)).pack(
                pady=(0, 15)
            )
            popup.protocol("WM_DELETE_WINDOW", lambda: self._finish(popup))
        else:
            next_text = "Start Break" if self.is_work_time else "Start Work"
            ttk.Button(popup, text=next_text, command=lambda: self._next(popup)).pack(
                pady=(0, 15)
            )
            popup.protocol("WM_DELETE_WINDOW", lambda: self._next(popup))

        self.root.eval(f"tk::PlaceWindow {popup} center")

    def _next(self, popup):
        popup.destroy()
        if self.is_work_time:
            self.is_work_time = False
            self.remaining_seconds = self.break_minutes * 60
        else:
            self.is_work_time = True
            self.current_session += 1
            self.remaining_seconds = self.work_minutes * 60
        self._update_display()
        self.start_btn.config(state=tk.NORMAL)

    def _finish(self, popup):
        popup.destroy()
        self.root.lift()
        self.reset_timer()
        self.start_btn.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    TomatoTimer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
