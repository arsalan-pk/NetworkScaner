"""Scan profile settings.

Maps the human-friendly scan profile names (shown in the UI) to the nmap
command-line arguments they use, and says which ones need elevated privileges.
Kept separate so the scanner engine stays focused on running scans.
"""

# Profiles that need sudo / administrator rights (e.g. for OS detection).
SUDO_PROFILES = ["Intense", "Comprehensive", "Quick"]


def get_scan_args(profile):
    """Return the nmap arguments for a given scan profile name."""
    if "Intense" in profile:
        # -A: OS detection, version detection, script scanning, traceroute
        return "-A -T4"
    if "Quick" in profile:
        return "-T4 -F"  # Fast scan (fewer ports)
    if "Ping" in profile or "Network Discovery" in profile:
        return "-sn -n"  # Ping scan only, no DNS resolution
    if "Comprehensive" in profile:
        return "-A -T4 -p-"  # All ports with OS detection
    return "-A -T4"  # Default to an intense scan


def needs_sudo(profile):
    """Return True if the profile needs elevated privileges."""
    return any(name in profile for name in SUDO_PROFILES)
