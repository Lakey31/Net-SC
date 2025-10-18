"""
Interactive Menu System

This module provides the text-based user interface for the network scanner.
It's optimized for mobile screens with clear, concise menus and single-key navigation.

Design Philosophy:
- Mobile-first: Fits comfortably on small terminal screens
- Minimal scrolling: Most menus fit within 24 lines
- Clear feedback: Every action provides immediate visual confirmation
- Graceful errors: User-friendly error messages with suggested fixes
"""

import sys
import time
from typing import List, Optional, Callable, Dict, Any

from config import config, ScanProfile
from utils import (
    print_header,
    print_success,
    print_error,
    print_warning,
    print_info,
    Colors,
    get_terminal_width,
    check_battery_level,
    get_available_memory_mb,
    parse_port_range,
    parse_target_list,
    create_progress_bar,
    format_duration,
    RateCalculator
)
from engines import create_engine, EngineFactory
from scanners import (
    check_http_async,
    check_http_sync,
    resolve_dns_async,
    resolve_dns_sync,
    scan_ports_on_host_async,
    scan_ports_on_host,
    scan_host_comprehensive_async,
    scan_host_comprehensive_sync
)
from results import results_manager, ScanMetadata
from cdn_database import cdn_db


class MenuSystem:
    """
    Main menu system for the network scanner.
    
    Provides an interactive interface for configuring and running scans,
    viewing results, and managing settings.
    """
    
    def __init__(self):
        """Initialize the menu system."""
        self.running = True
        self.current_scan_id = None
    
    def clear_screen(self) -> None:
        """Clear the terminal screen (works on most systems)."""
        print("\033[H\033[J", end="")
    
    def display_banner(self) -> None:
        """Display the application banner."""
        width = min(80, get_terminal_width())
        print(f"\n{Colors.BRIGHT_CYAN}{Colors.BOLD}")
        print("╔" + "═" * (width - 2) + "╗")
        print("║" + "NETWORK SCANNER - MOBILE EDITION".center(width - 2) + "║")
        print("║" + "Optimized for Android Termux".center(width - 2) + "║")
        print("╚" + "═" * (width - 2) + "╝")
        print(Colors.RESET)
    
    def display_system_status(self) -> None:
        """Display current system status and configuration."""
        profile = config.get_profile()
        memory_mb = get_available_memory_mb()
        battery_ok, battery_msg = check_battery_level()
        
        print(f"\n{Colors.DIM}[SYSTEM STATUS]{Colors.RESET}")
        print(f"  Profile: {Colors.BRIGHT_YELLOW}{profile.name}{Colors.RESET} | "
              f"Engine: {Colors.BRIGHT_YELLOW}{config.engine_mode}{Colors.RESET} | "
              f"Memory: {Colors.BRIGHT_GREEN if memory_mb > 500 else Colors.BRIGHT_RED}{memory_mb:.0f}MB{Colors.RESET}")
        
        if not battery_ok:
            print(f"  {Colors.BRIGHT_RED}⚠ {battery_msg}{Colors.RESET}")
        print()
    
    def main_menu(self) -> None:
        """Display and handle the main menu."""
        while self.running:
            self.clear_screen()
            self.display_banner()
            self.display_system_status()
            
            print(f"{Colors.BRIGHT_WHITE}{Colors.BOLD}[MAIN MENU]{Colors.RESET}")
            print(f"  {Colors.BRIGHT_CYAN}1{Colors.RESET}. HTTP/HTTPS Availability Check")
            print(f"  {Colors.BRIGHT_CYAN}2{Colors.RESET}. Port Scanner")
            print(f"  {Colors.BRIGHT_CYAN}3{Colors.RESET}. DNS Resolution")
            print(f"  {Colors.BRIGHT_CYAN}4{Colors.RESET}. Comprehensive Host Scan")
            print(f"  {Colors.BRIGHT_CYAN}5{Colors.RESET}. View Recent Scans")
            print()
            print(f"  {Colors.BRIGHT_CYAN}S{Colors.RESET}. Settings & Configuration")
            print(f"  {Colors.BRIGHT_CYAN}E{Colors.RESET}. Select Execution Engine")
            print(f"  {Colors.BRIGHT_CYAN}Q{Colors.RESET}. Quit")
            print()
            
            choice = input(f"{Colors.BRIGHT_WHITE}Select option: {Colors.RESET}").strip().upper()
            
            if choice == '1':
                self.http_check_menu()
            elif choice == '2':
                self.port_scan_menu()
            elif choice == '3':
                self.dns_resolution_menu()
            elif choice == '4':
                self.comprehensive_scan_menu()
            elif choice == '5':
                self.view_recent_scans()
            elif choice == 'S':
                self.settings_menu()
            elif choice == 'E':
                self.engine_selection_menu()
            elif choice == 'Q':
                self.running = False
                print_success("Goodbye!")
            else:
                print_error("Invalid option. Press Enter to continue...")
                input()
    
    def engine_selection_menu(self) -> None:
        """Menu for selecting execution engine."""
        self.clear_screen()
        print_header("CONCURRENCY ENGINE SELECTION")
        
        print(f"{Colors.BRIGHT_WHITE}Please choose the best engine for your scanning task:{Colors.RESET}\n")
        
        print(f"{Colors.BRIGHT_GREEN}❯ 1. Asyncio/Httpx Engine{Colors.RESET} {Colors.BRIGHT_YELLOW}(Recommended){Colors.RESET}")
        print(f"   - Best for: I/O-Bound tasks (Network Requests, Bulk HTTP/DNS Checks)")
        print(f"   - Max Concurrency: 5000+ simultaneous requests")
        print(f"   - Why choose: Uses single thread for massive efficient concurrency")
        print(f"                 Ideal for lists containing 1,000+ targets\n")
        
        print(f"{Colors.BRIGHT_BLUE}❯ 2. Threading Engine{Colors.RESET}")
        print(f"   - Best for: CPU-Bound tasks (Complex processing, small lists)")
        print(f"   - Max Threads: Limited to 50 workers (mobile optimized)")
        print(f"   - Why choose: Uses OS threads for CPU-intensive operations")
        print(f"                 Prevents event loop blocking\n")
        
        print(f"{Colors.DIM}❯ 0. Back to Main Menu{Colors.RESET}\n")
        print("-" * 80)
        
        choice = input(f"\n{Colors.BRIGHT_WHITE}Select Engine (1 or 2): {Colors.RESET}").strip()
        
        if choice == '1':
            config.engine_mode = "asyncio"
            print_success("Asyncio engine selected!")
            config.save()
            time.sleep(1)
        elif choice == '2':
            config.engine_mode = "threading"
            print_success("Threading engine selected!")
            config.save()
            time.sleep(1)
        elif choice == '0':
            return
        else:
            print_error("Invalid selection")
            time.sleep(1)
    
    def settings_menu(self) -> None:
        """Menu for managing settings and profiles."""
        while True:
            self.clear_screen()
            print_header("SETTINGS & CONFIGURATION")
            
            profile = config.get_profile()
            
            print(f"{Colors.BRIGHT_WHITE}[CURRENT SETTINGS]{Colors.RESET}")
            print(f"  Active Profile: {Colors.BRIGHT_YELLOW}{profile.name}{Colors.RESET}")
            print(f"  Max Workers: {profile.max_workers}")
            print(f"  Connection Timeout: {profile.connection_timeout}s")
            print(f"  Retry Attempts: {profile.retry_attempts}")
            print()
            
            print(f"{Colors.BRIGHT_WHITE}[OPTIONS]{Colors.RESET}")
            print(f"  {Colors.BRIGHT_CYAN}1{Colors.RESET}. Change Scan Profile")
            print(f"  {Colors.BRIGHT_CYAN}2{Colors.RESET}. View All Profiles")
            print(f"  {Colors.BRIGHT_CYAN}3{Colors.RESET}. Reset to Defaults")
            print(f"  {Colors.BRIGHT_CYAN}0{Colors.RESET}. Back to Main Menu")
            print()
            
            choice = input(f"{Colors.BRIGHT_WHITE}Select option: {Colors.RESET}").strip()
            
            if choice == '1':
                self.change_profile_menu()
            elif choice == '2':
                self.view_profiles()
            elif choice == '3':
                config.__init__()
                print_success("Settings reset to defaults!")
                config.save()
                time.sleep(1)
            elif choice == '0':
                break
            else:
                print_error("Invalid option")
                time.sleep(1)
    
    def change_profile_menu(self) -> None:
        """Menu for changing scan profile."""
        self.clear_screen()
        print_header("SELECT SCAN PROFILE")
        
        profiles = config.PROFILES
        
        for idx, (key, profile) in enumerate(profiles.items(), 1):
            active = " ★" if key == config.active_profile else ""
            print(f"{Colors.BRIGHT_CYAN}{idx}{Colors.RESET}. {Colors.BRIGHT_WHITE}{profile.name}{Colors.RESET}{active}")
            print(f"   Workers: {profile.max_workers} | Timeout: {profile.connection_timeout}s")
            print(f"   {Colors.DIM}{profile.description}{Colors.RESET}")
            print()
        
        choice = input(f"{Colors.BRIGHT_WHITE}Select profile (1-{len(profiles)}): {Colors.RESET}").strip()
        
        try:
            idx = int(choice) - 1
            profile_keys = list(profiles.keys())
            if 0 <= idx < len(profile_keys):
                config.set_profile(profile_keys[idx])
                print_success(f"Profile changed to: {profiles[profile_keys[idx]].name}")
                config.save()
                time.sleep(1)
            else:
                print_error("Invalid selection")
                time.sleep(1)
        except ValueError:
            print_error("Please enter a number")
            time.sleep(1)
    
    def view_profiles(self) -> None:
        """Display detailed information about all profiles."""
        self.clear_screen()
        print_header("SCAN PROFILES DETAILS")
        
        for key, profile in config.PROFILES.items():
            print(f"\n{Colors.BRIGHT_WHITE}{Colors.BOLD}{profile.name.upper()}{Colors.RESET}")
            print(f"  Max Workers: {profile.max_workers}")
            print(f"  Connection Timeout: {profile.connection_timeout}s")
            print(f"  Read Timeout: {profile.read_timeout}s")
            print(f"  Retry Attempts: {profile.retry_attempts}")
            print(f"  {Colors.DIM}{profile.description}{Colors.RESET}")
        
        print()
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
    
    def http_check_menu(self) -> None:
        """Menu for HTTP/HTTPS availability checking."""
        self.clear_screen()
        print_header("HTTP/HTTPS AVAILABILITY CHECK")
        
        print(f"{Colors.BRIGHT_WHITE}Enter targets to check (one per line, or comma-separated):{Colors.RESET}")
        print(f"{Colors.DIM}Examples: google.com, example.com, 192.168.1.1{Colors.RESET}")
        print(f"{Colors.DIM}Press Ctrl+D (or Ctrl+Z on Windows) when done:{Colors.RESET}\n")
        
        # Read multiple lines of input
        lines = []
        try:
            while True:
                line = input()
                if line.strip():
                    lines.append(line)
        except EOFError:
            pass
        
        if not lines:
            print_warning("No targets entered")
            time.sleep(1)
            return
        
        # Parse targets
        targets = parse_target_list('\n'.join(lines))
        
        if not targets:
            print_error("No valid targets found")
            time.sleep(2)
            return
        
        print_info(f"Checking {len(targets)} target(s)...")
        
        # Perform scan
        self.run_http_check(targets)
    
    def run_http_check(self, targets: List[str]) -> None:
        """Execute HTTP availability check scan."""
        start_time = time.time()
        
        # Create engine
        engine = create_engine()
        
        # Progress tracking
        completed = 0
        rate_calc = RateCalculator()
        
        def progress_callback(current: int, total: int, result: Any) -> None:
            nonlocal completed
            completed = current
            rate_calc.add_sample(1)
            
            # Display progress
            progress = create_progress_bar(current, total, 40)
            rate = rate_calc.get_rate()
            elapsed = time.time() - start_time
            eta = (total - current) / rate if rate > 0 else 0
            
            print(f"\r{progress} | {current}/{total} | "
                  f"{rate:.1f} req/s | ETA: {format_duration(eta)}", end='', flush=True)
        
        # Select appropriate scanner function
        if config.engine_mode == "asyncio":
            scan_func = check_http_async
        else:
            scan_func = check_http_sync
        
        # Execute scan
        print(f"\n{Colors.BRIGHT_CYAN}Scanning...{Colors.RESET}\n")
        results = engine.run(scan_func, targets, progress_callback=progress_callback)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Process results
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        
        # Create metadata
        metadata = ScanMetadata(
            scan_id=results_manager.generate_scan_id(),
            scan_type="http_check",
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            total_targets=len(targets),
            successful=successful,
            failed=failed,
            engine_used=config.engine_mode,
            profile_used=config.active_profile,
            config_snapshot=config.to_dict()
        )
        
        # Display results summary
        print("\n\n")
        results_manager.display_scan_summary(metadata)
        
        # Show key findings
        print(f"{Colors.BRIGHT_WHITE}[KEY FINDINGS]{Colors.RESET}")
        cdn_counts = {}
        for result in results:
            if result.success:
                cdn = result.data.get('cdn_provider')
                if cdn:
                    cdn_counts[cdn] = cdn_counts.get(cdn, 0) + 1
        
        if cdn_counts:
            print(f"{Colors.BRIGHT_GREEN}CDN Providers Detected:{Colors.RESET}")
            for cdn, count in sorted(cdn_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  • {cdn}: {count} site(s)")
        
        # Save results
        print()
        save_choice = input(f"{Colors.BRIGHT_WHITE}Save results? (Y/n): {Colors.RESET}").strip().lower()
        
        if save_choice != 'n':
            result_dicts = [
                {
                    "target": r.target,
                    "success": r.success,
                    "data": r.data,
                    "error": r.error,
                    "scan_time": r.scan_time
                }
                for r in results
            ]
            
            saved_files = results_manager.save_results(result_dicts, metadata)
            
            for fmt, filepath in saved_files.items():
                print_success(f"Saved {fmt.upper()}: {filepath}")
        
        print()
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
    
    def port_scan_menu(self) -> None:
        """Menu for port scanning."""
        self.clear_screen()
        print_header("PORT SCANNER")
        
        # Get target
        target = input(f"{Colors.BRIGHT_WHITE}Enter target (IP or hostname): {Colors.RESET}").strip()
        
        if not target:
            print_warning("No target entered")
            time.sleep(1)
            return
        
        # Get ports
        print(f"\n{Colors.BRIGHT_WHITE}Enter ports to scan:{Colors.RESET}")
        print(f"{Colors.DIM}Examples: 80, 443, 8080 OR 1-1000 OR 80,443,8000-8100{Colors.RESET}")
        port_input = input(f"{Colors.BRIGHT_WHITE}Ports: {Colors.RESET}").strip()
        
        if not port_input:
            # Use common ports
            ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 5432, 8080, 8443]
            print_info(f"Using common ports: {', '.join(map(str, ports))}")
        else:
            try:
                ports = parse_port_range(port_input)
            except ValueError as e:
                print_error(str(e))
                time.sleep(2)
                return
        
        print_info(f"Scanning {len(ports)} port(s) on {target}...")
        time.sleep(1)
        
        # Perform scan
        self.run_port_scan(target, ports)
    
    def run_port_scan(self, target: str, ports: List[int]) -> None:
        """Execute port scan."""
        start_time = time.time()
        
        # Select appropriate scanner
        if config.engine_mode == "asyncio":
            import asyncio
            loop = asyncio.get_event_loop()
            result = loop.run_until_complete(scan_ports_on_host_async(target, ports))
        else:
            result = scan_ports_on_host(target, ports)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Display results
        print(f"\n{Colors.BRIGHT_WHITE}[SCAN RESULTS]{Colors.RESET}")
        print(f"Target: {target}")
        print(f"Duration: {format_duration(duration)}")
        print()
        
        if result['open_ports']:
            print(f"{Colors.BRIGHT_GREEN}Open Ports ({len(result['open_ports'])}):{{Colors.RESET}")
            for port in result['open_ports']:
                print(f"  • Port {port}/tcp")
        else:
            print(f"{Colors.BRIGHT_YELLOW}No open ports found{Colors.RESET}")
        
        print()
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
    
    def dns_resolution_menu(self) -> None:
        """Menu for DNS resolution."""
        self.clear_screen()
        print_header("DNS RESOLUTION")
        
        print(f"{Colors.BRIGHT_WHITE}Enter hostnames (one per line, or comma-separated):{Colors.RESET}")
        print(f"{Colors.DIM}Press Ctrl+D (or Ctrl+Z on Windows) when done:{Colors.RESET}\n")
        
        lines = []
        try:
            while True:
                line = input()
                if line.strip():
                    lines.append(line)
        except EOFError:
            pass
        
        if not lines:
            print_warning("No hostnames entered")
            time.sleep(1)
            return
        
        targets = parse_target_list('\n'.join(lines))
        
        if not targets:
            print_error("No valid targets")
            time.sleep(2)
            return
        
        self.run_dns_resolution(targets)
    
    def run_dns_resolution(self, targets: List[str]) -> None:
        """Execute DNS resolution scan."""
        start_time = time.time()
        engine = create_engine()
        
        # Select scanner
        if config.engine_mode == "asyncio":
            scan_func = resolve_dns_async
        else:
            scan_func = resolve_dns_sync
        
        print(f"\n{Colors.BRIGHT_CYAN}Resolving...{Colors.RESET}\n")
        results = engine.run(scan_func, targets)
        
        end_time = time.time()
        
        # Display results
        print(f"\n{Colors.BRIGHT_WHITE}[RESOLUTION RESULTS]{Colors.RESET}\n")
        
        for result in results:
            if result.success:
                data = result.data
                print(f"{Colors.BRIGHT_GREEN}✓{Colors.RESET} {result.target}")
                print(f"  IP: {data.get('ip_address', 'N/A')}")
                if data.get('cname'):
                    print(f"  CNAME: {data['cname']}")
                if data.get('cdn_provider'):
                    print(f"  CDN: {data['cdn_provider']}")
                print()
            else:
                print(f"{Colors.BRIGHT_RED}✗{Colors.RESET} {result.target} - {result.error}\n")
        
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
    
    def comprehensive_scan_menu(self) -> None:
        """Menu for comprehensive host scanning."""
        self.clear_screen()
        print_header("COMPREHENSIVE HOST SCAN")
        
        print(f"{Colors.BRIGHT_YELLOW}This performs multiple checks: DNS, Ports, HTTP, SSL{Colors.RESET}\n")
        
        target = input(f"{Colors.BRIGHT_WHITE}Enter target hostname: {Colors.RESET}").strip()
        
        if not target:
            print_warning("No target entered")
            time.sleep(1)
            return
        
        print_info("Starting comprehensive scan...")
        self.run_comprehensive_scan(target)
    
    def run_comprehensive_scan(self, target: str) -> None:
        """Execute comprehensive host scan."""
        if config.engine_mode == "asyncio":
            import asyncio
            loop = asyncio.get_event_loop()
            result = loop.run_until_complete(scan_host_comprehensive_async(target))
        else:
            result = scan_host_comprehensive_sync(target)
        
        # Display comprehensive results
        print(f"\n{Colors.BRIGHT_WHITE}[COMPREHENSIVE SCAN RESULTS]{Colors.RESET}\n")
        print(f"Target: {Colors.BRIGHT_CYAN}{target}{Colors.RESET}\n")
        
        # DNS info
        dns = result.get('dns', {})
        if dns.get('ip_address'):
            print(f"{Colors.BRIGHT_GREEN}DNS:{Colors.RESET}")
            print(f"  IP: {dns['ip_address']}")
            if dns.get('cdn_provider'):
                print(f"  CDN: {dns['cdn_provider']}")
            print()
        
        # Port info
        ports = result.get('ports', {})
        if ports.get('open_ports'):
            print(f"{Colors.BRIGHT_GREEN}Open Ports:{Colors.RESET}")
            for port in ports['open_ports']:
                print(f"  • {port}/tcp")
            print()
        
        # HTTP info
        http = result.get('http', {})
        if http.get('http_status') or http.get('https_status'):
            print(f"{Colors.BRIGHT_GREEN}HTTP/HTTPS:{Colors.RESET}")
            if http.get('http_status'):
                print(f"  HTTP: {http['http_status']}")
            if http.get('https_status'):
                print(f"  HTTPS: {http['https_status']}")
            if http.get('server_header'):
                print(f"  Server: {http['server_header']}")
            print()
        
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
    
    def view_recent_scans(self) -> None:
        """Display recent scan history."""
        self.clear_screen()
        print_header("RECENT SCANS")
        
        scans = results_manager.list_recent_scans(limit=10)
        
        if not scans:
            print_warning("No previous scans found")
            print()
            input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")
            return
        
        for idx, scan in enumerate(scans, 1):
            print(f"{Colors.BRIGHT_CYAN}{idx}.{Colors.RESET} {Colors.BRIGHT_WHITE}{scan.get('scan_type', 'unknown').upper()}{Colors.RESET}")
            print(f"   ID: {scan.get('scan_id')}")
            print(f"   Targets: {scan.get('total_targets')} | Success: {scan.get('successful')} | Failed: {scan.get('failed')}")
            print(f"   Duration: {format_duration(scan.get('duration', 0))}")
            print()
        
        input(f"{Colors.BRIGHT_WHITE}Press Enter to continue...{Colors.RESET}")


def run_menu():
    """Entry point for running the menu system."""
    menu = MenuSystem()
    try:
        menu.main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.BRIGHT_YELLOW}Interrupted by user{Colors.RESET}")
        sys.exit(0)