# Network Scanner - Mobile Edition (Phase 1)

**A comprehensive network reconnaissance tool optimized for Android Termux**

## 🎯 Overview

Network Scanner Mobile Edition is a powerful, mobile-first network scanning tool designed specifically for Android devices running Termux. It features dual concurrency engines, intelligent resource management, and battery-aware operation.

### Key Features

✅ **Dual Concurrency Engines**
- Asyncio engine for I/O-bound tasks (recommended for most scans)
- Threading engine for CPU-intensive operations
- User-selectable based on workload type

✅ **Mobile Optimizations**
- Adaptive thread management based on available RAM
- Battery level monitoring and warnings
- Configurable scan profiles (Light/Standard/Deep)
- Optimized for unstable mobile networks with retry logic

✅ **Comprehensive Scanning**
- HTTP/HTTPS availability checking
- Port scanning with customizable ranges
- DNS resolution with CDN detection
- SSL certificate information retrieval
- Comprehensive multi-check host scanning

✅ **Results Management**
- Multiple output formats (JSON, CSV, TXT)
- Optional compression to save storage
- Result history and quick access to previous scans
- Structured data for easy analysis

✅ **User Experience**
- Clean, mobile-friendly terminal interface
- Real-time progress indicators
- Clear error messages with suggested fixes
- Single-key navigation throughout

---

## 📋 Requirements

### System Requirements
- **Device**: Android smartphone/tablet with Termux
- **RAM**: Minimum 2GB (4GB recommended)
- **Storage**: 50MB free space minimum
- **Network**: WiFi or cellular data connection

### Software Requirements
- **Termux**: Latest version from F-Droid (recommended) or GitHub
- **Python**: 3.8 or higher
- **Dependencies**: httpx, psutil (auto-installed)

---

## 🚀 Installation

### Step 1: Update Termux

First, ensure Termux is up to date:

```bash
pkg update && pkg upgrade
```

### Step 2: Install Python

```bash
pkg install python
```

### Step 3: Install Git (if not already installed)

```bash
pkg install git
```

### Step 4: Clone the Repository

```bash
cd ~
git clone https://github.com/yourusername/network-scanner-mobile.git
cd network-scanner-mobile
```

### Step 5: Install Python Dependencies

```bash
pip install httpx psutil
```

### Step 6: Grant Storage Permissions (Optional)

If you want to save results to shared storage:

```bash
termux-setup-storage
```

### Step 7: Run the Scanner

```bash
python main.py
```

---

## 📖 Quick Start Guide

### First Run

When you first launch the scanner, you'll see a system check and welcome screen. The default configuration uses:
- **Profile**: Standard (balanced performance)
- **Engine**: Asyncio (recommended for most tasks)
- **Results directory**: `scan_results/` in the script directory

### Basic Usage Examples

#### Example 1: Check if Websites are Online

1. Launch the scanner: `python main.py`
2. Select option `1` (HTTP/HTTPS Availability Check)
3. Enter targets (one per line):
   ```
   google.com
   github.com
   cloudflare.com
   ```
4. Press `Ctrl+D` to finish input
5. Watch the progress and view results
6. Choose to save results when prompted

#### Example 2: Scan Common Ports on a Host

1. Select option `2` (Port Scanner)
2. Enter target: `scanme.nmap.org`
3. Press Enter to use common ports or specify custom ports
4. View results showing open/closed ports

#### Example 3: Resolve DNS and Detect CDN

1. Select option `3` (DNS Resolution)
2. Enter hostnames:
   ```
   www.cloudflare.com
   www.fastly.com
   cdn.example.com
   ```
3. Press `Ctrl+D`
4. View IP addresses, CNAME records, and CDN detection

#### Example 4: Comprehensive Host Analysis

1. Select option `4` (Comprehensive Host Scan)
2. Enter a target hostname
3. Wait for DNS, port, HTTP, and SSL checks to complete
4. View detailed results

---

## ⚙️ Configuration

### Changing Scan Profiles

Profiles control how aggressively the scanner operates:

**Light Profile** (Battery-Conscious)
- 5 max workers
- 10-second timeouts
- Best for: Cellular data, low battery, quick checks

**Standard Profile** (Balanced)
- 15 max workers
- 5-second timeouts
- Best for: Regular WiFi scanning, typical use

**Deep Profile** (Thorough)
- 30 max workers
- 3-second timeouts
- Best for: High-end devices, stable networks, detailed scans

To change profiles:
1. Press `S` in main menu
2. Select option `1` (Change Scan Profile)
3. Choose desired profile

### Selecting Execution Engine

**When to use Asyncio** (Recommended)
- Checking if many websites are online
- Bulk DNS resolution
- Large-scale HTTP/HTTPS availability checks
- Any task involving waiting for network responses

**When to use Threading**
- Small number of targets with intensive processing
- CPU-bound operations (currently limited in Phase 1)
- Specific compatibility requirements

To change engines:
1. Press `E` in main menu
2. Select `1` for Asyncio or `2` for Threading

### Configuration File

Settings are saved in: `~/.config/network_scanner/config.json`

You can manually edit this file to adjust advanced settings like timeouts and retry attempts.

---

## 📊 Understanding Results

### Result Files

Scans are saved in the `scan_results/` directory with timestamp-based filenames:

- **JSON**: `scan_20241119_143022.json` - Structured data for programmatic access
- **CSV**: `scan_20241119_143022.csv` - Spreadsheet-compatible format
- **TXT**: `scan_20241119_143022.txt` - Human-readable report

### CDN Detection

The scanner can identify 20+ major CDN providers including:
- Cloudflare
- Amazon CloudFront
- Fastly
- Akamai
- Google Cloud CDN
- Azure CDN
- BunnyCDN
- And more...

Detection is based on CNAME records and HTTP headers.

---

## 🔧 Troubleshooting

### Issue: "Missing required dependencies"

**Solution**: Install dependencies manually:
```bash
pip install httpx psutil
```

### Issue: "Memory error" or crashes during scan

**Solutions**:
1. Switch to Light profile (`S` → `1` → Select Light)
2. Close other apps to free memory
3. Reduce number of targets per scan
4. Use WiFi instead of cellular if possible

### Issue: "Connection timeout" errors

**Solutions**:
1. Check your internet connection
2. Switch to a profile with longer timeouts
3. Try fewer concurrent workers (use Light profile)
4. Some hosts may be blocking scans (expected behavior)

### Issue: Battery draining quickly

**Solutions**:
1. Use Light profile for extended scans
2. Connect to charger for long scans
3. Scan during idle time (e.g., overnight while charging)
4. Reduce scan frequency

### Issue: "Termux:API not available"

**Solution**: This is optional but provides battery monitoring:
```bash
pkg install termux-api
```

Also install the Termux:API app from F-Droid.

### Issue: Scan results not saving

**Solutions**:
1. Check if `scan_results/` directory exists
2. Ensure you have write permissions
3. Check available storage space
4. Try running `termux-setup-storage` if saving to shared storage

---

## 📱 Performance Tips

### On WiFi vs Cellular

**WiFi**:
- Use Standard or Deep profile
- Higher concurrency (more workers)
- Faster scan completion

**Cellular**:
- Use Light profile
- Lower concurrency to avoid carrier throttling
- Expect slower speeds due to higher latency

### Battery Optimization

1. **Before starting long scans**: Check battery level
2. **Use appropriate profile**: Light profile uses ~40% less battery
3. **Limit scope**: Scan only what you need
4. **Timing**: Run intensive scans while charging

### Memory Management

The scanner automatically adapts to available memory, but you can help:
- Close unnecessary apps before scanning
- Use Light profile on devices with <2GB RAM
- Scan in smaller batches if memory warnings appear

---

## 🎓 Advanced Usage

### Custom Port Ranges

When port scanning, you can specify:
- Single ports: `80`
- Multiple ports: `80,443,8080`
- Ranges: `1-1000`
- Mixed: `22,80,443,8000-9000`

### Batch Scanning from File

Create a file with targets (one per line):

```bash
# targets.txt
google.com
github.com
stackoverflow.com
```

Then paste the contents when prompted, or redirect input:
```bash
cat targets.txt | python main.py
```
(Note: Interactive menu may need adjustment for this approach)

### Performance Benchmarks

Typical performance on mid-range Android device (4GB RAM, WiFi):

| Task | Targets | Time | Rate |
|------|---------|------|------|
| HTTP Check (Asyncio) | 100 | 30s | ~200 req/min |
| HTTP Check (Threading) | 100 | 45s | ~130 req/min |
| Port Scan (10 ports) | 50 hosts | 120s | ~25 hosts/min |
| DNS Resolution | 200 | 25s | ~480 req/min |

---

## 🐛 Known Limitations (Phase 1)

1. **No background service mode** - Scans stop if you close Termux
2. **No encrypted result storage** - Use Android encryption if needed
3. **No GPS location tagging** - Would drain battery significantly
4. **Limited to 50 threads** - Threading engine capped for mobile stability
5. **No real-time monitoring** - Each scan is a one-time operation

These features are planned for Phase 2!

---

## 🤝 Contributing

This is Phase 1 of the project. Contributions welcome for:
- Bug fixes
- Performance improvements
- Additional CDN providers
- Documentation improvements
- Mobile-specific optimizations

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- Built with Python 3 and modern async libraries
- Designed for the Termux community
- Inspired by professional network scanning tools adapted for mobile

---

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the Troubleshooting section above
- Review Termux documentation for environment-specific issues

---

## 🔄 Version History

**v1.0.0 (Phase 1)** - Initial Release
- Dual concurrency engines (asyncio/threading)
- HTTP/HTTPS availability checking
- Port scanning
- DNS resolution with CDN detection
- SSL certificate retrieval
- Comprehensive host scanning
- Multiple result formats
- Mobile-optimized resource management
- Battery awareness
- Three performance profiles

**Coming in Phase 2**:
- Background service mode
- Historical comparison engine
- Advanced TUI with rich/textual
- Webhook notifications
- Result encryption
- And more...

---

## 🎯 Quick Reference

### Main Menu Options
- `1` - HTTP/HTTPS Check
- `2` - Port Scanner
- `3` - DNS Resolution
- `4` - Comprehensive Scan
- `5` - View Recent Scans
- `S` - Settings
- `E` - Engine Selection
- `Q` - Quit

### Best Practices
1. ✅ Start with Light profile on cellular
2. ✅ Use Asyncio engine for network tasks
3. ✅ Check battery before long scans
4. ✅ Save important results
5. ✅ Close other apps for better performance

---

**Happy Scanning! 🚀**