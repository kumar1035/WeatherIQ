"""
WeatherApp: the main Tkinter application window.

Layout (top → bottom)
─────────────────────
  Header        – app title  +  °C / °F toggle
  Search bar    – city entry  +  Search btn  +  My Location btn
  Status bar    – loading / error / success messages
  Content area  – scrollable canvas containing:
      • Current weather card
      • Hourly forecast strip  (horizontal scroll)
      • 5-day forecast list
"""

import threading
from datetime import datetime

import tkinter as tk
from tkinter import messagebox

import config
from config import COLORS, FONTS
from services.weather_service import WeatherService
from services.location_service import LocationService
from gui.components import (
    DetailCard,
    HourlyCard,
    DailyRow,
    SectionHeader,
    Divider,
    LoadingSpinner,
)


class WeatherApp(tk.Tk):
    """Root Tkinter window and application controller."""

    def __init__(self):
        super().__init__()

        self._weather_svc  = WeatherService()
        self._location_svc = LocationService()

        # ── Application state ────────────────────────────────────────────────
        self._unit: str         = "C"          # "C" or "F"
        self._last_search: dict | None = None  # {'type': 'city'/'coords', 'value': ...}
        self._icon_refs: dict   = {}           # keep PhotoImage objects alive (GC protection)
        self._placeholder       = "Search city (e.g. London, Tokyo, New York)…"

        self._configure_window()
        self._build_ui()
        self._show_welcome()

    # ── Window setup ──────────────────────────────────────────────────────────

    def _configure_window(self):
        self.title("WeatherIQ — Advanced Weather App")
        self.geometry("940x800")
        self.minsize(820, 680)
        self.configure(bg=COLORS["bg"])

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 940) // 2
        y  = (sh - 800) // 2
        self.geometry(f"940x800+{x}+{y}")

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_search_bar()
        self._build_status_bar()
        self._build_scrollable_content()

    # Header ──────────────────────────────────────────────────────────────────

    def _build_header(self):
        hf = tk.Frame(self, bg=COLORS["header"], height=64)
        hf.pack(fill=tk.X)
        hf.pack_propagate(False)

        # App title
        tk.Label(
            hf,
            text="☁  WeatherIQ",
            font=FONTS["title"],
            bg=COLORS["header"],
            fg=COLORS["accent"],
        ).pack(side=tk.LEFT, padx=24, pady=16)

        # Unit toggle (right side)
        uf = tk.Frame(hf, bg=COLORS["header"])
        uf.pack(side=tk.RIGHT, padx=24, pady=16)

        tk.Label(
            uf,
            text="Units:",
            font=FONTS["small"],
            bg=COLORS["header"],
            fg=COLORS["text_secondary"],
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._celsius_btn = tk.Button(
            uf,
            text="°C",
            font=FONTS["small_bold"],
            width=3,
            bg=COLORS["accent"],
            fg="white",
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=lambda: self._set_unit("C"),
        )
        self._celsius_btn.pack(side=tk.LEFT, padx=2)

        self._fahrenheit_btn = tk.Button(
            uf,
            text="°F",
            font=FONTS["small_bold"],
            width=3,
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
            activebackground=COLORS["card2"],
            activeforeground=COLORS["text_primary"],
            relief=tk.FLAT,
            cursor="hand2",
            command=lambda: self._set_unit("F"),
        )
        self._fahrenheit_btn.pack(side=tk.LEFT, padx=2)

    # Search bar ──────────────────────────────────────────────────────────────

    def _build_search_bar(self):
        sf = tk.Frame(self, bg=COLORS["bg"], pady=14)
        sf.pack(fill=tk.X, padx=24)

        # Entry field
        entry_wrap = tk.Frame(
            sf,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        entry_wrap.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        self._search_var = tk.StringVar()
        self._search_entry = tk.Entry(
            entry_wrap,
            textvariable=self._search_var,
            font=FONTS["medium"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],       # placeholder colour
            insertbackground=COLORS["text_primary"],
            relief=tk.FLAT,
            bd=8,
        )
        self._search_entry.pack(fill=tk.BOTH, expand=True, ipady=8)
        self._search_entry.insert(0, self._placeholder)
        self._search_entry.bind("<FocusIn>",  self._on_entry_focus_in)
        self._search_entry.bind("<FocusOut>", self._on_entry_focus_out)
        self._search_entry.bind("<Return>",   lambda _e: self.search_weather())

        # Search button
        self._search_btn = tk.Button(
            sf,
            text="  Search  ",
            font=FONTS["medium_bold"],
            bg=COLORS["accent"],
            fg="white",
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            pady=8,
            command=self.search_weather,
        )
        self._search_btn.pack(side=tk.LEFT, padx=(0, 8))

        # My Location button
        self._loc_btn = tk.Button(
            sf,
            text="📍  My Location",
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
            activebackground=COLORS["card2"],
            activeforeground=COLORS["text_primary"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=8,
            command=self.use_my_location,
        )
        self._loc_btn.pack(side=tk.LEFT)

    # Status bar ──────────────────────────────────────────────────────────────

    def _build_status_bar(self):
        sb = tk.Frame(self, bg=COLORS["bg"], height=28)
        sb.pack(fill=tk.X, padx=24)
        sb.pack_propagate(False)

        self._status_label = tk.Label(
            sb,
            text="",
            font=FONTS["tiny"],
            bg=COLORS["bg"],
            fg=COLORS["text_secondary"],
            anchor="w",
        )
        self._status_label.pack(side=tk.LEFT, fill=tk.Y)

        self._spinner = LoadingSpinner(sb)
        self._spinner.pack(side=tk.RIGHT, pady=4)

    # Scrollable content ──────────────────────────────────────────────────────

    def _build_scrollable_content(self):
        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 8))

        self._canvas = tk.Canvas(outer, bg=COLORS["bg"], highlightthickness=0)
        vbar = tk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vbar.set)

        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(self._canvas, bg=COLORS["bg"])
        self._win_id = self._canvas.create_window((0, 0), window=self._inner, anchor="nw")

        self._inner.bind("<Configure>",  self._on_inner_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)

        # Mousewheel scrolling
        self._canvas.bind_all("<MouseWheel>",        self._on_mousewheel)   # Windows
        self._canvas.bind_all("<Button-4>",          self._on_mousewheel)   # Linux up
        self._canvas.bind_all("<Button-5>",          self._on_mousewheel)   # Linux down

        # Build weather sections (hidden until data arrives)
        self._build_current_section()
        self._build_hourly_section()
        self._build_daily_section()

    def _on_inner_configure(self, _event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfig(self._win_id, width=event.width)

    def _on_mousewheel(self, event):
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")
        else:
            self._canvas.yview_scroll(-int(event.delta / 120), "units")

    # Current weather section ─────────────────────────────────────────────────

    def _build_current_section(self):
        self._current_frame = tk.Frame(
            self._inner,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        # Not packed yet; shown after first successful fetch

        # ── Top row: city name + date ─────────────────────────────────────────
        top = tk.Frame(self._current_frame, bg=COLORS["card"])
        top.pack(fill=tk.X, padx=20, pady=(16, 4))

        self._city_label = tk.Label(
            top,
            text="",
            font=FONTS["large"],
            bg=COLORS["card"],
            fg=COLORS["text_primary"],
        )
        self._city_label.pack(side=tk.LEFT)

        self._date_label = tk.Label(
            top,
            text="",
            font=FONTS["small"],
            bg=COLORS["card"],
            fg=COLORS["text_secondary"],
        )
        self._date_label.pack(side=tk.RIGHT, pady=(4, 0))

        # ── Main row: icon/temp (left) + detail cards (right) ─────────────────
        main = tk.Frame(self._current_frame, bg=COLORS["card"])
        main.pack(fill=tk.X, padx=20, pady=(4, 16))

        left = tk.Frame(main, bg=COLORS["card"])
        left.pack(side=tk.LEFT, padx=(0, 24), anchor="n")

        self._icon_label = tk.Label(
            left, text="", font=("Helvetica", 40),
            bg=COLORS["card"], fg=COLORS["text_primary"],
        )
        self._icon_label.pack()

        self._temp_label = tk.Label(
            left, text="",
            font=FONTS["temp"],
            bg=COLORS["card"], fg=COLORS["text_primary"],
        )
        self._temp_label.pack()

        self._cond_label = tk.Label(
            left, text="",
            font=FONTS["medium"],
            bg=COLORS["card"], fg=COLORS["text_secondary"],
        )
        self._cond_label.pack()

        # Sunrise / sunset row
        sun_frame = tk.Frame(left, bg=COLORS["card"])
        sun_frame.pack(pady=(8, 0))
        self._sunrise_lbl = tk.Label(
            sun_frame, text="", font=FONTS["tiny"],
            bg=COLORS["card"], fg=COLORS["text_secondary"],
        )
        self._sunrise_lbl.pack(side=tk.LEFT, padx=(0, 10))
        self._sunset_lbl = tk.Label(
            sun_frame, text="", font=FONTS["tiny"],
            bg=COLORS["card"], fg=COLORS["text_secondary"],
        )
        self._sunset_lbl.pack(side=tk.LEFT)

        # Detail cards grid (right side)
        right = tk.Frame(main, bg=COLORS["card"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        specs = [
            ("🌡", "Feels Like",  "feels_like"),
            ("💧", "Humidity",    "humidity"),
            ("💨", "Wind Speed",  "wind_speed"),
            ("📊", "Pressure",    "pressure"),
            ("👁", "Visibility",  "visibility"),
            ("🌅", "Sunrise",     "sunrise"),
        ]

        self._detail_cards: dict[str, DetailCard] = {}
        for idx, (icon, label, key) in enumerate(specs):
            row = idx // 3
            col = idx % 3
            card = DetailCard(right, icon, label)
            card.grid(row=row, column=col, padx=4, pady=4, sticky="nsew",
                      ipadx=4, ipady=2)
            self._detail_cards[key] = card

        for c in range(3):
            right.grid_columnconfigure(c, weight=1)

    # Hourly section ──────────────────────────────────────────────────────────

    def _build_hourly_section(self):
        self._hourly_section = tk.Frame(self._inner, bg=COLORS["bg"])

        SectionHeader(self._hourly_section, "Hourly Forecast  (next 24 h)").pack(
            anchor="w", pady=(18, 6)
        )

        outer = tk.Frame(self._hourly_section, bg=COLORS["bg"])
        outer.pack(fill=tk.X)

        self._hourly_canvas = tk.Canvas(
            outer, bg=COLORS["bg"], height=115, highlightthickness=0
        )
        hbar = tk.Scrollbar(outer, orient=tk.HORIZONTAL, command=self._hourly_canvas.xview)
        self._hourly_canvas.configure(xscrollcommand=hbar.set)

        self._hourly_canvas.pack(fill=tk.X)
        hbar.pack(fill=tk.X)

        self._hourly_inner = tk.Frame(self._hourly_canvas, bg=COLORS["bg"])
        self._hourly_canvas.create_window((0, 0), window=self._hourly_inner, anchor="nw")
        self._hourly_inner.bind(
            "<Configure>",
            lambda _e: self._hourly_canvas.configure(
                scrollregion=self._hourly_canvas.bbox("all")
            ),
        )

    # Daily section ───────────────────────────────────────────────────────────

    def _build_daily_section(self):
        self._daily_section = tk.Frame(self._inner, bg=COLORS["bg"])

        SectionHeader(self._daily_section, "5-Day Forecast").pack(
            anchor="w", pady=(18, 6)
        )

        self._daily_container = tk.Frame(self._daily_section, bg=COLORS["bg"])
        self._daily_container.pack(fill=tk.X)

    # ── Welcome placeholder ───────────────────────────────────────────────────

    def _show_welcome(self):
        self._welcome_frame = tk.Frame(self._inner, bg=COLORS["bg"])
        self._welcome_frame.pack(fill=tk.BOTH, expand=True, pady=60)

        tk.Label(
            self._welcome_frame,
            text="☁",
            font=("Helvetica", 64),
            bg=COLORS["bg"],
            fg=COLORS["border"],
        ).pack()

        tk.Label(
            self._welcome_frame,
            text="WeatherIQ",
            font=FONTS["large"],
            bg=COLORS["bg"],
            fg=COLORS["text_secondary"],
        ).pack(pady=(8, 4))

        tk.Label(
            self._welcome_frame,
            text="Search for a city above, or click 📍 My Location to get started.",
            font=FONTS["small"],
            bg=COLORS["bg"],
            fg=COLORS["text_secondary"],
        ).pack()

    # ── Search / Location handlers ────────────────────────────────────────────

    def search_weather(self):
        """Validate city input then kick off background fetch."""
        city = self._search_var.get().strip()

        if not city or city == self._placeholder:
            self._set_status("⚠  Please enter a city name.", error=True)
            self._search_entry.focus_set()
            return

        if len(city) < 2:
            self._set_status("⚠  City name is too short.", error=True)
            return

        self._last_search = {"type": "city", "value": city}
        self._start_fetch(city=city)

    def use_my_location(self):
        """Auto-detect location via IP geolocation then fetch weather."""
        self._set_status("Detecting your location…", loading=True)
        self._set_buttons_enabled(False)

        def run():
            try:
                loc = self._location_svc.get_current_location()
                self._last_search = {
                    "type":  "coords",
                    "value": (loc["lat"], loc["lon"]),
                }
                self.after(0, lambda: self._start_fetch(lat=loc["lat"], lon=loc["lon"]))
            except Exception as exc:
                self.after(0, lambda: self._set_status(f"⚠  {exc}", error=True))
                self.after(0, lambda: self._set_buttons_enabled(True))

        threading.Thread(target=run, daemon=True).start()

    # ── Background data fetch ─────────────────────────────────────────────────

    def _start_fetch(
        self,
        city: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
    ):
        self._set_status("Fetching weather data…", loading=True)
        self._set_buttons_enabled(False)

        def run():
            try:
                raw_current  = self._weather_svc.get_current_weather(city=city, lat=lat, lon=lon)
                raw_forecast = self._weather_svc.get_forecast(city=city, lat=lat, lon=lon)

                current           = self._weather_svc.parse_current_weather(raw_current, self._unit)
                hourly, daily     = self._weather_svc.parse_forecast(raw_forecast, self._unit)

                self.after(0, lambda: self._render_weather(current, hourly, daily))

            except ValueError as exc:
                self.after(0, lambda: self._set_status(f"⚠  {exc}", error=True))
            except ConnectionError as exc:
                self.after(0, lambda: self._set_status(f"⚠  {exc}", error=True))
            except Exception as exc:
                self.after(0, lambda: self._set_status(f"⚠  Unexpected error: {exc}", error=True))
            finally:
                self.after(0, lambda: self._set_buttons_enabled(True))

        threading.Thread(target=run, daemon=True).start()

    # ── Render weather data into widgets ──────────────────────────────────────

    def _render_weather(self, current: dict, hourly: list, daily: list):
        """Update every UI section with fresh data (called on main thread)."""

        # Hide welcome placeholder
        if hasattr(self, "_welcome_frame"):
            self._welcome_frame.pack_forget()

        # ── Current weather ───────────────────────────────────────────────────
        self._current_frame.pack(fill=tk.X, pady=(8, 0))

        self._city_label.config(text=f"{current['city']}, {current['country']}")
        self._date_label.config(text=datetime.now().strftime("%A, %B %d %Y"))
        self._temp_label.config(text=current["temp"])
        self._cond_label.config(text=current["condition"])
        self._sunrise_lbl.config(text=f"🌅 {current['sunrise']}")
        self._sunset_lbl.config(text=f"🌇 {current['sunset']}")

        self._detail_cards["feels_like"].set_value(current["feels_like"])
        self._detail_cards["humidity"].set_value(current["humidity"])
        self._detail_cards["wind_speed"].set_value(current["wind_speed"])
        self._detail_cards["pressure"].set_value(current["pressure"])
        self._detail_cards["visibility"].set_value(current["visibility"])
        self._detail_cards["sunrise"].set_value(current["sunrise"])

        # Load main icon (64 px)
        self._async_load_icon(current["icon"], self._icon_label, size=(64, 64),
                              fallback_size=40)

        # ── Hourly forecast ───────────────────────────────────────────────────
        self._hourly_section.pack(fill=tk.X, pady=(0, 0))

        for w in self._hourly_inner.winfo_children():
            w.destroy()

        for slot in hourly:
            card = HourlyCard(self._hourly_inner, slot["time"], slot["temp"])
            card.pack(side=tk.LEFT, padx=4, pady=3)
            self._async_load_icon(slot["icon"], card.icon_label, size=(32, 32),
                                  fallback_size=18)

        # ── Daily forecast ────────────────────────────────────────────────────
        self._daily_section.pack(fill=tk.X, pady=(0, 16))

        for w in self._daily_container.winfo_children():
            w.destroy()

        for day in daily:
            row = DailyRow(
                self._daily_container,
                day["day"],
                day["date"],
                day["condition"],
                day["high"],
                day["low"],
            )
            row.pack(fill=tk.X, pady=2)
            self._async_load_icon(day["icon"], row.icon_label, size=(30, 30),
                                  fallback_size=18)

        self._set_status(
            f"Last updated: {datetime.now().strftime('%H:%M:%S')}",
            success=True,
        )

    # ── Icon loading (background thread, PIL optional) ────────────────────────

    def _async_load_icon(
        self,
        icon_code: str,
        label: tk.Label,
        size: tuple = (50, 50),
        fallback_size: int = 20,
    ):
        """Download an icon in a background thread; fall back to emoji on failure."""

        def run():
            photo = self._weather_svc.fetch_icon_image(icon_code, size)
            if photo:
                # Keep reference so Python's GC doesn't collect the PhotoImage
                self._icon_refs[f"{icon_code}_{size}"] = photo
                self.after(0, lambda: label.config(image=photo, text=""))
            else:
                emoji = config.WEATHER_EMOJIS.get(icon_code, "🌡")
                self.after(
                    0,
                    lambda: label.config(
                        text=emoji,
                        font=("Helvetica", fallback_size),
                        image="",
                    ),
                )

        threading.Thread(target=run, daemon=True).start()

    # ── Unit switching ────────────────────────────────────────────────────────

    def _set_unit(self, unit: str):
        if unit == self._unit:
            return
        self._unit = unit

        if unit == "C":
            self._celsius_btn.config(bg=COLORS["accent"],    fg="white")
            self._fahrenheit_btn.config(bg=COLORS["card"],   fg=COLORS["text_secondary"])
        else:
            self._fahrenheit_btn.config(bg=COLORS["accent"], fg="white")
            self._celsius_btn.config(bg=COLORS["card"],      fg=COLORS["text_secondary"])

        # Re-fetch with the new unit if we have a previous search
        if self._last_search:
            if self._last_search["type"] == "city":
                self._start_fetch(city=self._last_search["value"])
            else:
                lat, lon = self._last_search["value"]
                self._start_fetch(lat=lat, lon=lon)

    # ── Search entry placeholder helpers ─────────────────────────────────────

    def _on_entry_focus_in(self, _event):
        if self._search_var.get() == self._placeholder:
            self._search_entry.delete(0, tk.END)
            self._search_entry.config(fg=COLORS["text_primary"])

    def _on_entry_focus_out(self, _event):
        if not self._search_var.get().strip():
            self._search_entry.insert(0, self._placeholder)
            self._search_entry.config(fg=COLORS["text_secondary"])

    # ── Status bar helpers ────────────────────────────────────────────────────

    def _set_status(
        self,
        msg: str,
        loading: bool = False,
        error: bool = False,
        success: bool = False,
    ):
        if loading:
            self._spinner.start()
            self._status_label.config(text=msg, fg=COLORS["text_secondary"])
        else:
            self._spinner.stop()
            if error:
                self._status_label.config(text=msg, fg=COLORS["error"])
            elif success:
                self._status_label.config(text=msg, fg=COLORS["success"])
            else:
                self._status_label.config(text=msg, fg=COLORS["text_secondary"])

    def _set_buttons_enabled(self, enabled: bool):
        state = tk.NORMAL if enabled else tk.DISABLED
        self._search_btn.config(state=state)
        self._loc_btn.config(state=state)
