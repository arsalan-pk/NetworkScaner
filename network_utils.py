"""Network helper functions.

Pure logic for discovering the local network configuration and working out
network ranges. Kept separate from the UI so it is easy to read, reuse and test.
"""

import platform
import re
import subprocess


def get_local_network_info():
    """Return (ip, subnet_mask, network_cidr) for the local machine."""
    try:
        system = platform.system().lower()
        if system == "windows":
            return _get_windows_network_info()
        return _get_linux_network_info()
    except Exception as e:
        raise Exception(f"Error getting network info: {str(e)}")


def _get_windows_network_info():
    """Get network info on Windows using ipconfig."""
    try:
        result = subprocess.run(['ipconfig'], capture_output=True, text=True, timeout=10)

        if result.returncode != 0:
            raise Exception(f"Failed to execute 'ipconfig' command: {result.stderr}")

        lines = result.stdout.split('\n')
        current_adapter = None
        adapters = []

        for raw_line in lines:
            # An adapter header starts at the left margin; its detail lines are
            # indented. Check indentation on the raw line BEFORE stripping it.
            if raw_line and not raw_line[0].isspace():
                current_adapter = {'name': raw_line.strip(), 'ip': None, 'subnet': None}
                adapters.append(current_adapter)
                continue

            if current_adapter is None:
                continue

            line = raw_line.strip()
            if 'IPv4 Address' in line:
                ip_match = re.search(r'IPv4 Address[\. ]*:\s*(\d+\.\d+\.\d+\.\d+)', line)
                if ip_match:
                    current_adapter['ip'] = ip_match.group(1)
            elif 'Subnet Mask' in line:
                subnet_match = re.search(r'Subnet Mask[\. ]*:\s*(\d+\.\d+\.\d+\.\d+)', line)
                if subnet_match:
                    current_adapter['subnet'] = subnet_match.group(1)

        # Keep only adapters with a usable IPv4 address and subnet
        valid = [a for a in adapters if a['ip'] and a['subnet']
                 and not a['ip'].startswith('127.')
                 and not a['ip'].startswith('169.254.')
                 and not a['ip'].startswith('0.')]

        if not valid:
            raise Exception("No suitable network interface found")

        # Prefer a real home/office LAN (192.168.x, then 10.x) over virtual
        # adapters such as WSL / Hyper-V / Docker (often in the 172.x range).
        def _rank(a):
            if a['ip'].startswith('192.168.'):
                return 0
            if a['ip'].startswith('10.'):
                return 1
            return 2

        adapter = sorted(valid, key=_rank)[0]
        prefix_length = subnet_to_prefix_length(adapter['subnet'])
        network_cidr = f"{adapter['ip']}/{prefix_length}"
        return adapter['ip'], adapter['subnet'], network_cidr

    except subprocess.TimeoutExpired:
        raise Exception("Timeout while executing 'ipconfig' command")
    except Exception as e:
        raise Exception(f"Error getting Windows network info: {str(e)}")


def _get_linux_network_info():
    """Get network info on Linux using the 'ip a' command."""
    try:
        result = subprocess.run(['ip', 'a'], capture_output=True, text=True, timeout=10)

        if result.returncode != 0:
            raise Exception(f"Failed to execute 'ip a' command: {result.stderr}")

        ip_pattern = r'inet (\d+\.\d+\.\d+\.\d+)/(\d+)'
        matches = re.findall(ip_pattern, result.stdout)

        if not matches:
            raise Exception("No IPv4 addresses found")

        for ip, prefix_length in matches:
            if not ip.startswith('127.') and not ip.startswith('169.254.'):
                subnet_mask = prefix_to_subnet_mask(int(prefix_length))
                return ip, subnet_mask, f"{ip}/{prefix_length}"

        ip, prefix_length = matches[0]
        subnet_mask = prefix_to_subnet_mask(int(prefix_length))
        return ip, subnet_mask, f"{ip}/{prefix_length}"

    except subprocess.TimeoutExpired:
        raise Exception("Timeout while executing 'ip a' command")
    except FileNotFoundError:
        raise Exception("'ip' command not found. Please install iproute2 package")
    except Exception as e:
        raise Exception(f"Error getting Linux network info: {str(e)}")


def subnet_to_prefix_length(subnet_mask):
    """Convert a subnet mask (e.g. 255.255.255.0) to a CIDR prefix length."""
    try:
        parts = list(map(int, subnet_mask.split('.')))
        binary_str = ''.join(f'{part:08b}' for part in parts)
        return binary_str.count('1')
    except Exception:
        return 24  # Default to /24 if conversion fails


def prefix_to_subnet_mask(prefix_length):
    """Convert a CIDR prefix length to a subnet mask."""
    if prefix_length < 0 or prefix_length > 32:
        return "255.255.255.255"

    mask = (0xffffffff << (32 - prefix_length)) & 0xffffffff
    return ".".join(str((mask >> (8 * (3 - i))) & 0xff) for i in range(4))


def get_network_range(ip_with_prefix):
    """Turn an IP/prefix (e.g. 192.168.1.50/24) into its network range."""
    ip, prefix = ip_with_prefix.split('/')
    ip_parts = list(map(int, ip.split('.')))
    prefix_length = int(prefix)

    if prefix_length <= 8:
        return f"{ip_parts[0]}.0.0.0/{prefix_length}"
    if prefix_length <= 16:
        return f"{ip_parts[0]}.{ip_parts[1]}.0.0/{prefix_length}"
    if prefix_length <= 24:
        return f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/{prefix_length}"
    return f"{ip}/{prefix_length}"
