"""
CDN Provider Detection Database

This module contains patterns and signatures for detecting major CDN providers.
Detection is based on CNAME records, IP ranges, and HTTP headers commonly used
by content delivery networks.

The database is optimized for mobile scanning - we check the most common providers
first to minimize DNS lookups and network requests on constrained connections.
"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass


@dataclass
class CDNProvider:
    """
    Represents a CDN provider with its detection signatures.
    
    Attributes:
        name: Human-readable provider name
        cname_patterns: List of CNAME patterns that indicate this CDN
        ip_ranges: List of IP CIDR ranges (not used in Phase 1 for simplicity)
        header_signatures: HTTP headers that indicate this CDN
    """
    name: str
    cname_patterns: List[str]
    ip_ranges: List[str]
    header_signatures: Dict[str, List[str]]


class CDNDatabase:
    """
    Database of CDN providers and their detection patterns.
    
    This class provides methods to identify which CDN (if any) is serving
    a particular domain based on DNS records and HTTP headers.
    """
    
    def __init__(self):
        """Initialize the CDN database with known providers."""
        self.providers = self._build_provider_database()
    
    def _build_provider_database(self) -> Dict[str, CDNProvider]:
        """
        Build the comprehensive CDN provider database.
        
        Returns:
            Dictionary mapping provider names to CDNProvider objects.
        """
        return {
            "cloudflare": CDNProvider(
                name="Cloudflare",
                cname_patterns=[
                    "cloudflare.com",
                    "cloudflare.net",
                    "cloudflaressl.com",
                    "cdn.cloudflare.net"
                ],
                ip_ranges=[],  # Not implemented in Phase 1
                header_signatures={
                    "server": ["cloudflare", "cloudflare-nginx"],
                    "cf-ray": [],  # Any value indicates Cloudflare
                    "cf-cache-status": ["HIT", "MISS", "EXPIRED", "BYPASS"]
                }
            ),
            
            "cloudfront": CDNProvider(
                name="Amazon CloudFront",
                cname_patterns=[
                    "cloudfront.net",
                    "cloudfront.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["CloudFront"],
                    "x-amz-cf-id": [],
                    "x-amz-cf-pop": [],
                    "x-cache": ["Hit from cloudfront", "Miss from cloudfront"]
                }
            ),
            
            "fastly": CDNProvider(
                name="Fastly",
                cname_patterns=[
                    "fastly.net",
                    "fastlylb.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "x-served-by": ["cache-"],
                    "x-cache": ["HIT", "MISS"],
                    "x-fastly-request-id": []
                }
            ),
            
            "akamai": CDNProvider(
                name="Akamai",
                cname_patterns=[
                    "akamai.net",
                    "akamaiedge.net",
                    "akamaitechnologies.com",
                    "edgesuite.net",
                    "edgekey.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["AkamaiGHost"],
                    "x-akamai-request-id": [],
                    "x-cache-key": []
                }
            ),
            
            "maxcdn": CDNProvider(
                name="MaxCDN/StackPath",
                cname_patterns=[
                    "maxcdn.com",
                    "netdna-cdn.com",
                    "stackpathcdn.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["NetDNA"],
                    "x-hw": []
                }
            ),
            
            "cloudinary": CDNProvider(
                name="Cloudinary",
                cname_patterns=[
                    "cloudinary.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "x-cld-request-id": []
                }
            ),
            
            "azure": CDNProvider(
                name="Azure CDN",
                cname_patterns=[
                    "azureedge.net",
                    "azure.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "x-azure-ref": [],
                    "x-cache": ["TCP_HIT", "TCP_MISS"]
                }
            ),
            
            "google": CDNProvider(
                name="Google Cloud CDN",
                cname_patterns=[
                    "googleusercontent.com",
                    "googlesyndication.com",
                    "gstatic.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["gws", "sffe"],
                    "x-goog-generation": [],
                    "x-guploader-uploadid": []
                }
            ),
            
            "bunnycdn": CDNProvider(
                name="BunnyCDN",
                cname_patterns=[
                    "b-cdn.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["BunnyCDN"],
                    "cdn-pullzone": []
                }
            ),
            
            "keycdn": CDNProvider(
                name="KeyCDN",
                cname_patterns=[
                    "kxcdn.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["keycdn-engine"]
                }
            ),
            
            "cachefly": CDNProvider(
                name="CacheFly",
                cname_patterns=[
                    "cachefly.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["CacheFly"]
                }
            ),
            
            "cdn77": CDNProvider(
                name="CDN77",
                cname_patterns=[
                    "cdn77.org",
                    "cdn77.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["CDN77"]
                }
            ),
            
            "jsdelivr": CDNProvider(
                name="jsDelivr",
                cname_patterns=[
                    "jsdelivr.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "x-jsd-version": [],
                    "x-served-by": ["jsdelivr"]
                }
            ),
            
            "netlify": CDNProvider(
                name="Netlify",
                cname_patterns=[
                    "netlify.com",
                    "netlify.app"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["Netlify"],
                    "x-nf-request-id": []
                }
            ),
            
            "vercel": CDNProvider(
                name="Vercel",
                cname_patterns=[
                    "vercel.app",
                    "vercel-dns.com"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["Vercel"],
                    "x-vercel-cache": ["HIT", "MISS"],
                    "x-vercel-id": []
                }
            ),
            
            "section": CDNProvider(
                name="Section.io",
                cname_patterns=[
                    "section.io"
                ],
                ip_ranges=[],
                header_signatures={
                    "section-io-id": []
                }
            ),
            
            "incapsula": CDNProvider(
                name="Incapsula/Imperva",
                cname_patterns=[
                    "incapdns.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "x-iinfo": [],
                    "x-cdn": ["Incapsula"]
                }
            ),
            
            "sucuri": CDNProvider(
                name="Sucuri",
                cname_patterns=[
                    "sucuri.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["Sucuri/Cloudproxy"],
                    "x-sucuri-id": []
                }
            ),
            
            "quantil": CDNProvider(
                name="Quantil/ChinaCache",
                cname_patterns=[
                    "ccgslb.com",
                    "ccgslb.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["ChinaCache"]
                }
            ),
            
            "limelight": CDNProvider(
                name="Limelight Networks",
                cname_patterns=[
                    "limelight.net",
                    "llnwd.net"
                ],
                ip_ranges=[],
                header_signatures={
                    "server": ["Limelight"]
                }
            ),
        }
    
    def detect_from_cname(self, cname: str) -> Optional[str]:
        """
        Detect CDN provider from a CNAME record.
        
        This is typically the most reliable detection method as CDN providers
        use distinctive CNAME patterns.
        
        Args:
            cname: The CNAME record to analyze (e.g., "example.cloudfront.net")
        
        Returns:
            Provider name if detected, None otherwise.
        """
        if not cname:
            return None
        
        cname_lower = cname.lower()
        
        # Check against all provider patterns
        for provider_id, provider in self.providers.items():
            for pattern in provider.cname_patterns:
                if pattern.lower() in cname_lower:
                    return provider.name
        
        return None
    
    def detect_from_headers(self, headers: Dict[str, str]) -> Optional[str]:
        """
        Detect CDN provider from HTTP response headers.
        
        Some CDNs can be identified by their distinctive headers even without
        checking CNAME records.
        
        Args:
            headers: Dictionary of HTTP response headers (case-insensitive keys)
        
        Returns:
            Provider name if detected, None otherwise.
        """
        if not headers:
            return None
        
        # Normalize header keys to lowercase for case-insensitive matching
        headers_lower = {k.lower(): v for k, v in headers.items()}
        
        # Check against all provider signatures
        for provider_id, provider in self.providers.items():
            for header_name, expected_values in provider.header_signatures.items():
                header_name_lower = header_name.lower()
                
                if header_name_lower in headers_lower:
                    header_value = headers_lower[header_name_lower]
                    
                    # If no specific values required, presence of header is enough
                    if not expected_values:
                        return provider.name
                    
                    # Check if any expected value matches
                    for expected in expected_values:
                        if expected.lower() in header_value.lower():
                            return provider.name
        
        return None
    
    def detect(self, cname: Optional[str] = None, 
               headers: Optional[Dict[str, str]] = None) -> Optional[str]:
        """
        Detect CDN provider using available information.
        
        Tries CNAME detection first (more reliable), then falls back to
        header-based detection if needed.
        
        Args:
            cname: CNAME record if available
            headers: HTTP headers if available
        
        Returns:
            Provider name if detected, None otherwise.
        """
        # Try CNAME detection first (most reliable)
        if cname:
            provider = self.detect_from_cname(cname)
            if provider:
                return provider
        
        # Fall back to header detection
        if headers:
            provider = self.detect_from_headers(headers)
            if provider:
                return provider
        
        return None
    
    def get_provider_list(self) -> List[str]:
        """
        Get list of all known CDN providers.
        
        Returns:
            List of provider names.
        """
        return [provider.name for provider in self.providers.values()]
    
    def get_provider_count(self) -> int:
        """
        Get count of known CDN providers in database.
        
        Returns:
            Number of providers.
        """
        return len(self.providers)


# Global CDN database instance
cdn_db = CDNDatabase()