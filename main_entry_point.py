#!/usr/bin/env python3
"""
Network Scanner - Mobile Edition
Optimized for Android Termux

A comprehensive network reconnaissance tool designed specifically for mobile devices.
Features dual concurrency engines (asyncio/threading), battery awareness, and
adaptive resource management.

Usage:
    python main.py

Author: Network Scanner Team
Version: 1.0.0 (Phase 1)
License: MIT
"""

import sys
import signal
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    print_header,
    print_success,
    print_error,
    print_warning,
    print_info,
    Colors,
    check_battery_level,
    get_available_memory_mb,
    get_total_memory_mb
)
from config import config
from menu import run_menu


def check_dependencies() -> bool:
    """
    Check if all required dependencies are installed.
    
    Returns:
        True if all dependencies are available, False otherwise.
    """
    missing_deps = []
    
    try:
        import httpx
    except ImportError:
        missing_deps.append("httpx")
    
    try:
        import psutil
    except ImportError:
        missing_deps.append("psutil")
    
    if missing_deps:
        print_error("Missing required dependencies!")
        print(f"\n{Colors.BRIGHT_WHITE}Please install the following packages:{Colors.RESET}\n")
        for dep in missing_deps:
            print(f"  pip install {dep}")
        print(f"\n{Colors.BRIGHT_YELLOW}Or install all dependencies at once:{Colors.RESET}")
        print(f"  pip install httpx psutil\n")
        return False
    
    return True


def display_welcome() -> None:
    """Display welcome message and system check."""
    print_header("NETWORK SCANNER - MOBILE EDITION")
    
    print(f"{Colors.BRIGHT_CYAN}Welcome to Network Scanner!{Colors.RESET}")
    print(f"{Colors.DIM}Optimized for Android Termux environments{Colors.RESET}\n")
    
    # System checks
    print(f"{Colors.BRIGHT_WHITE}[SYSTEM CHECK]{Colors.RESET}")
    
    # Memory check
    available_mb = get_available_memory_mb()
    total_mb = get_total_memory_mb()
    memory_color = Colors.BRIGHT_GREEN if available_mb > 500 else Colors.BRIGHT_YELLOW
    
    print(f"  Memory: {memory_color}{available_mb:.0f}MB available{Colors.RESET} "
          f"({Colors.DIM}{total_mb:.0f}MB total{Colors.RESET})")
    
    if available_mb < 200:
        print_warning("Low memory detected. Consider closing other apps.")
    
    # Battery check
    battery_ok, battery_msg = check_battery_level()
    battery_color = Colors.BRIGHT_GREEN if battery_ok else Colors.BRIGHT_YELLOW
    print(f"  {battery_color}{battery_msg}{Colors.RESET}")
    
    # Configuration check
    profile = config.get_profile()
    print(f"  Profile: {Colors.BRIGHT_CYAN}{profile.name}{Colors.RESET}")
    print(f"  Engine: {Colors.BRIGHT_CYAN}{config.engine_mode}{Colors.RESET}")
    
    print()
    print(f"{Colors.BRIGHT_GREEN}✓ System ready!{Colors.RESET}\n")


def setup_signal_handlers() -> None:
    """
    Setup signal handlers for graceful shutdown.
    
    This ensures that scans are properly terminated and resources are
    cleaned up if the user interrupts the program.
    """
    def signal_handler(sig, frame):
        print(f"\n\n{Colors.BRIGHT_YELLOW}⚠ Scan interrupted by user{Colors.RESET}")
        print(f"{Colors.DIM}Cleaning up...{Colors.RESET}")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    try:
        signal.signal(signal.SIGTERM, signal_handler)
    except AttributeError:
        # SIGTERM might not be available on all platforms
        pass


def display_first_time_tips() -> None:
    """Display helpful tips for first-time users."""
    config_path = Path(config.config_path)
    
    # Check if this is first run (no config file exists)
    if not config_path.exists():
        print(f"\n{Colors.BRIGHT_CYAN}{Colors.BOLD}[FIRST TIME USER TIPS]{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_WHITE}1. Start with HTTP Checks{Colors.RESET}")
        print(f"   {Colors.DIM}Quick way to test if websites are online{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_WHITE}2. Choose the Right Profile{Colors.RESET}")
        print(f"   {Colors.DIM}Light: For cellular data or low battery{Colors.RESET}")
        print(f"   {Colors.DIM}Standard: Good balance for WiFi scanning{Colors.RESET}")
        print(f"   {Colors.DIM}Deep: Maximum thoroughness for stable connections{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_WHITE}3. Asyncio is Recommended{Colors.RESET}")
        print(f"   {Colors.DIM}Use asyncio engine for most network scanning tasks{Colors.RESET}")
        print(f"   {Colors.DIM}It's faster and uses less memory on mobile devices{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_WHITE}4. Save Your Results{Colors.RESET}")
        print(f"   {Colors.DIM}Results are saved to: {config.output.results_directory}{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_YELLOW}Tip: Press 'S' in the main menu to configure settings{Colors.RESET}\n")
        
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")


def check_termux_environment() -> None:
    """
    Check if running in Termux and provide environment-specific tips.
    """
    # Simple check for Termux by looking at PREFIX environment variable
    import os
    
    if os.environ.get('PREFIX', '').startswith('/data/data/com.termux'):
        print(f"\n{Colors.BRIGHT_GREEN}✓ Termux environment detected{Colors.RESET}")
        
        # Check for Termux:API
        try:
            import subprocess
            result = subprocess.run(
                ['termux-battery-status'],
                capture_output=True,
                timeout=2
            )
            if result.returncode == 0:
                print(f"{Colors.BRIGHT_GREEN}✓ Termux:API available{Colors.RESET}")
            else:
                print(f"{Colors.BRIGHT_YELLOW}⚠ Termux:API not found{Colors.RESET}")
                print(f"{Colors.DIM}  Install for battery monitoring: pkg install termux-api{Colors.RESET}")
        except Exception:
            print(f"{Colors.BRIGHT_YELLOW}⚠ Termux:API not available{Colors.RESET}")
        
        print()


def main():
    """
    Main entry point for the application.
    
    This function orchestrates the startup sequence, performs system checks,
    and launches the interactive menu system.
    """
    try:
        # Setup signal handlers for graceful shutdown
        setup_signal_handlers()
        
        # Check dependencies first
        if not check_dependencies():
            sys.exit(1)
        
        # Display welcome and system information
        display_welcome()
        
        # Check if running in Termux
        check_termux_environment()
        
        # Show first-time tips if applicable
        display_first_time_tips()
        
        # Launch interactive menu
        run_menu()
        
    except KeyboardInterrupt:
        print(f"\n\n{Colors.BRIGHT_YELLOW}Program interrupted by user{Colors.RESET}")
        sys.exit(0)
    
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        print(f"\n{Colors.BRIGHT_RED}The application encountered an unexpected error.{Colors.RESET}")
        print(f"{Colors.DIM}If this persists, please check your configuration or reinstall.{Colors.RESET}\n")
        
        # Print traceback for debugging
        import traceback
        print(f"{Colors.DIM}Debug information:{Colors.RESET}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()