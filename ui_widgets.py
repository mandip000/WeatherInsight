"""
ui_widgets.py — small reusable pieces shared across the dashboard:
card containers, sidebar nav buttons, and a country-code-to-flag-emoji
helper (used next to the city name, e.g. "NP" -> the Nepal flag).
"""

import tkinter as tk
import config


def make_card(parent, **kwargs):
    """A styled panel used for every 'card' on the dashboard."""
    card = tk.Frame(parent, bg=config.CARD_COLOR, highlightbackground=config.CARD_BORDER,
                     highlightthickness=1, **kwargs)
    return card


def make_card_title(card, text, icon=""):
    row = tk.Frame(card, bg=config.CARD_COLOR)
    row.pack(fill="x", padx=16, pady=(14, 6))
    label_text = f"{icon}  {text}" if icon else text
    tk.Label(row, text=label_text, bg=config.CARD_COLOR, fg=config.FG_COLOR,
              font=(config.FONT_FAMILY, 12, "bold")).pack(side="left")
    return row


def make_sidebar_button(parent, text, icon, command, active=False):
    bg = config.ACCENT_COLOR if active else config.SIDEBAR_COLOR
    fg = "#ffffff" if active else config.MUTED_COLOR

    btn = tk.Button(
        parent, text=f"  {icon}   {text}", command=command,
        bg=bg, fg=fg, activebackground=config.ACCENT_COLOR, activeforeground="#ffffff",
        font=(config.FONT_FAMILY, 11), anchor="w", relief="flat", bd=0,
        padx=14, pady=10, cursor="hand2",
    )
    return btn


def country_to_flag(country_code):
    """Converts a 2-letter country code (e.g. 'NP') into a flag emoji."""
    if not country_code or len(country_code) != 2:
        return ""
    try:
        return "".join(chr(0x1F1E6 + ord(c.upper()) - ord("A")) for c in country_code)
    except (TypeError, ValueError):
        return ""


def deg_to_compass(deg):
    """Converts a wind direction in degrees into a compass label (e.g. 'NE')."""
    directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                  "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    idx = int((deg / 22.5) + 0.5) % 16
    return directions[idx]


def draw_gauge(canvas, cx, cy, radius, fraction, color, track_color, width=12):
    """Draws a circular progress ring on a Canvas: a muted background track
    plus a colored arc proportional to `fraction` (0.0 to 1.0)."""
    canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                        outline=track_color, width=width)
    extent = -360 * max(0.0, min(fraction, 1.0))
    canvas.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                       start=90, extent=extent, style="arc", outline=color, width=width)
