"""
Dual Concurrency Engine System

This module implements both asyncio-based and threading-based execution engines.
Users can select the appropriate engine for their workload:
- Asyncio: Optimal for I/O-bound tasks (HTTP requests, DNS lookups)
- Threading: Better for CPU-bound tasks (SSL parsing, data processing)

The engines share a common interface, making it easy to switch between them
without changing scanner code.
"""

import asyncio
import httpx
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, List, Any, Optional, Dict, Tuple
from dataclasses import dataclass
import time

from config import config
from utils import (
    get_available_memory_mb,
    calculate_optimal_workers,
    print_warning,
    print_error
)


@dataclass
class ScanResult:
    """
    Standard result format returned by all scanning operations.
    
    This unified format makes it easy to process results regardless of
    which engine or scanner was used.
    """
    target: str
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None
    scan_time: float = 0.0
    timestamp: float = 0.0


class AsyncioEngine:
    """
    Asyncio-based execution engine for I/O-bound scanning tasks.
    
    This engine uses Python's asyncio event loop to handle thousands of
    concurrent network operations efficiently. It's the recommended default
    for most scanning tasks.
    
    Key advantages:
    - Very low memory overhead (no thread stack allocation)
    - Scales to thousands of concurrent operations
    - Excellent for network I/O where most time is spent waiting
    
    Limitations:
    - Single-threaded, so CPU-intensive operations block the event loop
    - Requires async-aware libraries (we use httpx instead of requests)
    """
    
    def __init__(self, max_workers: Optional[int] = None):
        """
        Initialize the asyncio engine.
        
        Args:
            max_workers: Maximum concurrent operations. If None, determined
                        automatically based on system resources.
        """
        profile = config.get_profile()
        
        if max_workers is None:
            # Calculate optimal workers based on available memory
            max_workers = calculate_optimal_workers(profile.max_workers)
        
        self.max_workers = max_workers
        self.semaphore: Optional[asyncio.Semaphore] = None
        
    async def _create_semaphore(self):
        """Create semaphore for limiting concurrency."""
        if self.semaphore is None:
            self.semaphore = asyncio.Semaphore(self.max_workers)
    
    async def _execute_task(self, 
                           task_func: Callable,
                           target: Any,
                           **kwargs) -> ScanResult:
        """
        Execute a single task with semaphore-based rate limiting.
        
        Args:
            task_func: Async function to execute
            target: Target to scan (domain, IP, etc.)
            **kwargs: Additional arguments for task_func
        
        Returns:
            ScanResult object with execution results.
        """
        async with self.semaphore:
            start_time = time.time()
            
            try:
                # Execute the actual scanning function
                result_data = await task_func(target, **kwargs)
                scan_time = time.time() - start_time
                
                return ScanResult(
                    target=str(target),
                    success=True,
                    data=result_data,
                    scan_time=scan_time,
                    timestamp=time.time()
                )
                
            except Exception as e:
                scan_time = time.time() - start_time
                return ScanResult(
                    target=str(target),
                    success=False,
                    data={},
                    error=str(e),
                    scan_time=scan_time,
                    timestamp=time.time()
                )
    
    async def execute_batch(self,
                           task_func: Callable,
                           targets: List[Any],
                           progress_callback: Optional[Callable] = None,
                           **kwargs) -> List[ScanResult]:
        """
        Execute a batch of tasks concurrently using asyncio.
        
        Args:
            task_func: Async function to execute for each target
            targets: List of targets to process
            progress_callback: Optional callback function called after each completion
            **kwargs: Additional arguments passed to task_func
        
        Returns:
            List of ScanResult objects.
        """
        await self._create_semaphore()
        
        # Create tasks for all targets
        tasks = [
            self._execute_task(task_func, target, **kwargs)
            for target in targets
        ]
        
        results = []
        completed = 0
        
        # Process tasks as they complete
        for coro in asyncio.as_completed(tasks):
            result = await coro
            results.append(result)
            completed += 1
            
            # Call progress callback if provided
            if progress_callback:
                try:
                    progress_callback(completed, len(targets), result)
                except Exception as e:
                    print_error(f"Progress callback error: {e}")
        
        return results
    
    def run(self,
            task_func: Callable,
            targets: List[Any],
            progress_callback: Optional[Callable] = None,
            **kwargs) -> List[ScanResult]:
        """
        Synchronous wrapper for execute_batch that manages the event loop.
        
        This allows the asyncio engine to be used with the same interface
        as the threading engine.
        
        Args:
            task_func: Async function to execute
            targets: List of targets
            progress_callback: Optional progress callback
            **kwargs: Additional arguments for task_func
        
        Returns:
            List of ScanResult objects.
        """
        # Get or create event loop
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Run the batch
        return loop.run_until_complete(
            self.execute_batch(task_func, targets, progress_callback, **kwargs)
        )


class ThreadingEngine:
    """
    Threading-based execution engine for CPU-bound scanning tasks.
    
    This engine uses a thread pool to execute tasks in parallel across
    multiple CPU cores. It's more appropriate when tasks involve significant
    CPU work rather than just waiting for I/O.
    
    Key advantages:
    - True parallelism across CPU cores
    - No need to rewrite code to be async-aware
    - Better for CPU-intensive operations
    
    Limitations:
    - Higher memory overhead (each thread has its own stack)
    - Limited scalability (typically max 100-200 threads)
    - More context switching overhead
    """
    
    def __init__(self, max_workers: Optional[int] = None):
        """
        Initialize the threading engine.
        
        Args:
            max_workers: Maximum threads. If None, determined automatically
                        based on system resources.
        """
        profile = config.get_profile()
        
        if max_workers is None:
            # For threading, be more conservative due to memory overhead
            optimal = calculate_optimal_workers(profile.max_workers)
            # Cap threading workers lower than asyncio would be
            max_workers = min(optimal, 50)  # Hard cap at 50 for mobile
        
        self.max_workers = max_workers
    
    def _execute_task(self,
                     task_func: Callable,
                     target: Any,
                     **kwargs) -> ScanResult:
        """
        Execute a single task in a thread.
        
        Args:
            task_func: Function to execute (must be sync, not async)
            target: Target to scan
            **kwargs: Additional arguments for task_func
        
        Returns:
            ScanResult object with execution results.
        """
        start_time = time.time()
        
        try:
            # Execute the scanning function
            result_data = task_func(target, **kwargs)
            scan_time = time.time() - start_time
            
            return ScanResult(
                target=str(target),
                success=True,
                data=result_data,
                scan_time=scan_time,
                timestamp=time.time()
            )
            
        except Exception as e:
            scan_time = time.time() - start_time
            return ScanResult(
                target=str(target),
                success=False,
                data={},
                error=str(e),
                scan_time=scan_time,
                timestamp=time.time()
            )
    
    def run(self,
            task_func: Callable,
            targets: List[Any],
            progress_callback: Optional[Callable] = None,
            **kwargs) -> List[ScanResult]:
        """
        Execute a batch of tasks using thread pool.
        
        Args:
            task_func: Synchronous function to execute
            targets: List of targets
            progress_callback: Optional progress callback
            **kwargs: Additional arguments for task_func
        
        Returns:
            List of ScanResult objects.
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_target = {
                executor.submit(self._execute_task, task_func, target, **kwargs): target
                for target in targets
            }
            
            completed = 0
            
            # Process completed tasks
            for future in as_completed(future_to_target):
                result = future.result()
                results.append(result)
                completed += 1
                
                # Call progress callback if provided
                if progress_callback:
                    try:
                        progress_callback(completed, len(targets), result)
                    except Exception as e:
                        print_error(f"Progress callback error: {e}")
        
        return results


class EngineFactory:
    """
    Factory for creating appropriate execution engines.
    
    This provides a unified interface for getting either engine type,
    making it easy to switch between them based on user preference
    or task requirements.
    """
    
    @staticmethod
    def create(engine_type: Optional[str] = None,
               max_workers: Optional[int] = None):
        """
        Create an execution engine.
        
        Args:
            engine_type: Either "asyncio" or "threading". If None, uses
                        the engine configured in global config.
            max_workers: Optional override for worker count.
        
        Returns:
            Either AsyncioEngine or ThreadingEngine instance.
        
        Raises:
            ValueError: If engine_type is invalid.
        """
        engine_type = engine_type or config.engine_mode
        
        if engine_type == "asyncio":
            return AsyncioEngine(max_workers)
        elif engine_type == "threading":
            return ThreadingEngine(max_workers)
        else:
            raise ValueError(f"Unknown engine type: {engine_type}. "
                           f"Use 'asyncio' or 'threading'.")
    
    @staticmethod
    def get_recommended_engine(io_bound: bool = True) -> str:
        """
        Get recommended engine type for a given workload.
        
        Args:
            io_bound: True if task is I/O-bound, False if CPU-bound.
        
        Returns:
            Recommended engine type as string.
        """
        if io_bound:
            return "asyncio"
        else:
            return "threading"


# Helper function for easy engine creation
def create_engine(engine_type: Optional[str] = None,
                 max_workers: Optional[int] = None):
    """
    Convenience function for creating an execution engine.
    
    Args:
        engine_type: "asyncio" or "threading"
        max_workers: Optional worker count override
    
    Returns:
        Engine instance ready to use.
    """
    return EngineFactory.create(engine_type, max_workers)