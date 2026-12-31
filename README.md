# Network Scanner

A desktop network scanning tool with a clean graphical interface, built in Python.
It acts as a friendly front-end for [Nmap](https://nmap.org/), letting you scan a
single target or discover every device on your local network — and then export the
results as an HTML report.

Developed by **Arsalan Khan**.

## Features

- **Two scan modes**
  - **Target IP Scan** – scan a single IP address or domain.
  - **Network Discovery** – automatically detect your own network and find all live
    devices on it, with an animated radar display.
- **Multiple scan profiles** – choose the right level of detail for the job:
  - Intense Scan (OS, services, default scripts)
  - Quick Scan (common ports, fast)
  - Ping Scan (host discovery only)
  - Comprehensive Network Scan (all ports)
- **Live scan log** – results stream into a terminal-style window as the scan runs.
- **HTML reports** – save a shareable report of your scan results with one click.
- **Clean dark-themed interface** – built with Tkinter, no web browser required.

## Requirements

- **Python 3.8** or higher
- **Nmap** installed and available in your system PATH ([download Nmap](https://nmap.org/download.html))
- The **python-nmap** package (installed below)
- **Tkinter** (included with most Python installations)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/arsalan-pk/NetworkScaner.git
   cd NetworkScaner
   ```

2. Install the Python dependency:
   ```bash
   pip install python-nmap
   ```

3. Make sure Nmap itself is installed:
   - **Windows:** download the installer from [nmap.org](https://nmap.org/download.html)
   - **Linux (Debian/Ubuntu):** `sudo apt install nmap`
   - **macOS:** `brew install nmap`

## Usage

Run the application from the project folder:

```bash
python NetworkScanner.py
```

1. On the welcome screen, choose **Network Discovery** or **Target IP Scan**.
2. Enter your name, the target (an IP, a domain, or a network range), and a scan profile.
3. Click **Start Scan** and watch the results in the log window.
4. When the scan finishes, click **Generate Report** to save an HTML report.

> **Note:** Some scans (such as OS detection) need administrator/root privileges.
> On Windows, run the app as Administrator; on Linux/macOS, run it with `sudo`.

## Legal & Ethical Use

Only scan networks and devices that you own or have explicit permission to test.
Unauthorized scanning may be illegal in your country. This tool is intended for
learning and for authorized security assessments.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
