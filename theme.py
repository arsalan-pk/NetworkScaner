"""Central theme for the Network Scanner UI.

One place for the colour palette, fonts and ttk widget styles, so every screen
looks consistent and modern. Call apply_theme(root) once per screen.
"""

import math
import tkinter as tk
from tkinter import ttk

# ---- Colour palette (refined dark theme) ----
BG = "#1e2228"            # main window background
SURFACE = "#272c34"       # input fields / panels
BORDER = "#3a414b"        # subtle borders
ACCENT = "#4a90e2"        # primary blue
ACCENT_HOVER = "#5a9ff0"  # button hover
ACCENT_PRESSED = "#3a7bc8"
TEXT = "#e6e8eb"          # main text
TEXT_MUTED = "#9aa3ad"    # secondary text
HEADER = "#5aa0f0"        # headings
SUCCESS = "#2ecc71"
ERROR = "#e74c3c"
LOG_BG = "#14171b"        # terminal-style log background
LOG_FG = "#3ad16a"        # log text (softer green)
RADAR_GREEN = "#00ff00"   # radar sweep (kept bright on purpose)

# ---- Font ----
FONT = "Segoe UI"


def apply_theme(root):
    """Apply the dark theme and widget styles to a window."""
    root.configure(bg=BG)

    style = ttk.Style()
    style.theme_use("clam")

    # Frames
    style.configure("TFrame", background=BG)
    style.configure("Surface.TFrame", background=SURFACE)

    # Labels
    style.configure("TLabel", background=BG, foreground=TEXT, font=(FONT, 11))
    style.configure("Muted.TLabel", background=BG, foreground=TEXT_MUTED, font=(FONT, 10))
    style.configure("Header.TLabel", background=BG, foreground=HEADER, font=(FONT, 16, "bold"))
    style.configure("Title.TLabel", background=BG, foreground=HEADER, font=(FONT, 24, "bold"))
    style.configure("Subtitle.TLabel", background=BG, foreground=TEXT_MUTED, font=(FONT, 12))

    # Buttons (standard, welcome, action all share the same look at different sizes)
    for name, fsize, pad in (("TButton", 11, 10), ("Action.TButton", 12, 12), ("Welcome.TButton", 14, 15)):
        style.configure(name, font=(FONT, fsize, "bold"), background=ACCENT, foreground="white",
                        padding=pad, borderwidth=0, focuscolor="none", relief="flat")
        style.map(name,
                  background=[("active", ACCENT_HOVER), ("pressed", ACCENT_PRESSED)],
                  relief=[("pressed", "flat"), ("!pressed", "flat")])
    style.configure("Welcome.TButton", width=25)

    # Entry fields
    style.configure("TEntry", fieldbackground=SURFACE, foreground=TEXT, borderwidth=1,
                    relief="solid", padding=8, insertcolor=TEXT, bordercolor=BORDER)
    style.map("TEntry", bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)])

    # Combobox
    style.configure("TCombobox", fieldbackground=SURFACE, foreground=TEXT, borderwidth=1,
                    relief="solid", padding=8, arrowcolor=TEXT, bordercolor=BORDER)
    style.map("TCombobox", bordercolor=[("focus", ACCENT)])

    return style


def make_icon(size=48):
    """Build a small radar-style window icon as a Tk PhotoImage (no files needed).

    Returns None if it cannot be built, so the app never breaks over an icon.
    """
    try:
        img = tk.PhotoImage(width=size, height=size)
        img.put(BG, to=(0, 0, size, size))
        cx = cy = size / 2

        # Concentric rings
        for ring in (size * 0.22, size * 0.36, size * 0.48):
            for deg in range(0, 360, 3):
                x = int(cx + ring * math.cos(math.radians(deg)))
                y = int(cy + ring * math.sin(math.radians(deg)))
                if 0 <= x < size and 0 <= y < size:
                    img.put("#1a472a", to=(x, y))

        # Sweep line
        for t in range(0, int(size * 0.48)):
            x = int(cx + t * math.cos(math.radians(-45)))
            y = int(cy + t * math.sin(math.radians(-45)))
            if 0 <= x < size - 1 and 0 <= y < size - 1:
                img.put(RADAR_GREEN, to=(x, y, x + 2, y + 2))

        return img
    except Exception:
        return None
