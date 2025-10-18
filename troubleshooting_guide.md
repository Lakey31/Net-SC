# Troubleshooting Guide

Common issues and solutions for Network Scanner Mobile Edition on Android Termux.

---

## Installation Issues

### Problem: "Package httpx or psutil not found"

**Symptoms**: Import errors when running the scanner

**Solutions**:

1. **Update pip first**:
   ```bash
   python -m pip install --upgrade pip
   ```

2. **Install with --user flag**:
   ```bash
   pip install --user httpx psutil
   ```

3. **Use pkg to install build dependencies**:
   ```bash
   pkg install python python-dev build-essential
   pip install httpx psutil
   ```

4. **Check Python version** (needs 3.8+):
   ```bash
   python --version
   ```

---

### Problem: "Permission denied" when running scripts

**Solution**: Make scripts executable:
```bash
chmod +x install.sh
chmod +x main.py
```

---

### Problem: Installation script fails with "command not found"

**Solution**: Ensure you're using bash:
```bash
bash install.sh
```

Not `sh install.sh` (sh may not support all features)

---

## Runtime Errors

### Problem: "ModuleNotFoundError: No module named 'httpx'"

**Cause**: Dependencies not installed or Python path issue

**Solutions**:

1. **Reinstall dependencies**:
   ```bash
   pip install --force-reinstall httpx psutil
   ```

2. **Check which Python is being used**:
   ```bash
   which python
   python -m site
   ```

3. **Try using python3 explicitly**:
   ```bash
   python3 main.py
   ```

---

### Problem: Scanner crashes with "MemoryError" or "Killed"

**Cause**: Insufficient available RAM

**Solutions**:

1. **Close other apps**:
   - Close browser, social media, games
   - Check running apps: Settings → Apps → Running

2. **Use Light profile**:
   - Press `S` in main menu
   - Select option `1`
   - Choose Light profile

3. **Reduce batch size**:
   - Scan fewer targets at once
   - Split large lists into smaller batches

4. **Check available memory**:
   ```bash
   free -m
   ```
   If available < 200MB, close more apps

---

### Problem: "Connection timeout" or "Network unreachable"

**Cause**: Network issues or target unreachable

**Solutions**:

1. **Check internet connection**:
   ```bash
   ping -c 3 8.8.8.8
   ```

2. **Try with longer timeout**:
   - Switch to Light profile (10s timeout)
   - Or manually edit config.json to increase timeouts

3. **Check if on cellular data**:
   - Some carriers block certain types of traffic
   - Try switching to WiFi

4. **Verify target is reachable**:
   ```bash
   ping example.com
   curl -I http://example.com
   ```

---

### Problem: "Too many open files"

**Cause**: System limit on open file descriptors

**Solution**: This is rare on Termux, but if it occurs:

1. **Check current limit**:
   ```bash
   ulimit -n
   ```

2. **Increase limit** (temporary):
   ```bash
   ulimit -n 4096
   ```

3. **Use fewer workers**:
   - Switch to Light profile
   - Reduces concurrent connections

---

## Performance Issues

### Problem: Scans are very slow

**Causes & Solutions**:

1. **On cellular data**:
   - Expected behavior due to high latency
   - Switch to WiFi if possible
   - Use Light profile to reduce connection attempts

2. **Many failed connections**:
   - Check if targets are actually online
   - Some hosts may be blocking scans (firewall)
   - Review error messages for patterns

3. **Using Threading engine for network tasks**:
   - Switch to Asyncio engine (press `E` in menu)
   - Asyncio is 2-3x faster for network I/O

4. **Low battery causing throttling**:
   - Charge device or connect to power
   - Android may throttle CPU when battery < 20%

---

### Problem: High battery drain

**Solutions**:

1. **Use Light profile**:
   - Reduces concurrent operations
   - Increases timeouts (less aggressive)
   - ~40% less battery usage

2. **Reduce scan frequency**:
   - Don't run continuous scans
   - Take breaks between large scans

3. **Avoid cellular scanning**:
   - Cellular radio uses more power than WiFi
   - Switch to WiFi for battery-intensive tasks

4. **Check background apps**:
   - Other apps may be using resources
   - Close unnecessary background processes

---

## Termux-Specific Issues

### Problem: "Termux:API not available"

**Impact**: Battery monitoring won't work (minor)

**Solution**:

1. **Install Termux:API package**:
   ```bash
   pkg install termux-api
   ```

2. **Install Termux:API app**:
   - Download from F-Droid (recommended)
   - OR from GitHub releases
   - Play Store version may not work with F-Droid Termux

3. **Grant permissions**:
   - Open Termux:API app
   - Grant all requested permissions

4. **Test it**:
   ```bash
   termux-battery-status
   ```

---

### Problem: Results not saving / "Permission denied"

**Cause**: No storage access permission

**Solution**:

1. **Setup storage access**:
   ```bash
   termux-setup-storage
   ```
   - Grant permission when Android prompts

2. **Check if directory exists**:
   ```bash
   ls -la scan_results/
   ```

3. **Create directory manually**:
   ```bash
   mkdir -p scan_results
   chmod 755 scan_results
   ```

4. **Check disk space**:
   ```bash
   df -h
   ```

---

### Problem: Scanner stops when switching apps

**Cause**: Android kills background processes

**Solutions**:

1. **Acquire wake lock** (keeps Termux alive):
   ```bash
   termux-wake-lock
   ```
   Run this before starting long scans

2. **Disable battery optimization for Termux**:
   - Settings → Apps → Termux
   - Battery → Battery optimization
   - Set to "Don't optimize"

3. **Use foreground notification**:
   - Some Android versions respect apps with notifications
   - Termux should show a notification while running

4. **Keep screen on during important scans**:
   - Not ideal for battery, but prevents killing
   - Or use a screen lock app

**Note**: Phase 2 will include proper background service mode

---

### Problem: Keyboard issues / Can't input text properly

**Cause**: Termux keyboard compatibility

**Solutions**:

1. **Use Hacker's Keyboard**:
   - Install from Play Store or F-Droid
   - Better key layout for terminals
   - Has Ctrl, Alt, Tab keys

2. **Enable extra keys in Termux**:
   - Add to `~/.termux/termux.properties`:
     ```
     extra-keys = [['ESC','/','-','HOME','UP','END','PGUP'],['TAB','CTRL','ALT','LEFT','DOWN','RIGHT','PGDN']]
     ```
   - Run: `termux-reload-settings`

3. **For copy/paste**:
   - Long press on screen
   - Use volume down + C/V shortcuts

---

## Configuration Issues

### Problem: Settings don't save / reset after restart

**Cause**: Config file not writable or corrupted

**Solutions**:

1. **Check config location**:
   ```bash
   ls -la ~/.config/network_scanner/
   ```

2. **Manually create config directory**:
   ```bash
   mkdir -p ~/.config/network_scanner
   chmod 755 ~/.config/network_scanner
   ```

3. **Delete corrupted config** (resets to defaults):
   ```bash
   rm ~/.config/network_scanner/config.json
   ```

4. **Check permissions**:
   ```bash
   ls -la ~/.config/network_scanner/config.json
   chmod 644 ~/.config/network_scanner/config.json
   ```

---

### Problem: Can't change profiles or settings

**Cause**: Menu navigation or input issue

**Solutions**:

1. **Try entering number then Enter**:
   - Don't just press the number key
   - Press Enter to confirm

2. **Check for extra spaces**:
   - Input `1` not ` 1 `
   - Trailing spaces may cause issues

3. **Reset configuration**:
   - In settings menu, select option 3

---

## Network Scanning Issues

### Problem: All DNS lookups fail

**Cause**: DNS resolver not working

**Solutions**:

1. **Check DNS settings**:
   ```bash
   cat /etc/resolv.conf
   ```

2. **Test DNS manually**:
   ```bash
   nslookup google.com
   dig google.com
   ```

3. **Try different DNS**:
   ```bash
   # Add to /etc/resolv.conf (temporary)
   echo "nameserver 8.8.8.8" > $PREFIX/etc/resolv.conf
   ```

4. **Check network connectivity**:
   ```bash
   ping 8.8.8.8  # Google DNS
   ping 1.1.1.1  # Cloudflare DNS
   ```

---

### Problem: Port scans all show closed

**Causes & Solutions**:

1. **Firewall blocking**:
   - Target may have firewall
   - Try well-known open service: `scanme.nmap.org`

2. **Target actually has no open ports**:
   - This is normal for many hosts
   - Try scanning `google.com` port 443 (should be open)

3. **Network blocking scans**:
   - Some ISPs/carriers block port scanning
   - Corporate/school networks often block scans
   - Try from different network

4. **Timeout too short**:
   - Increase timeout in Light profile settings
   - Edit config.json manually if needed

---

### Problem: CDN detection always shows "None"

**Cause**: CDN not in database or detection failed

**Solutions**:

1. **Check if target actually uses CDN**:
   ```bash
   nslookup www.cloudflare.com
   # Should show CNAME with cloudflare.net
   ```

2. **Some CDNs are hard to detect**:
   - Not all CDNs have distinctive patterns
   - Detection is best-effort

3. **Headers may be hidden**:
   - Some sites strip identifying headers
   - CNAME-based detection is more reliable

---

## Data/Results Issues

### Problem: Can't view saved results

**Cause**: Results file compressed or corrupted

**Solutions**:

1. **Check if file is gzipped**:
   ```bash
   ls -lh scan_results/
   # Look for .json.gz files
   ```

2. **Decompress manually**:
   ```bash
   gunzip scan_results/scan_20241119_143022.json.gz
   ```

3. **View compressed file directly**:
   ```bash
   zcat scan_results/scan_20241119_143022.json.gz | less
   ```

4. **Use Python to load**:
   ```bash
   python -c "import gzip, json; print(json.dumps(json.load(gzip.open('scan_results/scan_20241119_143022.json.gz')), indent=2))"
   ```

---

### Problem: Result files taking too much space

**Solutions**:

1. **Enable compression** (if not already):
   - Edit config.json: `"compress_results": true`

2. **Delete old scans**:
   ```bash
   # Delete scans older than 7 days
   find scan_results/ -name "*.json*" -mtime +7 -delete
   ```

3. **Clean up manually**:
   ```bash
   cd scan_results/
   ls -lht  # List by time
   rm scan_OLD_DATE_*  # Delete specific old scans
   ```

4. **Export to external storage**:
   ```bash
   cp scan_results/*.json ~/storage/downloads/
   ```

---

## Error Messages Explained

### "adaptive_threading_mode: Available memory insufficient"

**Meaning**: Less than 200MB RAM available

**Action**: 
- Close other apps immediately
- Scanner will use minimal workers (5)
- Consider scanning fewer targets

---

### "Battery critically low: X%"

**Meaning**: Battery below 20%

**Action**:
- Scanner will warn but continue
- Consider connecting charger
- Or postpone intensive scans

---

### "Engine selection failed: Unknown engine type"

**Meaning**: Config file has invalid engine setting

**Action**:
```bash
# Reset to default
python -c "from config import config; config.engine_mode='asyncio'; config.save()"
```

---

### "Failed to save results: [Errno 28] No space left on device"

**Meaning**: Storage full

**Action**:
1. Check storage:
   ```bash
   df -h
   ```

2. Clean Termux cache:
   ```bash
   pkg clean
   ```

3. Delete old results:
   ```bash
   rm -rf scan_results/old_scans/
   ```

4. Move results to external storage

---

## Getting More Help

### Collect Debug Information

If you need to report an issue, collect this information:

```bash
# System information
uname -a
python --version
pip list | grep -E "httpx|psutil"

# Memory status
free -m

# Termux info
echo $PREFIX
pkg list-installed | grep -E "python|termux-api"

# Config location
ls -la ~/.config/network_scanner/

# Recent error (if any)
tail -n 50 scan_results/error.log  # if exists
```

### Check Logs

Enable verbose logging:
```python
# Add to top of main.py temporarily
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Basic Functionality

```bash
# Test Python imports
python -c "import httpx, psutil, asyncio; print('All imports OK')"

# Test network connectivity
python -c "import httpx; print(httpx.get('https://httpbin.org/ip').text)"

# Test DNS resolution
python -c "import socket; print(socket.gethostbyname('google.com'))"
```

---

## Prevention Tips

### Regular Maintenance

1. **Keep Termux updated**:
   ```bash
   pkg update && pkg upgrade
   ```

2. **Update Python packages monthly**:
   ```bash
   pip install --upgrade httpx psutil
   ```

3. **Clean old results quarterly**:
   ```bash
   find scan_results/ -name "*.json*" -mtime +90 -delete
   ```

### Best Practices

1. ✅ **Always start with system check**
   - Check memory and battery before long scans

2. ✅ **Use appropriate profile**
   - Light for cellular, Standard for WiFi

3. ✅ **Save important results**
   - Don't rely on history for critical data

4. ✅ **Test with small batches first**
   - Verify configuration before large scans

5. ✅ **Monitor during scans**
   - Watch progress for errors/warnings

---

## Still Having Issues?

### Quick Fixes Checklist

- [ ] Restart Termux completely
- [ ] Check internet connection
- [ ] Verify sufficient memory (>500MB)
- [ ] Ensure battery >20%
- [ ] Try with Light profile
- [ ] Test with known-good target (google.com)
- [ ] Delete and recreate config.json
- [ ] Reinstall dependencies
- [ ] Update Termux packages
- [ ] Reboot Android device

### When to Report a Bug

Report if:
- Error persists after trying all solutions
- Scanner crashes without error message
- Specific feature completely broken
- Data corruption in results

Include in bug report:
- Exact error message
- Steps to reproduce
- System information (from debug section above)
- Screenshots if helpful

---

## FAQ

**Q: Can I scan from multiple Termux sessions?**

A: Yes, but each session maintains separate progress. Config is shared.

**Q: Will this work on iOS/iPad?**

A: No, this is Termux-specific. iOS doesn't allow similar terminal environments.

**Q: Can I automate scans with cron?**

A: Not in Phase 1. Planned for Phase 2 with proper background service.

**Q: Is port scanning legal?**

A: Only scan networks/systems you own or have permission to scan. Unauthorized scanning may be illegal in your jurisdiction.

**Q: Why not use Nmap instead?**

A: Nmap is powerful but not optimized for mobile. This scanner is specifically designed for Termux constraints.

**Q: Can I contribute CDN providers?**

A: Yes! Edit `cdn_database.py` and submit a pull request.

---

**Still stuck? Check README.md or open an issue on GitHub with debug information!**