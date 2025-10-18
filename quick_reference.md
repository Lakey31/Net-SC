# Network Scanner - Quick Reference Card

**Fast reference for common tasks and commands**

---

## 🚀 Quick Start

```bash
# Install
bash install.sh

# Run
python main.py

# Update
pip install --upgrade httpx psutil
```

---

## ⌨️ Menu Navigation

| Key | Action |
|-----|--------|
| `1` | HTTP/HTTPS Check |
| `2` | Port Scanner |
| `3` | DNS Resolution |
| `4` | Comprehensive Scan |
| `5` | View Recent Scans |
| `S` | Settings |
| `E` | Engine Selection |
| `Q` | Quit |

---

## 📊 Scan Profiles

| Profile | Workers | Timeout | Use When |
|---------|---------|---------|----------|
| **Light** | 5 | 10s | Cellular, low battery |
| **Standard** | 15 | 5s | WiFi, typical use |
| **Deep** | 30 | 3s | Stable connection, thoroughness |

**Change**: Press `S` → `1` → Select profile

---

## ⚙️ Engines

| Engine | Best For | Max Scale |
|--------|----------|-----------|
| **Asyncio** ⭐ | Network I/O | 5000+ |
| **Threading** | CPU tasks | 50 |

**Change**: Press `E` → Select 1 or 2

---

## 💻 Common Commands

### Port Scanning Syntax

```
Single:    80
Multiple:  80,443,8080
Range:     1-1000
Mixed:     22,80,443,8000-9000
```

### Target Input

```
# One per line
google.com
github.com
cloudflare.com

# Or comma-separated
google.com, github.com, cloudflare.com

# Press Ctrl+D when done
```

---

## 🔍 Quick Scans

### Check if websites are up
```
1. Menu option: 1
2. Enter: google.com, github.com
3. Press Ctrl+D
```

### Scan common ports
```
1. Menu option: 2
2. Target: scanme.nmap.org
3. Ports: (press Enter for defaults)
```

### Resolve DNS
```
1. Menu option: 3
2. Enter: www.cloudflare.com
3. Press Ctrl+D
```

---

## 📁 File Locations

```
Config:   ~/.config/network_scanner/config.json
Results:  ./scan_results/
Logs:     (none by default)
```

---

## 🛠️ Troubleshooting Fast Fixes

### Scanner won't start
```bash
pip install --force-reinstall httpx psutil
```

### Out of memory
```
Settings → Light Profile
Close other apps
```

### Connection timeouts
```
Settings → Light Profile
(increases timeout to 10s)
```

### Results not saving
```bash
mkdir -p scan_results
chmod 755 scan_results
```

### Config issues
```bash
rm ~/.config/network_scanner/config.json
# Restart scanner (recreates defaults)
```

---

## 💡 Pro Tips

✅ **Use asyncio** for network scanning (2x faster)
✅ **Light profile** on cellular saves data & battery
✅ **Ctrl+C** gracefully stops scans
✅ **Save results** before closing (option after scan)
✅ **Check battery** before long scans (auto-warning if <20%)

---

## 📊 Performance Expectations

### WiFi (Standard Profile)

- HTTP checks: ~350/minute
- Port scans: ~120/minute
- DNS resolution: ~400/minute

### Cellular (Light Profile)

- HTTP checks: ~120/minute
- Port scans: ~50/minute
- DNS resolution: ~150/minute

---

## 🔗 CDN Providers Detected

Cloudflare • CloudFront • Fastly • Akamai • Google CDN • Azure CDN • BunnyCDN • KeyCDN • CacheFly • CDN77 • jsDelivr • Netlify • Vercel • Incapsula • Sucuri • Limelight • MaxCDN • Cloudinary • Section.io • ChinaCache

---

## 🆘 Emergency Commands

```bash
# Kill hung process
pkill -9 python

# Clear all results
rm -rf scan_results/*

# Reset config
rm ~/.config/network_scanner/config.json

# Free memory
pkg clean

# Check resources
free -m
df -h
```

---

## 📱 Termux-Specific

### Keep scanner alive
```bash
termux-wake-lock
python main.py
# When done: termux-wake-unlock
```

### Battery monitoring
```bash
# Install if not present
pkg install termux-api
# Also install Termux:API app from F-Droid
```

### Storage access
```bash
termux-setup-storage
# Grant permission when prompted
```

---

## 🎯 Example Workflows

### Monitor Your Website
```
1. Select: HTTP/HTTPS Check
2. Enter: yoursite.com
3. Check: Response time, status, CDN
4. Save: Yes
5. Compare: View Recent Scans later
```

### Security Audit
```
1. Select: Comprehensive Scan
2. Enter: target.com
3. Review: Ports, SSL, headers
4. Note: Open ports, cert expiry
5. Save: Yes (for documentation)
```

### Network Discovery
```
1. Select: Port Scanner
2. Enter: 192.168.1.1
3. Ports: 1-1000 (or common)
4. Identify: Active services
```

### CDN Investigation
```
1. Select: DNS Resolution
2. Enter: List of domains
3. Check: CDN provider column
4. Compare: Same CDN or different
```

---

## ⚡ Speed Optimization Tips

### Make Scans Faster

1. **Use Asyncio** (not threading for network)
2. **Use WiFi** instead of cellular
3. **Standard/Deep profile** (more workers)
4. **Fewer retries** (edit config)
5. **Skip DNS** if you have IPs

### Make Scans Lighter

1. **Use Threading** (less memory than asyncio)
2. **Light profile** (fewer workers)
3. **Close other apps** (free RAM)
4. **Disable compression** (less CPU)
5. **Scan in batches** (50-100 at a time)

---

## 🔢 Interpreting Results

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | ✅ OK |
| 301/302 | ↪️ Redirect |
| 403 | 🚫 Forbidden |
| 404 | ❓ Not Found |
| 500 | ⚠️ Server Error |
| Timeout | ⏱️ No Response |

### Port States

- **Open**: Service responding
- **Closed**: Port reachable but no service
- **Filtered**: Firewall blocking (timeouts)

### DNS Results

- **IP Address**: Resolved successfully
- **CNAME**: Canonical name (often CDN)
- **No IP**: Domain doesn't exist or DNS failed

---

## 📝 Configuration Tweaks

### Edit Manually

```bash
nano ~/.config/network_scanner/config.json
```

### Common Adjustments

```json
{
  "network": {
    "connection_timeout": 5.0,    // Increase for slow networks
    "retry_attempts": 3,          // More retries for unstable
    "retry_delay": 1.0           // Time between retries
  },
  "memory": {
    "enable_adaptive_threading": true,  // Auto-adjust workers
    "low_memory_threshold_mb": 100      // When to reduce
  },
  "output": {
    "compress_results": true,     // Save space
    "save_json": true,           // Structured data
    "save_csv": true,            // Spreadsheet format
    "save_txt": true             // Human readable
  }
}
```

---

## 🎨 Color Legend

Colors in terminal output:

- 🟢 **Green**: Success, completed, available
- 🔵 **Blue**: Information, in progress
- 🟡 **Yellow**: Warning, caution needed
- 🔴 **Red**: Error, failed, unavailable
- ⚪ **Cyan**: Headers, titles
- ⚫ **Dim**: Secondary info

---

## 📊 Result File Formats

### JSON (Structured)
```json
{
  "metadata": { ... },
  "results": [
    {
      "target": "example.com",
      "success": true,
      "data": { ... }
    }
  ]
}
```

### CSV (Spreadsheet)
```csv
scan_id,target,success,data_http_status,data_cdn_provider
20241119_143022,example.com,true,200,Cloudflare
```

### TXT (Readable)
```
[1] Target: example.com
    Status: ✓ SUCCESS
    http_status: 200
    cdn_provider: Cloudflare
```

---

## 🔐 Security Best Practices

✅ **Scan Only Authorized Systems**
- Own network/servers
- Client networks with permission
- Public test servers (scanme.nmap.org)

❌ **Never Scan**
- Government systems
- Financial institutions
- Others' networks without permission

⚠️ **Legal Considerations**
- Check local laws
- Unauthorized scanning may be illegal
- Corporate networks may have policies

---

## 🌐 Network Type Detection

Scanner works on:
- ✅ WiFi (best performance)
- ✅ 4G/LTE (use Light profile)
- ✅ 5G (excellent performance)
- ⚠️ 3G (slow, use Light profile)
- ⚠️ Public WiFi (may block scans)

---

## 📱 Device Recommendations

### Minimum Specs
- 2GB RAM
- Android 7.0+
- 50MB free storage

### Recommended Specs
- 4GB RAM
- Android 9.0+
- 200MB free storage
- WiFi connection

### Optimal Specs
- 6GB+ RAM
- Android 11.0+
- 1GB free storage
- WiFi 5/6 connection

---

## 🔄 Update Procedure

### Monthly Maintenance
```bash
# Update Termux
pkg update && pkg upgrade

# Update scanner dependencies
pip install --upgrade httpx psutil

# Clean old results (optional)
find scan_results/ -mtime +30 -delete
```

### Check for Updates
```bash
cd ~/network-scanner-mobile
git pull
python main.py  # Will use new code
```

---

## 🐛 Quick Debug

### Test Installation
```bash
python -c "import httpx, psutil; print('✓ OK')"
```

### Test Network
```bash
ping -c 3 8.8.8.8
python -c "import httpx; print(httpx.get('https://httpbin.org/ip').text)"
```

### Check Memory
```bash
free -m
# Need 500+ MB available for Standard profile
```

### Check Battery
```bash
termux-battery-status
# Or check Android settings
```

---

## 💾 Backup Important Results

### Export to Downloads
```bash
cp scan_results/*.json ~/storage/downloads/
```

### Compress All Results
```bash
tar czf scan_backup_$(date +%Y%m%d).tar.gz scan_results/
```

### View Compressed Results
```bash
tar tzf scan_backup_20241119.tar.gz
tar xzf scan_backup_20241119.tar.gz
```

---

## 🎓 Learning Resources

### Practice Safely
- scanme.nmap.org (official test server)
- httpbin.org (HTTP testing)
- Your own devices/servers

### Understanding CDNs
- Run DNS check on major sites
- Compare CNAME patterns
- Notice response time differences

### Network Concepts
- Port ranges and services
- HTTP status codes
- DNS resolution process
- SSL/TLS certificates

---

## 📞 Getting Help

### Documentation
1. README.md (complete guide)
2. TROUBLESHOOTING.md (problem solving)
3. PHASE1_SUMMARY.md (technical details)

### Quick Fixes
1. Check troubleshooting section
2. Try with Light profile
3. Test with known-good target (google.com)
4. Restart Termux
5. Reinstall dependencies

### Reporting Issues
Include:
- Exact error message
- Steps to reproduce
- System info (free -m, python --version)
- Config file contents

---

## 🎯 One-Line Commands

```bash
# Quick install
curl -O install.sh && bash install.sh

# Run once
python main.py

# Run with wake lock
termux-wake-lock && python main.py; termux-wake-unlock

# Check updates
pip list --outdated | grep -E "httpx|psutil"

# Clean cache
pkg clean && pip cache purge

# Export today's scans
cp scan_results/*$(date +%Y%m%d)* ~/storage/downloads/
```

---

## 🏁 Final Checklist

Before scanning:
- [ ] Battery >20% (or charging)
- [ ] Memory >500MB available
- [ ] WiFi connected (for best results)
- [ ] Correct profile selected
- [ ] Authorized to scan target

After scanning:
- [ ] Review results for errors
- [ ] Save if important
- [ ] Release wake lock if used
- [ ] Close scanner to free memory

---

## 📱 Home Screen Widget Idea

*Coming in Phase 2: Termux Widget Integration*

For now, create a shortcut:
```bash
# Create script: ~/quick-scan.sh
#!/data/data/com.termux/files/usr/bin/bash
cd ~/network-scanner-mobile
termux-wake-lock
python main.py
termux-wake-unlock
```

```bash
chmod +x ~/quick-scan.sh
# Run with: ~/quick-scan.sh
```

---

**Print this card or keep it handy for quick reference!**

*For detailed information, see README.md*
*For problems, see TROUBLESHOOTING.md*
*For technical details, see PHASE1_SUMMARY.md*

---

**Version**: 1.0.0 (Phase 1)
**Last Updated**: 2024
**License**: MIT