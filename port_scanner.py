"""
Core Scanning Functions

This module implements the actual scanning logic for various network reconnaissance
tasks. All functions are designed to work with both asyncio and threading engines
through appropriate wrapper patterns.

Each scanner returns standardized data structures that can be processed uniformly.
"""

import socket
import asyncio
import httpx
import ssl
from typing import Dict, Any, List, Optional, Tuple
from urllib.parse import urlparse
import time

from config import config
from utils import resolve_dns, is_valid_ip, is_valid_domain
from cdn_database import cdn_db


# ============================================================================
# PORT SCANNING
# ============================================================================

def scan_port_sync(target: str, port: int, timeout: float = 3.0) -> bool:
    """
    Synchronous port scan using raw sockets.
    
    This function attempts to establish a TCP connection to determine if
    a port is open. It's designed for use with the threading engine.
    
    Args:
        target: IP address or hostname to scan
        port: Port number to check
        timeout: Connection timeout in seconds
    
    Returns:
        True if port is open, False otherwise.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    
    try:
        # Resolve hostname to IP if needed
        if not is_valid_ip(target):
            ip = resolve_dns(target, timeout)
            if not ip:
                return False
            target = ip
        
        # Attempt connection
        result = sock.connect_ex((target, port))
        sock.close()
        
        return result == 0  # 0 means success (port open)
        
    except (socket.timeout, socket.error):
        return False
    finally:
        sock.close()


async def scan_port_async(target: str, port: int, timeout: float = 3.0) -> bool:
    """
    Asynchronous port scan.
    
    This function performs the same operation as scan_port_sync but using
    asyncio, making it suitable for the asyncio engine with high concurrency.
    
    Args:
        target: IP address or hostname to scan
        port: Port number to check
        timeout: Connection timeout in seconds
    
    Returns:
        True if port is open, False otherwise.
    """
    try:
        # asyncio's open_connection is the async equivalent of socket.connect
        await asyncio.wait_for(
            asyncio.open_connection(target, port),
            timeout=timeout
        )
        return True
        
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return False


def scan_ports_on_host(host: str, ports: List[int]) -> Dict[str, Any]:
    """
    Scan multiple ports on a single host (synchronous version).
    
    This is a convenience function that scans all specified ports and
    returns a comprehensive result.
    
    Args:
        host: Target hostname or IP
        ports: List of port numbers to scan
    
    Returns:
        Dictionary with scan results and open ports.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    open_ports = []
    closed_ports = []
    
    for port in ports:
        if scan_port_sync(host, port, timeout):
            open_ports.append(port)
        else:
            closed_ports.append(port)
    
    return {
        "host": host,
        "open_ports": sorted(open_ports),
        "closed_ports": sorted(closed_ports),
        "total_scanned": len(ports),
        "open_count": len(open_ports)
    }


async def scan_ports_on_host_async(host: str, ports: List[int]) -> Dict[str, Any]:
    """
    Scan multiple ports on a single host (async version).
    
    Args:
        host: Target hostname or IP
        ports: List of port numbers to scan
    
    Returns:
        Dictionary with scan results and open ports.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    # Create tasks for all ports
    tasks = [scan_port_async(host, port, timeout) for port in ports]
    
    # Execute all scans concurrently
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    open_ports = []
    closed_ports = []
    
    for port, result in zip(ports, results):
        if isinstance(result, Exception):
            closed_ports.append(port)
        elif result:
            open_ports.append(port)
        else:
            closed_ports.append(port)
    
    return {
        "host": host,
        "open_ports": sorted(open_ports),
        "closed_ports": sorted(closed_ports),
        "total_scanned": len(ports),
        "open_count": len(open_ports)
    }


# ============================================================================
# HTTP/HTTPS AVAILABILITY CHECKING
# ============================================================================

async def check_http_async(target: str, 
                          check_https: bool = True,
                          follow_redirects: bool = True) -> Dict[str, Any]:
    """
    Check HTTP/HTTPS availability for a target (async version).
    
    This function attempts to connect to a target via HTTP and optionally HTTPS,
    recording status codes, response times, and headers.
    
    Args:
        target: URL, domain, or IP to check
        check_https: Whether to also attempt HTTPS connection
        follow_redirects: Whether to follow HTTP redirects
    
    Returns:
        Dictionary with HTTP/HTTPS check results.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    # Ensure target has a scheme
    if not target.startswith(('http://', 'https://')):
        target = f"http://{target}"
    
    results = {
        "target": target,
        "http_status": None,
        "https_status": None,
        "http_time": None,
        "https_time": None,
        "final_url": None,
        "server_header": None,
        "title": None,
        "cdn_provider": None,
        "headers": {}
    }
    
    async with httpx.AsyncClient(
        follow_redirects=follow_redirects,
        timeout=timeout,
        verify=False  # Don't verify SSL for reconnaissance
    ) as client:
        
        # Try HTTP
        try:
            start = time.time()
            response = await client.get(target)
            results["http_status"] = response.status_code
            results["http_time"] = time.time() - start
            results["final_url"] = str(response.url)
            results["headers"] = dict(response.headers)
            results["server_header"] = response.headers.get("server", "Unknown")
            
            # Try to extract page title
            if "text/html" in response.headers.get("content-type", ""):
                content = response.text[:10000]  # First 10KB only
                if "<title>" in content.lower():
                    start_idx = content.lower().find("<title>") + 7
                    end_idx = content.lower().find("</title>")
                    if end_idx > start_idx:
                        results["title"] = content[start_idx:end_idx].strip()
            
            # Detect CDN from headers
            results["cdn_provider"] = cdn_db.detect_from_headers(results["headers"])
            
        except Exception as e:
            results["http_error"] = str(e)
        
        # Try HTTPS if requested
        if check_https:
            https_target = target.replace("http://", "https://")
            try:
                start = time.time()
                response = await client.get(https_target)
                results["https_status"] = response.status_code
                results["https_time"] = time.time() - start
                
                # Update headers if HTTPS worked and HTTP didn't
                if not results["http_status"]:
                    results["headers"] = dict(response.headers)
                    results["server_header"] = response.headers.get("server", "Unknown")
                    results["cdn_provider"] = cdn_db.detect_from_headers(results["headers"])
                
            except Exception as e:
                results["https_error"] = str(e)
    
    return results


def check_http_sync(target: str,
                   check_https: bool = True,
                   follow_redirects: bool = True) -> Dict[str, Any]:
    """
    Synchronous wrapper for HTTP checking.
    
    This allows the HTTP checker to work with the threading engine.
    
    Args:
        target: URL, domain, or IP to check
        check_https: Whether to also attempt HTTPS
        follow_redirects: Whether to follow redirects
    
    Returns:
        Dictionary with HTTP/HTTPS check results.
    """
    # Use httpx synchronous client
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    if not target.startswith(('http://', 'https://')):
        target = f"http://{target}"
    
    results = {
        "target": target,
        "http_status": None,
        "https_status": None,
        "http_time": None,
        "https_time": None,
        "final_url": None,
        "server_header": None,
        "cdn_provider": None,
        "headers": {}
    }
    
    with httpx.Client(
        follow_redirects=follow_redirects,
        timeout=timeout,
        verify=False
    ) as client:
        
        # Try HTTP
        try:
            start = time.time()
            response = client.get(target)
            results["http_status"] = response.status_code
            results["http_time"] = time.time() - start
            results["final_url"] = str(response.url)
            results["headers"] = dict(response.headers)
            results["server_header"] = response.headers.get("server", "Unknown")
            results["cdn_provider"] = cdn_db.detect_from_headers(results["headers"])
            
        except Exception as e:
            results["http_error"] = str(e)
        
        # Try HTTPS
        if check_https:
            https_target = target.replace("http://", "https://")
            try:
                start = time.time()
                response = client.get(https_target)
                results["https_status"] = response.status_code
                results["https_time"] = time.time() - start
                
            except Exception as e:
                results["https_error"] = str(e)
    
    return results


# ============================================================================
# DNS RESOLUTION AND INFORMATION
# ============================================================================

async def resolve_dns_async(hostname: str) -> Dict[str, Any]:
    """
    Perform DNS resolution and gather DNS information (async version).
    
    Args:
        hostname: Hostname to resolve
    
    Returns:
        Dictionary with DNS resolution results.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    results = {
        "hostname": hostname,
        "ip_address": None,
        "has_ipv6": False,
        "cname": None,
        "cdn_provider": None,
        "resolution_time": None
    }
    
    start = time.time()
    
    try:
        # Get address info (this is still somewhat blocking in asyncio)
        loop = asyncio.get_event_loop()
        addrinfo = await loop.getaddrinfo(hostname, None, family=socket.AF_INET)
        
        if addrinfo:
            results["ip_address"] = addrinfo[0][4][0]
        
        results["resolution_time"] = time.time() - start
        
        # Try to get CNAME (this requires socket getfqdn which is sync)
        try:
            fqdn = socket.getfqdn(hostname)
            if fqdn != hostname:
                results["cname"] = fqdn
                # Detect CDN from CNAME
                results["cdn_provider"] = cdn_db.detect_from_cname(fqdn)
        except Exception:
            pass
        
        # Check for IPv6
        try:
            ipv6_info = await loop.getaddrinfo(
                hostname, None, family=socket.AF_INET6
            )
            results["has_ipv6"] = bool(ipv6_info)
        except Exception:
            results["has_ipv6"] = False
        
    except Exception as e:
        results["error"] = str(e)
    
    return results


def resolve_dns_sync(hostname: str) -> Dict[str, Any]:
    """
    Synchronous DNS resolution.
    
    Args:
        hostname: Hostname to resolve
    
    Returns:
        Dictionary with DNS resolution results.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    results = {
        "hostname": hostname,
        "ip_address": None,
        "has_ipv6": False,
        "cname": None,
        "cdn_provider": None,
        "resolution_time": None
    }
    
    start = time.time()
    
    try:
        # Basic resolution
        results["ip_address"] = socket.gethostbyname(hostname)
        results["resolution_time"] = time.time() - start
        
        # Try to get CNAME
        try:
            fqdn = socket.getfqdn(hostname)
            if fqdn != hostname:
                results["cname"] = fqdn
                results["cdn_provider"] = cdn_db.detect_from_cname(fqdn)
        except Exception:
            pass
        
        # Check for IPv6
        try:
            socket.getaddrinfo(hostname, None, family=socket.AF_INET6)
            results["has_ipv6"] = True
        except Exception:
            results["has_ipv6"] = False
        
    except Exception as e:
        results["error"] = str(e)
    
    return results


# ============================================================================
# SSL CERTIFICATE INFORMATION
# ============================================================================

def get_ssl_info_sync(hostname: str, port: int = 443) -> Dict[str, Any]:
    """
    Retrieve SSL certificate information for a host.
    
    This function connects to a host's SSL/TLS port and retrieves certificate
    details. Useful for security auditing and identifying hosts.
    
    Args:
        hostname: Hostname to check
        port: SSL/TLS port (usually 443)
    
    Returns:
        Dictionary with SSL certificate information.
    """
    profile = config.get_profile()
    timeout = profile.connection_timeout
    
    results = {
        "hostname": hostname,
        "port": port,
        "has_ssl": False,
        "issuer": None,
        "subject": None,
        "valid_from": None,
        "valid_until": None,
        "version": None,
        "expired": None
    }
    
    try:
        # Create SSL context
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE  # Don't verify for reconnaissance
        
        # Connect and get certificate
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                
                if cert:
                    results["has_ssl"] = True
                    results["version"] = ssock.version()
                    
                    # Extract certificate details
                    if "issuer" in cert:
                        issuer = dict(x[0] for x in cert["issuer"])
                        results["issuer"] = issuer.get("organizationName", "Unknown")
                    
                    if "subject" in cert:
                        subject = dict(x[0] for x in cert["subject"])
                        results["subject"] = subject.get("commonName", "Unknown")
                    
                    if "notBefore" in cert:
                        results["valid_from"] = cert["notBefore"]
                    
                    if "notAfter" in cert:
                        results["valid_until"] = cert["notAfter"]
                        
                        # Check if expired (basic check)
                        from datetime import datetime
                        try:
                            expiry = datetime.strptime(
                                cert["notAfter"], "%b %d %H:%M:%S %Y %Z"
                            )
                            results["expired"] = expiry < datetime.now()
                        except Exception:
                            pass
    
    except Exception as e:
        results["error"] = str(e)
    
    return results


async def get_ssl_info_async(hostname: str, port: int = 443) -> Dict[str, Any]:
    """
    Async version of SSL certificate retrieval.
    
    Note: SSL operations are inherently blocking, so this function
    runs the synchronous version in an executor to avoid blocking
    the event loop.
    
    Args:
        hostname: Hostname to check
        port: SSL/TLS port
    
    Returns:
        Dictionary with SSL certificate information.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, get_ssl_info_sync, hostname, port)


# ============================================================================
# COMPREHENSIVE HOST SCAN
# ============================================================================

async def scan_host_comprehensive_async(
    hostname: str,
    ports: Optional[List[int]] = None,
    check_http: bool = True,
    check_ssl: bool = True
) -> Dict[str, Any]:
    """
    Perform a comprehensive scan of a single host including multiple checks.
    
    This is the "do everything" function that combines DNS, port scanning,
    HTTP checking, and SSL analysis into one comprehensive result.
    
    Args:
        hostname: Target hostname or IP
        ports: List of ports to scan (default: common ports)
        check_http: Whether to perform HTTP/HTTPS checks
        check_ssl: Whether to retrieve SSL certificate info
    
    Returns:
        Dictionary with all scan results combined.
    """
    if ports is None:
        # Default common ports
        ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 5432, 8080, 8443]
    
    results = {
        "hostname": hostname,
        "scan_timestamp": time.time()
    }
    
    # Perform all checks concurrently
    tasks = []
    
    # DNS resolution
    tasks.append(resolve_dns_async(hostname))
    
    # Port scanning
    tasks.append(scan_ports_on_host_async(hostname, ports))
    
    # HTTP checking if requested
    if check_http:
        tasks.append(check_http_async(hostname))
    
    # SSL checking if requested and port 443 is in the list
    if check_ssl and 443 in ports:
        tasks.append(get_ssl_info_async(hostname))
    
    # Execute all tasks
    task_results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Combine results
    results["dns"] = task_results[0] if not isinstance(task_results[0], Exception) else {"error": str(task_results[0])}
    results["ports"] = task_results[1] if not isinstance(task_results[1], Exception) else {"error": str(task_results[1])}
    
    if check_http:
        results["http"] = task_results[2] if not isinstance(task_results[2], Exception) else {"error": str(task_results[2])}
    
    if check_ssl and 443 in ports:
        idx = 3 if check_http else 2
        results["ssl"] = task_results[idx] if not isinstance(task_results[idx], Exception) else {"error": str(task_results[idx])}
    
    return results


def scan_host_comprehensive_sync(
    hostname: str,
    ports: Optional[List[int]] = None,
    check_http: bool = True,
    check_ssl: bool = True
) -> Dict[str, Any]:
    """
    Synchronous version of comprehensive host scan.
    
    Args:
        hostname: Target hostname or IP
        ports: List of ports to scan
        check_http: Whether to perform HTTP checks
        check_ssl: Whether to retrieve SSL info
    
    Returns:
        Dictionary with all scan results combined.
    """
    if ports is None:
        ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 5432, 8080, 8443]
    
    results = {
        "hostname": hostname,
        "scan_timestamp": time.time()
    }
    
    # Perform checks sequentially (threading engine will parallelize across hosts)
    results["dns"] = resolve_dns_sync(hostname)
    results["ports"] = scan_ports_on_host(hostname, ports)
    
    if check_http:
        results["http"] = check_http_sync(hostname)
    
    if check_ssl and 443 in ports:
        results["ssl"] = get_ssl_info_sync(hostname)
    
    return results