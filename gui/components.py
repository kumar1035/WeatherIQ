"""
Reusable Tkinter widget components used throughout the WeatherIQ GUI.

Components
----------
DetailCard        – shows a single weather metric (label + value) in a mini card
HourlyCard        – one time-slot in the horizontal hourly forecast strip
DailyRow          – one day row in the 5-day forecast list
SectionHeader     – a styled section title label
Divider           – a thin horizontal separator line
LoadingSpinner    – animated "dots" label to show background activity
"""

import tkinter as tk
from config import COLORS, FONTS


# ── Helpers ───────────────────────────────────────────────────────────────────

def _card_frame(parent: tk.Widget, **kwargs) -> tk.Frame:
    """Return a Frame styled as a card (dark background + visible border)."""
    defaults = dict(
        bg=COLORS["card"],
        highlightbackground=COLORS["border"],
        highlightthickness=1,
    )
    defaults.update(kwargs)
    return tk.Frame(parent, **defaults)


# ── DetailCard ────────────────────────────────────────────────────────────────

class DetailCard(tk.Frame):
    """
    A compact card that displays one weather metric, e.g.:
        💧 Humidity
        65%
    """

    def __init__(self, parent: tk.Widget, icon: str, label: str, value: str = "--"):
        super().__init__(
            parent,
            bg=COLORS["card2"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self._lbl_label = tk.Label(
            self,
            text=f"{icon}  {label}",
            font=FONTS["tiny"],
            bg=COLORS["card2"],
            fg=COLORS["text_secondary"],
            anchor="w",
        )
        self._lbl_label.pack(anchor="w", padx=10, pady=(8, 0))

        self._lbl_value = tk.Label(
            self,
            text=value,
            font=FONTS["small_bold"],
            bg=COLORS["card2"],
            fg=COLORS["text_primary"],
            anchor="w",
        )
        self._lbl_value.pack(anchor="w", padx=10, pady=(2, 8))

    def set_value(self, value: str):
        self._lbl_value.config(text=value)


# ── HourlyCard ────────────────────────────────────────────────────────────────

class HourlyCard(tk.Frame):
    """
    A small card in the horizontal hourly strip:
        10 AM
        [icon]
        18°
    """

    def __init__(self, parent: tk.Widget, time_str: str, temp: str):
        super().__init__(
            parent,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        tk.Label(
            self,
            text=time_str,
            font=FONTS["tiny"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
        ).pack(pady=(8, 0), padx=14)

        # Icon placeholder — updated later with actual image or emoji
        self.icon_label = tk.Label(
            self,
            text="",
            font=("Helvetica", 20),
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
        )
        self.icon_label.pack(pady=2)

        tk.Label(
            self,
            text=temp,
            font=FONTS["small_bold"],
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
        ).pack(pady=(0, 8), padx=14)


# ── DailyRow ──────────────────────────────────────────────────────────────────

class DailyRow(tk.Frame):
    """
    One row in the 5-day forecast:
        Monday   [icon]  Partly Cloudy      28° / 18°
    """

    def __init__(
        self,
        parent: tk.Widget,
        day: str,
        date: str,
        condition: str,
        high: str,
        low: str,
    ):
        super().__init__(
            parent,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )

        # Day + date
        day_frame = tk.Frame(self, bg=COLORS["card"], width=120)
        day_frame.pack(side=tk.LEFT, padx=(15, 0), pady=10)
        day_frame.pack_propagate(False)
        tk.Label(
            day_frame,
            text=day,
            font=FONTS["small_bold"],
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            day_frame,
            text=date,
            font=FONTS["tiny"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
            anchor="w",
        ).pack(anchor="w")

        # Weather icon placeholder
        self.icon_label = tk.Label(
            self,
            text="",
            font=("Helvetica", 20),
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
        )
        self.icon_label.pack(side=tk.LEFT, padx=15)

        # Condition text
        tk.Label(
            self,
            text=condition,
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
            width=22,
            anchor="w",
        ).pack(side=tk.LEFT, padx=5)

        # High / Low
        temp_frame = tk.Frame(self, bg=COLORS["card"])
        temp_frame.pack(side=tk.RIGHT, padx=20)
        tk.Label(
            temp_frame,
            text=high,
            font=FONTS["small_bold"],
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
        ).pack(side=tk.LEFT)
        tk.Label(
            temp_frame,
            text=" / ",
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
        ).pack(side=tk.LEFT)
        tk.Label(
            temp_frame,
            text=low,
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
        ).pack(side=tk.LEFT)


# ── SectionHeader ─────────────────────────────────────────────────────────────

class SectionHeader(tk.Label):
    """Styled section title label."""

    def __init__(self, parent: tk.Widget, text: str):
        super().__init__(
            parent,
            text=text,
            font=FONTS["section_header"],
            bg=COLORS["bg"],
            fg=COLORS["text_primary"],
            anchor="w",
        )


# ── Divider ───────────────────────────────────────────────────────────────────

class Divider(tk.Frame):
    """Thin horizontal separator."""

    def __init__(self, parent: tk.Widget):
        super().__init__(parent, bg=COLORS["border"], height=1)


# ── LoadingSpinner ────────────────────────────────────────────────────────────

class LoadingSpinner(tk.Label):
    """
    Animated "⬤ ⬤ ⬤" dots label.
    Call start() to begin animation, stop() to freeze it.
    """

    _FRAMES = ["⬤ ○ ○", "○ ⬤ ○", "○ ○ ⬤", "○ ⬤ ○"]

    def __init__(self, parent: tk.Widget):
        super().__init__(
            parent,
            text="",
            font=FONTS["tiny"],
            bg=COLORS["bg"],
            fg=COLORS["accent"],
        )
        self._running = False
        self._frame_idx = 0
        self._job = None

    def start(self):
        self._running = True
        self._tick()

    def stop(self):
        self._running = False
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.config(text="")

    def _tick(self):
        if not self._running:
            return
        self.config(text=self._FRAMES[self._frame_idx % len(self._FRAMES)])
        self._frame_idx += 1
        self._job = self.after(350, self._tick)
