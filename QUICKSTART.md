# Quick Start Guide

## Installation
```bash
pip install -r requirements.txt
```

## Running the Application

### Method 1: Quick Launch (Windows)
**Easiest way!** Simply double-click:
```
start_controller.bat
```
This script will automatically:
- ✅ Check Python installation
- ✅ Verify dependencies
- ✅ Install missing packages
- ✅ Start the application

### Method 2: Manual Launch
```bash
python hv_power_controller.py
```

Then open your browser to: **http://localhost:80**

## Usage Flow

1. **Select COM Port** → Click **CONNECT**
2. **Set Log File Prefix** (optional)
3. **Configure Target Power & Voltage Step**
4. **Check "Start Monitoring"**
5. **Monitor real-time data**

## Features

- ✅ Automatic COM port detection
- ✅ Connection testing
- ✅ Real-time monitoring
- ✅ Automatic data logging
- ✅ Power control

## Log Files

Format: `{prefix}_{YYYYMMDD}.txt`

Example: `Power_record_20251030.txt`

---
For detailed documentation, see [README.md](README.md)
