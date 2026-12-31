"""Network Scanner - application entry point.

Run this file to start the app:

    python NetworkScanner.py

It opens the welcome screen, from which you can choose Network Discovery
or Target IP Scan.
"""

import tkinter as tk

from welcome_screen import WelcomeScreen


def main():
    root = tk.Tk()
    WelcomeScreen(root)
    root.mainloop()


if __name__ == "__main__":
    main()
