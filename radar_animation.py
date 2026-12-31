"""Radar animation drawing.

A single helper that draws one frame of the sweeping radar used on the
Network Discovery screen. The screen owns the timing loop and calls this each
frame; keeping the drawing here keeps the screen file small.
"""

import math
import random

CENTER_X = 125
CENTER_Y = 125
RADIUS = 100


def draw_radar(canvas, angle, center_x=CENTER_X, center_y=CENTER_Y, radius=RADIUS):
    """Draw one frame of the radar on the given canvas at the given sweep angle."""
    canvas.delete("all")

    # Concentric radar circles
    for i in range(1, 5):
        r = radius * (i / 4)
        canvas.create_oval(
            center_x - r, center_y - r,
            center_x + r, center_y + r,
            outline="#1a472a", width=1
        )

    # Cross lines (horizontal, vertical, two diagonals)
    canvas.create_line(center_x - radius, center_y, center_x + radius, center_y,
                       fill="#1a472a", width=1)
    canvas.create_line(center_x, center_y - radius, center_x, center_y + radius,
                       fill="#1a472a", width=1)
    canvas.create_line(center_x - radius * 0.7, center_y - radius * 0.7,
                       center_x + radius * 0.7, center_y + radius * 0.7,
                       fill="#1a472a", width=1)
    canvas.create_line(center_x - radius * 0.7, center_y + radius * 0.7,
                       center_x + radius * 0.7, center_y - radius * 0.7,
                       fill="#1a472a", width=1)

    # Main sweep line
    sweep_end_x = center_x + radius * math.cos(math.radians(angle))
    sweep_end_y = center_y - radius * math.sin(math.radians(angle))
    canvas.create_line(center_x, center_y, sweep_end_x, sweep_end_y,
                       fill="#00ff00", width=2)

    # Fading trailing lines
    for i in range(1, 4):
        fade_angle = angle - (i * 15)
        fade_end_x = center_x + radius * math.cos(math.radians(fade_angle))
        fade_end_y = center_y - radius * math.sin(math.radians(fade_angle))
        alpha = 255 - (i * 60)
        color = f"#{0:02x}{alpha:02x}{0:02x}" if alpha > 0 else "#001100"
        canvas.create_line(center_x, center_y, fade_end_x, fade_end_y,
                           fill=color, width=2)

    # Occasional random target blip
    if angle % 30 == 0:
        blip_angle = random.randint(0, 360)
        blip_distance = random.randint(20, radius - 10)
        blip_x = center_x + blip_distance * math.cos(math.radians(blip_angle))
        blip_y = center_y - blip_distance * math.sin(math.radians(blip_angle))
        canvas.create_oval(blip_x - 3, blip_y - 3, blip_x + 3, blip_y + 3,
                           fill="#ff0000", outline="#ff6666")
