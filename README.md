# HV Power Supply GUI Controller

A web-based GUI application for controlling and monitoring high voltage power supplies via Modbus RTU protocol. This tool provides real-time monitoring, automatic power control, and data logging capabilities through an intuitive web interface.

## Features

- 🖥️ **Web-based Interface**: Access the control panel from any device with a web browser
- 🔗 **Smart COM Port Detection**: Automatically detects available COM ports with connection testing
- 📊 **Real-time Monitoring**: Live display of voltage, current, and power with plotting capabilities
- ⚡ **Automatic Power Control**: Set target power and let the system maintain it automatically
- 📝 **Smart Data Logging**: Configurable log file prefix with automatic date-stamped filenames
- 🔒 **Safe Operation**: Controlled voltage stepping to prevent sudden power changes
- 🌐 **Remote Access**: Control your power supply from anywhere on your local network
- ✅ **Connection Validation**: Test communication before starting control operations

## Hardware Requirements

- **Power Supply Model**: [HPS0614](https://ly-elec.com.cn/productinfo/1517589.html)
- High voltage power supply with Modbus RTU support
- USB to RS485 converter
- Windows/Linux/macOS operating system

## Software Requirements

- Python 3.8 or higher
- Dependencies listed in `requirements.txt`

## Installation

1. Clone this repository:
```bash
git clone https://github.com/K1ausWANG/hv-power-supply-gui.git
cd hv-power-supply-gui
```

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

3. **No manual configuration needed!** The application now features:
   - Automatic COM port detection
   - Connection testing before operation
   - Configurable log file naming

## Usage

### Quick Start

1. Connect your high voltage power supply to your computer via RS485

2. **Launch the application:**

   **Option A: Quick Launch (Recommended for Windows)**
   
   Simply double-click the batch file:
   ```
   start_controller.bat
   ```
   
   This launcher will automatically:
   - ✅ Check Python installation
   - ✅ Verify all dependencies
   - ✅ Install missing packages if needed
   - ✅ Start the application
   - ✅ Display the access URL
   
   **Option B: Manual Launch**
   
   Run from command line:
   ```bash
   python hv_power_controller.py
   ```

3. Open your web browser and navigate to:
```
http://localhost:80
```

### Step-by-Step Guide

#### 1. **Connect to Device**
   - The application will automatically detect available COM ports
   - Select your device's COM port from the dropdown menu
   - Click **Refresh** if you need to re-scan for ports
   - Click **CONNECT** to establish connection
   - The system will test communication by reading voltage and current
   - Connection status will show "Connected to COMx" in green if successful

#### 2. **Configure Data Logging**
   - Set the **Log File Prefix** (default: "Power_record")
   - Files are automatically saved with format: `Prefix_YYYYMMDD.txt`
   - Example: `Power_record_20251030.txt`

#### 3. **Set Control Parameters**
   - **Target Power (W)**: Set the desired power output (0-10W range)
   - **Voltage Step (V)**: Configure the voltage adjustment increment (0-100V)

#### 4. **Start Monitoring**
   - Check the **Start Monitoring** checkbox
   - Real-time measurements will appear in the display panel
   - Live power plot shows historical data
   - Data is automatically logged to the configured file

#### 5. **Monitor Operation**
   - **Voltage**: Displayed in volts (V)
   - **Current**: Displayed in milliamps (mA)
   - **Power**: Displayed in watts (W)
   - All values update every second

## Configuration

### Serial Port Settings
The power supply communicates via Modbus RTU with the following default settings:
- Baud rate: 9600
- Data bits: 8
- Stop bits: 1
- Parity: None
- Device address: 0x01

### Voltage Set Address
Default voltage set address: `0x0A05`

Modify these settings in `annealing_control.py` if your device uses different parameters.

## API Reference

### Core Functions

#### `read_voltage(port: str) -> float`
Read current voltage from the HV source.

#### `read_current(port: str) -> float`
Read current from the HV source.

#### `write_voltage(port: str, voltage: float, vset_address: int)`
Set the voltage on the HV source.

#### `power_control(current_power: float, voltage: float, target_power: float, port: str, voltage_step: float)`
Automatically control power by adjusting voltage.

#### `ramp_down_voltage(port: str, voltage_step: float, time_step: float)`
Safely ramp down voltage to 0V in controlled steps.

## Data Logging

All measurements are automatically logged to a text file with the format:
```
YYYY-MM-DD HH:MM:SS    Voltage(V)    Current(mA)    Power(W)
```

**Log File Naming**:
- Default prefix: `Power_record`
- Automatic date suffix: `YYYYMMDD`
- Example: `Power_record_20251030.txt`
- Files are created daily based on the system date
- Prefix can be customized in the GUI interface

## Safety Features

- Controlled voltage stepping prevents sudden power changes
- Maximum voltage/current limits enforced
- Manual emergency shutdown capability
- Automatic data backup

## Troubleshooting

### Connection Issues
- **No COM ports detected**: 
  - Check USB to RS485 converter is properly connected
  - Click **Refresh** to re-scan for ports
  - Check Device Manager (Windows) or `ls /dev/tty*` (Linux/macOS)
- **Connection test fails**:
  - Verify power supply is powered on
  - Check cable connections
  - Ensure correct COM port is selected
  - Verify baud rate matches device (default: 9600)
- **COM port in use**:
  - Close other applications that might be using the port
  - Restart the application
  - Check for stuck processes using Task Manager

### Connection Lost During Operation
- Check cable connections
- Verify power supply hasn't entered error state
- Click **CONNECT** again to re-establish connection

### No Response from Device
- Check cable connections
- Verify device address (default: 0x01)
- Test with device's native software first
- Check serial port permissions (Linux/macOS)

## Development

### Project Structure
```
.
├── hv_power_controller.py   # Main GUI application
├── annealing_control.py     # Core control functions and Modbus communication
├── start_controller.bat     # Quick launcher for Windows (auto-checks dependencies)
├── requirements.txt         # Python dependencies
├── LICENSE                  # MIT License
├── README.md               # This file
└── QUICKSTART.md           # Quick start guide
```

### Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Chen WANG**
- Email: wangchen@westlake.edu.cn / physicsklaus@outlook.com
- GitHub: [@K1ausWANG](https://github.com/K1ausWANG)

## Acknowledgments

- Built with [NiceGUI](https://nicegui.io/) - Python UI framework
- Serial communication via [PySerial](https://pythonhosted.org/pyserial/)

## Disclaimer

This software is provided as-is for research and educational purposes. Always follow proper safety protocols when working with high voltage equipment. The authors assume no liability for damages or injuries resulting from the use of this software.
