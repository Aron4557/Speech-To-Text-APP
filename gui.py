import tkinter as tk
from tkinter import messagebox
from transcriber import Transcriber
from exporter import export_to_pdf
import time

# ── COLOUR PALETTE ────────────────────────────────────────────────
BG_DEEP      = "#0D0F1A"
BG_PANEL     = "#13162A"
BG_CARD      = "#1A1F38"
ACCENT       = "#00C2FF"
ACCENT_DIM   = "#0088B3"
DANGER       = "#FF3E6C"
SUCCESS      = "#00E5A0"
TEXT_PRIMARY = "#E8EAF6"
TEXT_DIM     = "#5A6080"
BORDER       = "#252A48"

class SpeechToTextApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Eluwa Special School — Live Transcription")
        self.root.configure(bg=BG_DEEP)
        self.root.geometry("1280x750")
        self.root.resizable(True, True)
        self.transcriber = None
        self._word_count = 0
        self._listening = False
        self._dot_count = 0
        self._placeholder_active = False
        self._build_ui()
        self._animate_status()

    def _build_ui(self):

        # ── BOTTOM CONTROL BAR ────────────────────────────────────
        bar = tk.Frame(self.root, bg=BG_PANEL, height=72)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)

        left = tk.Frame(bar, bg=BG_PANEL)
        left.pack(side="left", padx=24, pady=12)

        self.start_btn = self._make_btn(
            left, "▶  START", ACCENT, BG_DEEP,
            self.start_listening, width=14
        )
        self.start_btn.pack(side="left", padx=(0, 8))

        self.stop_btn = self._make_btn(
            left, "■  STOP", BG_CARD, TEXT_DIM,
            self.stop_listening, width=10
        )
        self.stop_btn.config(state="disabled")
        self.stop_btn.pack(side="left", padx=(0, 8))

        self._make_btn(
            left, "⌫  CLEAR", BG_CARD, TEXT_DIM,
            self.clear_transcript, width=10
        ).pack(side="left", padx=(0, 8))

        self._make_btn(
            left, "↓  EXPORT PDF", "#1A2A4A", ACCENT,
            self.export_pdf, width=14
        ).pack(side="left")

        right = tk.Frame(bar, bg=BG_PANEL)
        right.pack(side="right", padx=24, pady=12)

        self.word_label = tk.Label(
            right, text="0 words",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=("Courier New", 11, "bold")
        )
        self.word_label.pack(side="right", padx=(16, 0))

        self.status_dot = tk.Label(
            right, text="●",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=("Courier New", 14)
        )
        self.status_dot.pack(side="right")

        self.status_text = tk.Label(
            right, text="READY",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=("Courier New", 11, "bold")
        )
        self.status_text.pack(side="right", padx=(0, 6))

        # ── HEADER ───────────────────────────────────────────────
        header = tk.Frame(self.root, bg=BG_PANEL, height=64)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ELUWA SPECIAL SCHOOL",
            bg=BG_PANEL, fg=ACCENT,
            font=("Courier New", 13, "bold"),
            anchor="w"
        ).pack(side="left", padx=24, pady=18)

        tk.Label(
            header,
            text="Live Speech Transcription System",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=("Courier New", 9),
            anchor="w"
        ).place(x=24, y=38)

        # Model badge
        model_frame = tk.Frame(header, bg="#0D1A1A", bd=0)
        model_frame.pack(side="right", padx=24, pady=16)

        tk.Label(
            model_frame, text="  ⬤ LOCAL MODEL — CPU  ",
            bg="#0D1A1A", fg=SUCCESS,
            font=("Courier New", 9, "bold"),
            padx=8, pady=4
        ).pack()

        # Accent line
        tk.Frame(self.root, bg=ACCENT, height=2).pack(fill="x")

        # ── ALERT BANNER ─────────────────────────────────────────
        self.alert_bar = tk.Label(
            self.root, text="",
            bg=BG_DEEP, fg=BG_DEEP,
            font=("Courier New", 11, "bold"),
            height=1
        )
        self.alert_bar.pack(fill="x")

        # ── MAIN TEXT AREA ────────────────────────────────────────
        outer = tk.Frame(self.root, bg=BG_DEEP, padx=24, pady=16)
        outer.pack(fill="both", expand=True)

        label_row = tk.Frame(outer, bg=BG_DEEP)
        label_row.pack(fill="x", pady=(0, 8))

        tk.Label(
            label_row, text="TRANSCRIPT",
            bg=BG_DEEP, fg=ACCENT,
            font=("Courier New", 9, "bold")
        ).pack(side="left")

        self.session_label = tk.Label(
            label_row, text=f"SESSION  {time.strftime('%H:%M')}",
            bg=BG_DEEP, fg=TEXT_DIM,
            font=("Courier New", 9)
        )
        self.session_label.pack(side="right")

        card_border = tk.Frame(outer, bg=BORDER, padx=1, pady=1)
        card_border.pack(fill="both", expand=True)

        card = tk.Frame(card_border, bg=BG_CARD)
        card.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(
            card, bg=BG_CARD, troughcolor=BG_CARD,
            activebackground=ACCENT, bd=0, width=8
        )
        scrollbar.pack(side="right", fill="y", pady=8)

        self.transcript_box = tk.Text(
            card,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT,
            font=("Georgia", 26),
            wrap="word",
            relief="flat",
            padx=32, pady=28,
            state="disabled",
            cursor="arrow",
            spacing1=4,
            spacing2=8,
            spacing3=4,
            selectbackground=ACCENT,
            selectforeground=BG_DEEP,
            yscrollcommand=scrollbar.set
        )
        self.transcript_box.pack(fill="both", expand=True)
        scrollbar.config(command=self.transcript_box.yview)

        self._show_placeholder()

    def _make_btn(self, parent, text, bg, fg, cmd, width=12):
        btn = tk.Button(
            parent, text=text,
            bg=bg, fg=fg,
            font=("Courier New", 10, "bold"),
            relief="flat",
            padx=14, pady=9,
            width=width,
            cursor="hand2",
            activebackground=ACCENT_DIM,
            activeforeground="white",
            bd=0,
            command=cmd
        )
        btn.bind("<Enter>", lambda e, b=btn, c=bg: b.config(bg=ACCENT_DIM, fg="white"))
        btn.bind("<Leave>", lambda e, b=btn, c=bg, f=fg: b.config(bg=c, fg=f))
        return btn

    def _show_placeholder(self):
        self.transcript_box.config(state="normal")
        self.transcript_box.delete("1.0", "end")
        self.transcript_box.insert("1.0", "Press  ▶ START  to begin transcribing...")
        self.transcript_box.config(fg=TEXT_DIM, state="disabled")
        self._placeholder_active = True

    def _clear_placeholder(self):
        if self._placeholder_active:
            self.transcript_box.config(state="normal", fg=TEXT_PRIMARY)
            self.transcript_box.delete("1.0", "end")
            self._placeholder_active = False

    def _animate_status(self):
        if self._listening:
            self._dot_count = (self._dot_count + 1) % 2
            col = DANGER if self._dot_count == 0 else "#80001A"
            self.status_dot.config(fg=col)
        self.root.after(600, self._animate_status)

    # ── ACTIONS ──────────────────────────────────────────────────

    def start_listening(self):
        self._listening = True
        self.status_dot.config(fg=DANGER)
        self.status_text.config(text="LIVE", fg=DANGER)
        self.start_btn.config(state="disabled", bg=TEXT_DIM, fg=BG_DEEP)
        self.stop_btn.config(state="normal", bg=DANGER, fg="white")
        self._clear_placeholder()
        self.session_label.config(text=f"SESSION  {time.strftime('%H:%M')}")

        self.transcriber = Transcriber(
            model_size="tiny",
            on_text=lambda text: self.root.after(0, self.append_text, text)
        )
        self.transcriber.start()

    def stop_listening(self):
        self._listening = False
        if self.transcriber:
            self.transcriber.stop()
        self.status_dot.config(fg=TEXT_DIM)
        self.status_text.config(text="STOPPED", fg=TEXT_DIM)
        self.start_btn.config(state="normal", bg=ACCENT, fg=BG_DEEP)
        self.stop_btn.config(state="disabled", bg=BG_CARD, fg=TEXT_DIM)
        self._show_alert("● Recording stopped", SUCCESS)

    def clear_transcript(self):
        self._show_placeholder()
        self._word_count = 0
        self.word_label.config(text="0 words")

    def export_pdf(self):
        content = self.transcript_box.get("1.0", "end").strip()
        if not content or self._placeholder_active:
            messagebox.showwarning("Empty", "Nothing to export yet!")
            return
        try:
            path = export_to_pdf(content)
            self._show_alert("✓ PDF saved successfully", SUCCESS)
            messagebox.showinfo("Saved!", f"Transcript saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))

    def append_text(self, text):
        self._clear_placeholder()
        self.transcript_box.config(state="normal")
        self.transcript_box.insert("end", text + " ")
        self.transcript_box.see("end")
        self.transcript_box.config(state="disabled")
        self._word_count = len(self.transcript_box.get("1.0", "end").split())
        self.word_label.config(text=f"{self._word_count} words")

    def _show_alert(self, message, color=DANGER):
        self.alert_bar.config(text=f"  {message}  ", bg=color, fg=BG_DEEP)
        self.root.after(3500, self._hide_alert)

    def _hide_alert(self):
        self.alert_bar.config(text="", bg=BG_DEEP, fg=BG_DEEP)