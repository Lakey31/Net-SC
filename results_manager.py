"""
Results Management System

This module handles saving, loading, and displaying scan results in multiple formats.
It's optimized for mobile storage constraints with compression and cleanup features.

Supported formats:
- JSON: For programmatic access and data exchange
- CSV: For spreadsheet analysis
- TXT: Human-readable plain text reports
"""

import json
import csv
import gzip
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from config import config
from utils import (
    ensure_directory,
    get_unique_filename,
    format_bytes,
    format_duration,
    print_success,
    print_error,
    print_info,
    Colors
)


@dataclass
class ScanMetadata:
    """
    Metadata about a scan operation.
    
    This information helps users understand context when reviewing
    historical scans.
    """
    scan_id: str
    scan_type: str
    start_time: float
    end_time: float
    duration: float
    total_targets: int
    successful: int
    failed: int
    engine_used: str
    profile_used: str
    config_snapshot: Dict[str, Any]


class ResultsManager:
    """
    Manages saving and loading scan results in various formats.
    
    This class handles all file I/O for scan results, including compression,
    format conversion, and result retrieval.
    """
    
    def __init__(self, results_dir: Optional[str] = None):
        """
        Initialize results manager.
        
        Args:
            results_dir: Directory for storing results. If None, uses config default.
        """
        self.results_dir = results_dir or config.output.results_directory
        ensure_directory(self.results_dir)
    
    def generate_scan_id(self) -> str:
        """
        Generate a unique scan identifier.
        
        Returns:
            Unique scan ID based on timestamp.
        """
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def save_results(self,
                    results: List[Dict[str, Any]],
                    metadata: ScanMetadata,
                    formats: Optional[List[str]] = None) -> Dict[str, str]:
        """
        Save scan results in specified formats.
        
        Args:
            results: List of scan result dictionaries
            metadata: Metadata about the scan
            formats: List of formats to save ("json", "csv", "txt").
                    If None, uses config settings.
        
        Returns:
            Dictionary mapping format names to file paths.
        """
        saved_files = {}
        
        # Determine which formats to save
        if formats is None:
            formats = []
            if config.output.save_json:
                formats.append("json")
            if config.output.save_csv:
                formats.append("csv")
            if config.output.save_txt:
                formats.append("txt")
        
        base_filename = f"scan_{metadata.scan_id}"
        
        # Save in each requested format
        for fmt in formats:
            try:
                if fmt == "json":
                    filepath = self._save_json(results, metadata, base_filename)
                    saved_files["json"] = filepath
                
                elif fmt == "csv":
                    filepath = self._save_csv(results, metadata, base_filename)
                    saved_files["csv"] = filepath
                
                elif fmt == "txt":
                    filepath = self._save_txt(results, metadata, base_filename)
                    saved_files["txt"] = filepath
                
            except Exception as e:
                print_error(f"Failed to save {fmt} format: {e}")
        
        return saved_files
    
    def _save_json(self,
                   results: List[Dict[str, Any]],
                   metadata: ScanMetadata,
                   base_filename: str) -> str:
        """
        Save results in JSON format.
        
        Args:
            results: Scan results
            metadata: Scan metadata
            base_filename: Base name for file
        
        Returns:
            Path to saved file.
        """
        filepath = os.path.join(self.results_dir, f"{base_filename}.json")
        
        output_data = {
            "metadata": asdict(metadata),
            "results": results
        }
        
        # Save with optional compression
        if config.output.compress_results:
            filepath += ".gz"
            with gzip.open(filepath, 'wt', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2)
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2)
        
        return filepath
    
    def _save_csv(self,
                  results: List[Dict[str, Any]],
                  metadata: ScanMetadata,
                  base_filename: str) -> str:
        """
        Save results in CSV format.
        
        CSV format flattens nested structures for spreadsheet compatibility.
        
        Args:
            results: Scan results
            metadata: Scan metadata
            base_filename: Base name for file
        
        Returns:
            Path to saved file.
        """
        filepath = os.path.join(self.results_dir, f"{base_filename}.csv")
        
        if not results:
            # Create empty CSV with headers only
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["scan_id", "target", "status", "message"])
            return filepath
        
        # Flatten nested dictionaries for CSV
        flattened_results = []
        for result in results:
            flat_result = self._flatten_dict(result)
            flat_result["scan_id"] = metadata.scan_id
            flattened_results.append(flat_result)
        
        # Get all unique keys across all results
        all_keys = set()
        for result in flattened_results:
            all_keys.update(result.keys())
        
        fieldnames = sorted(list(all_keys))
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flattened_results)
        
        # Optionally compress
        if config.output.compress_results:
            compressed_path = filepath + ".gz"
            with open(filepath, 'rb') as f_in:
                with gzip.open(compressed_path, 'wb') as f_out:
                    f_out.writelines(f_in)
            os.remove(filepath)  # Remove uncompressed version
            filepath = compressed_path
        
        return filepath
    
    def _save_txt(self,
                  results: List[Dict[str, Any]],
                  metadata: ScanMetadata,
                  base_filename: str) -> str:
        """
        Save results in human-readable text format.
        
        Args:
            results: Scan results
            metadata: Scan metadata
            base_filename: Base name for file
        
        Returns:
            Path to saved file.
        """
        filepath = os.path.join(self.results_dir, f"{base_filename}.txt")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # Write header
            f.write("=" * 80 + "\n")
            f.write(f"NETWORK SCAN RESULTS - {metadata.scan_type.upper()}\n")
            f.write("=" * 80 + "\n\n")
            
            # Write metadata
            f.write("SCAN INFORMATION:\n")
            f.write(f"  Scan ID: {metadata.scan_id}\n")
            f.write(f"  Started: {datetime.fromtimestamp(metadata.start_time).strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"  Duration: {format_duration(metadata.duration)}\n")
            f.write(f"  Engine: {metadata.engine_used}\n")
            f.write(f"  Profile: {metadata.profile_used}\n")
            f.write(f"  Total Targets: {metadata.total_targets}\n")
            f.write(f"  Successful: {metadata.successful}\n")
            f.write(f"  Failed: {metadata.failed}\n")
            f.write("\n" + "-" * 80 + "\n\n")
            
            # Write results
            f.write("SCAN RESULTS:\n\n")
            for idx, result in enumerate(results, 1):
                f.write(f"[{idx}] Target: {result.get('target', 'Unknown')}\n")
                f.write(f"    Status: {'✓ SUCCESS' if result.get('success', False) else '✗ FAILED'}\n")
                
                # Write data fields
                data = result.get('data', {})
                for key, value in data.items():
                    if isinstance(value, (dict, list)):
                        f.write(f"    {key}: {json.dumps(value, indent=2)}\n")
                    else:
                        f.write(f"    {key}: {value}\n")
                
                if result.get('error'):
                    f.write(f"    Error: {result['error']}\n")
                
                f.write("\n")
        
        # Optionally compress
        if config.output.compress_results:
            compressed_path = filepath + ".gz"
            with open(filepath, 'rb') as f_in:
                with gzip.open(compressed_path, 'wb') as f_out:
                    f_out.writelines(f_in)
            os.remove(filepath)
            filepath = compressed_path
        
        return filepath
    
    def _flatten_dict(self, d: Dict[str, Any], parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
        """
        Flatten a nested dictionary for CSV export.
        
        Args:
            d: Dictionary to flatten
            parent_key: Parent key for nested items
            sep: Separator for nested keys
        
        Returns:
            Flattened dictionary.
        """
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            elif isinstance(v, list):
                # Convert lists to comma-separated strings
                items.append((new_key, ', '.join(map(str, v))))
            else:
                items.append((new_key, v))
        return dict(items)
    
    def load_results(self, scan_id: str, format: str = "json") -> Optional[Dict[str, Any]]:
        """
        Load previously saved scan results.
        
        Args:
            scan_id: Scan ID to load
            format: Format to load ("json" only for now)
        
        Returns:
            Dictionary with metadata and results, or None if not found.
        """
        if format != "json":
            print_error(f"Loading {format} format not yet supported")
            return None
        
        # Try both compressed and uncompressed versions
        possible_files = [
            os.path.join(self.results_dir, f"scan_{scan_id}.json"),
            os.path.join(self.results_dir, f"scan_{scan_id}.json.gz")
        ]
        
        for filepath in possible_files:
            if os.path.exists(filepath):
                try:
                    if filepath.endswith('.gz'):
                        with gzip.open(filepath, 'rt', encoding='utf-8') as f:
                            return json.load(f)
                    else:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            return json.load(f)
                except Exception as e:
                    print_error(f"Failed to load results: {e}")
                    return None
        
        print_error(f"Results not found for scan ID: {scan_id}")
        return None
    
    def list_recent_scans(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        List recent scans with basic metadata.
        
        Args:
            limit: Maximum number of scans to return
        
        Returns:
            List of scan metadata dictionaries.
        """
        scan_files = []
        
        # Find all JSON result files
        for filename in os.listdir(self.results_dir):
            if filename.startswith("scan_") and filename.endswith((".json", ".json.gz")):
                filepath = os.path.join(self.results_dir, filename)
                scan_files.append((filepath, os.path.getmtime(filepath)))
        
        # Sort by modification time (newest first)
        scan_files.sort(key=lambda x: x[1], reverse=True)
        
        # Load metadata from most recent scans
        recent_scans = []
        for filepath, mtime in scan_files[:limit]:
            try:
                if filepath.endswith('.gz'):
                    with gzip.open(filepath, 'rt', encoding='utf-8') as f:
                        data = json.load(f)
                else:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                
                metadata = data.get('metadata', {})
                metadata['file_path'] = filepath
                metadata['file_size'] = os.path.getsize(filepath)
                recent_scans.append(metadata)
                
            except Exception:
                continue
        
        return recent_scans
    
    def display_scan_summary(self, metadata: ScanMetadata) -> None:
        """
        Display a formatted summary of scan metadata.
        
        Args:
            metadata: Scan metadata to display
        """
        print(f"\n{Colors.BRIGHT_CYAN}{Colors.BOLD}[SCAN SUMMARY]{Colors.RESET}")
        print(f"Duration: {format_duration(metadata.duration)} | "
              f"Targets: {metadata.total_targets} | "
              f"Success Rate: {(metadata.successful/metadata.total_targets*100):.1f}%")
        print()
        print(f"{Colors.BRIGHT_GREEN}✓ {metadata.successful} successful{Colors.RESET}")
        print(f"{Colors.BRIGHT_RED}✗ {metadata.failed} failed{Colors.RESET}")
        print()


# Global results manager instance
results_manager = ResultsManager()