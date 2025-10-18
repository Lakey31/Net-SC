"""
Network Scanner Configuration Module

This module defines all configuration parameters for the mobile-optimized network scanner.
It provides sensible defaults tuned for Android Termux environments while allowing
user customization through a JSON configuration file.

Design Philosophy:
- Conservative defaults that work on low-end devices (2GB RAM)
- All timeouts and limits are tunable for different network conditions
- Configuration can be overridden at runtime without editing files
"""

import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional, Dict, Any


@dataclass
class ScanProfile:
    """
    Defines performance profiles for different scanning scenarios.
    
    Each profile balances speed, resource usage, and battery consumption differently.
    Users select a profile based on their device capabilities and network conditions.
    """
    name: str
    max_workers: int  # Maximum concurrent operations
    connection_timeout: float  # Seconds to wait for connection
    read_timeout: float  # Seconds to wait for response
    retry_attempts: int  # Number of retries on failure
    description: str


@dataclass
class NetworkConfig:
    """
    Network-related configuration parameters.
    
    These settings control how the scanner interacts with networks, including
    timeout values, retry behavior, and bandwidth optimization.
    """
    connection_timeout: float = 5.0  # Conservative timeout for mobile networks
    read_timeout: float = 10.0  # Generous read timeout for slow servers
    retry_attempts: int = 3  # Balance between resilience and speed
    retry_delay: float = 1.0  # Initial delay between retries (exponential backoff)
    max_retry_delay: float = 10.0  # Cap on exponential backoff
    dns_timeout: float = 5.0  # DNS resolution timeout
    enable_compression: bool = True  # Use gzip compression to save bandwidth
    user_agent: str = "NetworkScanner/1.0 (Mobile)"  # Identify as mobile tool


@dataclass
class MemoryConfig:
    """
    Memory management configuration for mobile environments.
    
    These settings help the scanner adapt to available resources and prevent
    out-of-memory crashes on resource-constrained devices.
    """
    max_memory_mb: int = 150  # Maximum memory usage during active scanning
    idle_memory_mb: int = 50  # Target memory usage when idle
    enable_adaptive_threading: bool = True  # Adjust workers based on available RAM
    memory_check_interval: int = 100  # Check memory every N operations
    low_memory_threshold_mb: int = 100  # Reduce concurrency below this threshold


@dataclass
class BatteryConfig:
    """
    Battery-aware configuration for mobile devices.
    
    Helps prevent excessive battery drain during long scans by adjusting
    behavior based on battery level and charging status.
    """
    min_battery_percent: int = 20  # Warn if battery below this level
    enable_battery_checks: bool = True  # Monitor battery during scans
    auto_reduce_on_low_battery: bool = True  # Reduce concurrency when battery low
    battery_check_interval: int = 300  # Check battery every 5 minutes (seconds)


@dataclass
class OutputConfig:
    """
    Configuration for result output and storage.
    
    Controls where results are saved, what formats to use, and how to
    manage disk space on storage-constrained mobile devices.
    """
    results_directory: str = "scan_results"  # Directory for saving results
    save_json: bool = True  # Save results in JSON format
    save_csv: bool = True  # Save results in CSV format
    save_txt: bool = True  # Save human-readable text format
    compress_results: bool = True  # Compress result files to save space
    max_result_age_days: int = 30  # Auto-delete results older than this
    enable_auto_cleanup: bool = False  # Actually delete old results (disabled by default)


class Config:
    """
    Main configuration class that aggregates all configuration sections.
    
    This class provides the interface for loading, saving, and accessing
    configuration throughout the application. It implements sensible defaults
    and handles configuration file I/O.
    """
    
    # Predefined scan profiles optimized for different scenarios
    PROFILES = {
        "light": ScanProfile(
            name="Light",
            max_workers=5,
            connection_timeout=10.0,
            read_timeout=15.0,
            retry_attempts=2,
            description="Minimal resource usage, ideal for cellular data and low-end devices"
        ),
        "standard": ScanProfile(
            name="Standard",
            max_workers=15,
            connection_timeout=5.0,
            read_timeout=10.0,
            retry_attempts=3,
            description="Balanced performance and resource usage for typical WiFi scanning"
        ),
        "deep": ScanProfile(
            name="Deep",
            max_workers=30,
            connection_timeout=3.0,
            read_timeout=8.0,
            retry_attempts=4,
            description="Maximum thoroughness for high-end devices on stable networks"
        )
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration with defaults or load from file.
        
        Args:
            config_path: Path to JSON configuration file. If None, uses default location.
        """
        self.config_path = config_path or self._get_default_config_path()
        
        # Initialize with default values
        self.network = NetworkConfig()
        self.memory = MemoryConfig()
        self.battery = BatteryConfig()
        self.output = OutputConfig()
        
        # Current active profile (starts with standard)
        self.active_profile = "standard"
        
        # Engine selection (asyncio is recommended default)
        self.engine_mode = "asyncio"  # Options: "asyncio" or "threading"
        
        # Load custom configuration if file exists
        if os.path.exists(self.config_path):
            self.load()
    
    def _get_default_config_path(self) -> str:
        """
        Determine the default configuration file path.
        
        On Termux, we want to store configuration in a predictable location
        within the user's home directory.
        """
        home = Path.home()
        config_dir = home / ".config" / "network_scanner"
        config_dir.mkdir(parents=True, exist_ok=True)
        return str(config_dir / "config.json")
    
    def get_profile(self, profile_name: Optional[str] = None) -> ScanProfile:
        """
        Get a scan profile by name.
        
        Args:
            profile_name: Name of profile to retrieve. If None, returns active profile.
        
        Returns:
            ScanProfile object with appropriate settings.
        
        Raises:
            ValueError: If profile_name doesn't exist.
        """
        profile_name = profile_name or self.active_profile
        
        if profile_name not in self.PROFILES:
            raise ValueError(f"Unknown profile: {profile_name}. "
                           f"Available: {', '.join(self.PROFILES.keys())}")
        
        return self.PROFILES[profile_name]
    
    def set_profile(self, profile_name: str) -> None:
        """
        Set the active scan profile.
        
        Args:
            profile_name: Name of profile to activate.
        
        Raises:
            ValueError: If profile_name doesn't exist.
        """
        if profile_name not in self.PROFILES:
            raise ValueError(f"Unknown profile: {profile_name}")
        
        self.active_profile = profile_name
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary for serialization.
        
        Returns:
            Dictionary representation of all configuration settings.
        """
        return {
            "network": asdict(self.network),
            "memory": asdict(self.memory),
            "battery": asdict(self.battery),
            "output": asdict(self.output),
            "active_profile": self.active_profile,
            "engine_mode": self.engine_mode
        }
    
    def save(self, path: Optional[str] = None) -> None:
        """
        Save current configuration to JSON file.
        
        Args:
            path: Optional custom path. If None, uses default config path.
        """
        save_path = path or self.config_path
        
        with open(save_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    def load(self, path: Optional[str] = None) -> None:
        """
        Load configuration from JSON file.
        
        Args:
            path: Optional custom path. If None, uses default config path.
        """
        load_path = path or self.config_path
        
        if not os.path.exists(load_path):
            return  # No config file, use defaults
        
        try:
            with open(load_path, 'r') as f:
                data = json.load(f)
            
            # Update configuration objects from loaded data
            if "network" in data:
                self.network = NetworkConfig(**data["network"])
            
            if "memory" in data:
                self.memory = MemoryConfig(**data["memory"])
            
            if "battery" in data:
                self.battery = BatteryConfig(**data["battery"])
            
            if "output" in data:
                self.output = OutputConfig(**data["output"])
            
            if "active_profile" in data:
                self.active_profile = data["active_profile"]
            
            if "engine_mode" in data:
                self.engine_mode = data["engine_mode"]
                
        except Exception as e:
            # If config file is corrupted, fall back to defaults
            print(f"Warning: Could not load config from {load_path}: {e}")
            print("Using default configuration.")
    
    def __repr__(self) -> str:
        """String representation showing key configuration values."""
        profile = self.get_profile()
        return (f"Config(profile={self.active_profile}, "
                f"engine={self.engine_mode}, "
                f"workers={profile.max_workers})")


# Create a global configuration instance that can be imported throughout the application
# This provides a convenient way to access configuration without passing objects everywhere
config = Config()
