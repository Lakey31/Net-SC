"""
Utility Functions for Network Scanner

This module provides cross-cutting utility functions used throughout the application.
It includes network helpers, system resource detection, output formatting, and
mobile-specific utilities optimized for Android Termux.

Design Philosophy:
- Pure functions with no side effects where possible
- Defensive programming with graceful error handling
- Mobile-first implementations that work on resource-constrained devices
"""

import os
import sys
import socket
import subprocess
import psutil
import time
from typing import Optional, Tuple, Dict, Any, List
from datetime import datetime
from pathlib import Path


# ============================================================================
# SYSTEM RESOURCE DETECTION
# ============================================================================

def get_available_memory_mb() -> float:
    """
    Get currently available system memory in megabytes.
    
    On Android/Termux, this helps us adapt concurrency to available resources.
    We use psutil which works cross-platform including Termux.
    
    Returns:
        Available memory in MB, or a conservative estimate if detection fails.
    """
    try:
        mem = psutil.virtual_memory()
        return mem.available / (1024 * 1024)  # Convert bytes to MB
    except Exception:
        # If we can't detect memory, assume a conservative 512MB available
        return 512.0


def get_total_memory_mb() -> float:
    """
    Get total system memory in megabytes.
    
    Returns:
        Total memory in MB, or 2048 if detection fails (typical low-end device).
    """
    try:
        mem = psutil.virtual_memory()
        return mem.total / (1024 * 1024)
    except Exception:
        return 2048.0


def get_memory_usage_mb() -> float:
    """
    Get current process memory usage in megabytes.
    
    This helps us monitor our own footprint and detect memory leaks.
    
    Returns:
        Current process memory usage in MB.
    """
    try:
        process = psutil.Process(os.getpid())
        mem_info = process.memory_info()
        return mem_info.rss / (1024 * 1024)  # Resident set size in MB
    except Exception:
        return 0.0


def calculate_optimal_workers(profile_max: int) -> int:
    """
    Calculate optimal number of workers based on available system resources.
    
    This implements adaptive threading - we reduce concurrency on devices
    with limited RAM to prevent out-of-memory crashes.
    
    Args:
        profile_max: Maximum workers allowed by the selected profile.
    
    Returns:
        Optimal worker count considering current system resources.
    """
    available_mb = get_available_memory_mb()
    total_mb = get_total_memory_mb()
    
    # If we have less than 500MB available, be very conservative
    if available_mb < 500:
        optimal = min(5, profile_max)
    # If less than 1GB available, use moderate concurrency
    elif available_mb < 1024:
        optimal = min(10, profile_max)
    # If less than 2GB total RAM (likely mobile device), cap at 20
    elif total_mb < 2048:
        optimal = min(20, profile_max)
    # Otherwise, use the profile maximum
    else:
        optimal = profile_max
    
    return optimal


def get_cpu_count() -> int:
    """
    Get the number of CPU cores available.
    
    Returns:
        Number of CPU cores, or 2 if detection fails.
    """
    try:
        return os.cpu_count() or 2
    except Exception:
        return 2


# ============================================================================
# BATTERY MONITORING (TERMUX-SPECIFIC)
# ============================================================================

def get_battery_status() -> Optional[Dict[str, Any]]:
    """
    Get current battery status using termux-battery-status.
    
    This requires Termux:API to be installed. If not available, returns None.
    Battery monitoring helps prevent draining the device during long scans.
    
    Returns:
        Dictionary with battery info (percentage, status, temperature) or None.
    """
    try:
        # Check if termux-battery-status is available
        result = subprocess.run(
            ['termux-battery-status'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            import json
            return json.loads(result.stdout)
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
        pass
    
    return None


def check_battery_level() -> Tuple[bool, str]:
    """
    Check if battery level is sufficient for scanning.
    
    Returns:
        Tuple of (is_sufficient, message) where message explains any issues.
    """
    battery = get_battery_status()
    
    if battery is None:
        # Can't check battery, assume it's OK but warn user
        return True, "Battery status unavailable (Termux:API not installed)"
    
    percentage = battery.get('percentage', 100)
    status = battery.get('status', 'UNKNOWN')
    
    # If plugged in, no concerns
    if status in ['CHARGING', 'FULL']:
        return True, f"Battery: {percentage}% ({status})"
    
    # If battery is low, warn user
    if percentage < 20:
        return False, f"Battery critically low: {percentage}%"
    elif percentage < 40:
        return True, f"Battery moderate: {percentage}% (consider charging soon)"
    else:
        return True, f"Battery sufficient: {percentage}%"


# ============================================================================
# NETWORK UTILITIES
# ============================================================================

def is_valid_ip(ip: str) -> bool:
    """
    Validate if a string is a valid IPv4 or IPv6 address.
    
    Args:
        ip: String to validate.
    
    Returns:
        True if valid IP address, False otherwise.
    """
    try:
        socket.inet_pton(socket.AF_INET, ip)
        return True
    except socket.error:
        try:
            socket.inet_pton(socket.AF_INET6, ip)
            return True
        except socket.error:
            return False


def is_valid_domain(domain: str) -> bool:
    """
    Basic validation for domain names.
    
    Args:
        domain: String to validate as domain name.
    
    Returns:
        True if appears to be valid domain, False otherwise.
    """
    if not domain or len(domain) > 253:
        return False
    
    # Check for valid characters and structure
    parts = domain.split('.')
    if len(parts) < 2:
        return False
    
    for part in parts:
        if not part or len(part) > 63:
            return False
        if not all(c.isalnum() or c == '-' for c in part):
            return False
        if part.startswith('-') or part.endswith('-'):
            return False
    
    return True


def resolve_dns(hostname: str, timeout: float = 5.0) -> Optional[str]:
    """
    Resolve a hostname to an IP address with timeout.
    
    On mobile networks, DNS can be slow or fail intermittently. This function
    provides a timeout to prevent hanging indefinitely.
    
    Args:
        hostname: Hostname to resolve.
        timeout: Maximum time to wait for resolution.
    
    Returns:
        IP address as string, or None if resolution fails.
    """
    try:
        # Set socket timeout for DNS resolution
        old_timeout = socket.getdefaulttimeout()
        socket.setdefaulttimeout(timeout)
        
        ip = socket.gethostbyname(hostname)
        
        # Restore original timeout
        socket.setdefaulttimeout(old_timeout)
        
        return ip
    except (socket.gaierror, socket.timeout):
        socket.setdefaulttimeout(old_timeout)
        return None


def get_network_type() -> str:
    """
    Attempt to determine current network type (WiFi vs Cellular).
    
    This is best-effort on Termux and may not always be accurate.
    
    Returns:
        String indicating network type: "wifi", "cellular", or "unknown".
    """
    try:
        # On Termux, we can try to detect via termux-wifi-connectioninfo
        result = subprocess.run(
            ['termux-wifi-connectioninfo'],
            capture_output=True,
            text=True,
            timeout=3
        )
        
        if result.returncode == 0:
            import json
            wifi_info = json.loads(result.stdout)
            if wifi_info.get('ssid'):
                return "wifi"
    except Exception:
        pass
    
    # If we can't determine, assume unknown
    return "unknown"


# ============================================================================
# OUTPUT FORMATTING AND DISPLAY
# ============================================================================

class Colors:
    """
    ANSI color codes for terminal output.
    
    These make the output more readable and help users quickly identify
    important information, errors, and success messages.
    """
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    
    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright variants
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'


def print_header(text: str) -> None:
    """
    Print a formatted header with visual separation.
    
    Args:
        text: Header text to display.
    """
    width = min(80, get_terminal_width())
    separator = "=" * width
    
    print(f"\n{Colors.BRIGHT_CYAN}{Colors.BOLD}{separator}{Colors.RESET}")
    print(f"{Colors.BRIGHT_CYAN}{Colors.BOLD}{text.center(width)}{Colors.RESET}")
    print(f"{Colors.BRIGHT_CYAN}{Colors.BOLD}{separator}{Colors.RESET}\n")


def print_success(text: str) -> None:
    """Print a success message in green."""
    print(f"{Colors.BRIGHT_GREEN}✓ {text}{Colors.RESET}")


def print_error(text: str) -> None:
    """Print an error message in red."""
    print(f"{Colors.BRIGHT_RED}✗ {text}{Colors.RESET}")


def print_warning(text: str) -> None:
    """Print a warning message in yellow."""
    print(f"{Colors.BRIGHT_YELLOW}⚠ {text}{Colors.RESET}")


def print_info(text: str) -> None:
    """Print an info message in blue."""
    print(f"{Colors.BRIGHT_BLUE}ℹ {text}{Colors.RESET}")


def get_terminal_width() -> int:
    """
    Get the current terminal width in characters.
    
    Returns:
        Terminal width, or 80 if detection fails.
    """
    try:
        return os.get_terminal_size().columns
    except Exception:
        return 80


def format_bytes(bytes_value: int) -> str:
    """
    Format byte count as human-readable string.
    
    Args:
        bytes_value: Number of bytes.
    
    Returns:
        Formatted string like "1.5 MB" or "432 KB".
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds as human-readable string.
    
    Args:
        seconds: Duration in seconds.
    
    Returns:
        Formatted string like "2m 34s" or "1h 15m 23s".
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    
    if minutes < 60:
        return f"{minutes}m {secs}s"
    
    hours = minutes // 60
    minutes = minutes % 60
    return f"{hours}h {minutes}m {secs}s"


def create_progress_bar(current: int, total: int, width: int = 30) -> str:
    """
    Create a text-based progress bar.
    
    Args:
        current: Current progress value.
        total: Total value representing 100%.
        width: Width of progress bar in characters.
    
    Returns:
        Formatted progress bar string.
    """
    if total == 0:
        percent = 0
    else:
        percent = (current / total) * 100
    
    filled = int((current / total) * width) if total > 0 else 0
    bar = '█' * filled + '░' * (width - filled)
    
    return f"[{bar}] {percent:.1f}%"


# ============================================================================
# FILE AND PATH UTILITIES
# ============================================================================

def ensure_directory(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path to ensure exists.
    
    Returns:
        Path object for the directory.
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_unique_filename(base_path: str, extension: str = "") -> str:
    """
    Generate a unique filename by appending timestamp.
    
    Args:
        base_path: Base path/name for the file.
        extension: File extension to append.
    
    Returns:
        Unique filename with timestamp.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if extension and not extension.startswith('.'):
        extension = f".{extension}"
    
    return f"{base_path}_{timestamp}{extension}"


# ============================================================================
# INPUT VALIDATION AND PARSING
# ============================================================================

def parse_port_range(port_str: str) -> List[int]:
    """
    Parse port specification into list of ports.
    
    Supports formats like:
    - "80" (single port)
    - "80,443,8080" (comma-separated)
    - "80-100" (range)
    - "80,443,8000-8010" (mixed)
    
    Args:
        port_str: Port specification string.
    
    Returns:
        List of port numbers.
    
    Raises:
        ValueError: If port specification is invalid.
    """
    ports = []
    
    for part in port_str.split(','):
        part = part.strip()
        
        if '-' in part:
            # Parse range
            try:
                start, end = part.split('-')
                start_port = int(start.strip())
                end_port = int(end.strip())
                
                if not (1 <= start_port <= 65535) or not (1 <= end_port <= 65535):
                    raise ValueError(f"Port numbers must be between 1-65535")
                
                if start_port > end_port:
                    raise ValueError(f"Invalid range: {start_port}-{end_port}")
                
                ports.extend(range(start_port, end_port + 1))
            except ValueError as e:
                raise ValueError(f"Invalid port range '{part}': {e}")
        else:
            # Parse single port
            try:
                port = int(part)
                if not (1 <= port <= 65535):
                    raise ValueError(f"Port {port} out of range (1-65535)")
                ports.append(port)
            except ValueError:
                raise ValueError(f"Invalid port number: '{part}'")
    
    return sorted(list(set(ports)))  # Remove duplicates and sort


def parse_target_list(input_text: str) -> List[str]:
    """
    Parse input text into list of targets (IPs or domains).
    
    Handles:
    - Comma-separated values
    - Newline-separated values
    - Mixed whitespace
    
    Args:
        input_text: Raw input text containing targets.
    
    Returns:
        List of cleaned target strings.
    """
    # Split by both commas and newlines
    targets = []
    for line in input_text.split('\n'):
        for target in line.split(','):
            target = target.strip()
            if target:
                targets.append(target)
    
    return targets


# ============================================================================
# TIME AND RATE CALCULATION
# ============================================================================

class RateCalculator:
    """
    Calculate and track operations per second.
    
    This helps display real-time scanning speed to users and can be used
    for adaptive throttling if needed.
    """
    
    def __init__(self, window_size: int = 10):
        """
        Initialize rate calculator.
        
        Args:
            window_size: Number of recent samples to average over.
        """
        self.window_size = window_size
        self.timestamps: List[float] = []
        self.counts: List[int] = []
    
    def add_sample(self, count: int) -> None:
        """
        Add a sample of completed operations.
        
        Args:
            count: Number of operations completed since last sample.
        """
        self.timestamps.append(time.time())
        self.counts.append(count)
        
        # Keep only recent samples
        if len(self.timestamps) > self.window_size:
            self.timestamps.pop(0)
            self.counts.pop(0)
    
    def get_rate(self) -> float:
        """
        Calculate current rate in operations per second.
        
        Returns:
            Operations per second, or 0 if insufficient data.
        """
        if len(self.timestamps) < 2:
            return 0.0
        
        time_span = self.timestamps[-1] - self.timestamps[0]
        if time_span == 0:
            return 0.0
        
        total_ops = sum(self.counts)
        return total_ops / time_span
