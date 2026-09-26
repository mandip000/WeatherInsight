"""
ui_dialogs.py
---------------
A single function, show_dialog(), that replaces Tkinter's plain
default message boxes with a small pop-up styled to match the app's
dark neon theme. Used for every alert, warning, error, and success
message so the whole app feels consistent instead of switching to a
plain gray Windows/Mac dialog box.
"""

import tkinter as tk
import config

# Border/accent color and icon used for each type of message
_STYLE = {
    "info":    (config.ACCENT_COLOR, "i"),
    "warning": ("#ffb300", "!"),
    "error":   (config.ALERT_COLOR, "x"),
    "success": (config.FG_COLOR, "OK"),
}


def show_dialog(parent, title, message, kind="info"):
    """
    Shows a themed, modal pop-up window with an OK button.
    kind: "info", "warning", "error", or "success" — controls the color/icon.
    """
    color, icon = _STYLE.get(kind, _STYLE["info"])

    win = tk.Toplevel(parent)
    win.title(title)
    win.configure(bg=config.PANEL_COLOR)
    win.resizable(False, False)
    win.transient(parent)

    # Colored border effect using a frame around the content
    border = tk.Frame(win, bg=color, padx=2, pady=2)
    border.pack(fill="both", expand=True)
    content = tk.Frame(border, bg=config.PANEL_COLOR)
    content.pack(fill="both", expand=True)

    tk.Label(
        content, text=icon, bg=config.PANEL_COLOR, fg=color,
        font=(config.FONT_FAMILY, 16, "bold"),
    ).pack(pady=(18, 4))

    tk.Label(
        content, text=title.upper(), bg=config.PANEL_COLOR, fg=color,
        font=(config.FONT_FAMILY, 11, "bold"),
    ).pack()

    tk.Label(
        content, text=message, bg=config.PANEL_COLOR, fg=config.FG_COLOR,
        font=(config.FONT_FAMILY, 10), wraplength=320, justify="center",
    ).pack(padx=26, pady=14)

    tk.Button(
        content, text="OK", command=win.destroy,
        bg=config.BUTTON_BG, fg=color, activebackground=color,
        activeforeground=config.PANEL_COLOR, font=(config.FONT_FAMILY, 9, "bold"),
        relief="flat", bd=0, highlightbackground=color, highlightthickness=1,
        padx=22, pady=6, cursor="hand2",
    ).pack(pady=(0, 18))

    # Center the dialog over the parent window
    win.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (win.winfo_width() // 2)
    y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (win.winfo_height() // 2)
    win.geometry(f"+{max(x,0)}+{max(y,0)}")

    win.grab_set()
    win.wait_window()
