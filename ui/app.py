"""Jarvis GUI — techy dark UI with listening animation and live transcription."""
import tkinter as tk
import math
import threading


class JarvisApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S")
        self.root.configure(bg="#0a0a0f")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        self._listening = False
        self._angle = 0
        self._pulse = 0
        self._pulse_dir = 1

        self._build_ui()
        self._animate()

    def _build_ui(self):
        # Top status label
        self.status_label = tk.Label(
            self.root, text="STANDBY", font=("Courier", 11, "bold"),
            fg="#004466", bg="#0a0a0f"
        )
        self.status_label.pack(pady=(30, 0))

        # Canvas for ring animation
        self.canvas = tk.Canvas(
            self.root, width=260, height=260,
            bg="#0a0a0f", highlightthickness=0
        )
        self.canvas.pack(pady=10)

        # Outer ring
        self.canvas.create_oval(10, 10, 250, 250, outline="#0d2233", width=2)
        # Inner static ring
        self.canvas.create_oval(30, 30, 230, 230, outline="#0a1a2a", width=1)

        # Animated arc
        self.arc = self.canvas.create_arc(
            20, 20, 240, 240, start=0, extent=60,
            outline="#00aaff", width=2, style=tk.ARC
        )
        self.arc2 = self.canvas.create_arc(
            20, 20, 240, 240, start=180, extent=60,
            outline="#0066aa", width=2, style=tk.ARC
        )

        # JARVIS text in center
        self.canvas.create_text(
            130, 115, text="J.A.R.V.I.S", fill="#00aaff",
            font=("Courier", 18, "bold")
        )
        self.canvas.create_text(
            130, 140, text="MARK I", fill="#003355",
            font=("Courier", 9)
        )

        # Pulse dot
        self.pulse_dot = self.canvas.create_oval(
            120, 155, 140, 175, fill="#00aaff", outline=""
        )

        # Transcription box
        self.text_var = tk.StringVar(value="")
        self.text_label = tk.Label(
            self.root, textvariable=self.text_var,
            font=("Courier", 12), fg="#00ccff", bg="#0a0a0f",
            wraplength=600, justify="center"
        )
        self.text_label.pack(pady=(5, 5))

        # Response box
        self.response_var = tk.StringVar(value="")
        self.response_label = tk.Label(
            self.root, textvariable=self.response_var,
            font=("Courier", 10), fg="#005577", bg="#0a0a0f",
            wraplength=600, justify="center"
        )
        self.response_label.pack(pady=(0, 10))

        # Bottom line
        tk.Label(
            self.root, text="─" * 80, fg="#0d2233", bg="#0a0a0f"
        ).pack()
        tk.Label(
            self.root, text="SAY  'JARVIS'  TO  ACTIVATE",
            font=("Courier", 8), fg="#003344", bg="#0a0a0f"
        ).pack(pady=5)

    def _animate(self):
        self._angle = (self._angle + 3) % 360
        self.canvas.itemconfig(self.arc, start=self._angle)
        self.canvas.itemconfig(self.arc2, start=self._angle + 180)

        if self._listening:
            self._pulse += self._pulse_dir * 0.08
            if self._pulse >= 1 or self._pulse <= 0:
                self._pulse_dir *= -1
            alpha = min(255, int(55 + 200 * self._pulse))
            color = f"#{alpha:02x}aaff"
            self.canvas.itemconfig(self.pulse_dot, fill=color)
        else:
            self.canvas.itemconfig(self.pulse_dot, fill="#002233")

        self.root.after(30, self._animate)

    def set_listening(self, active: bool):
        self._listening = active
        if active:
            self.status_label.config(text="LISTENING...", fg="#00aaff")
            self.text_var.set("")
        else:
            self.status_label.config(text="PROCESSING", fg="#004466")

    def set_text(self, text: str):
        self.text_var.set(text)

    def set_response(self, text: str):
        self.response_var.set(text)
        self.status_label.config(text="STANDBY", fg="#004466")

    def run_pipeline(self, pipeline_fn):
        """Run the voice pipeline in a background thread."""
        def loop():
            while True:
                pipeline_fn(self)
        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def run(self):
        self.root.mainloop()