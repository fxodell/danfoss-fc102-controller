# Danfoss FC102 Controller

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![PyModbus](https://img.shields.io/badge/pymodbus-3.6+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)

A comprehensive, production-ready Python application for controlling and monitoring Danfoss VLT HVAC Drive FC102 via Modbus communication. Features professional GUI interface, real-time monitoring, advanced diagnostics, and complete data type troubleshooting capabilities.

## 🚀 Key Features

### 🔌 **Modbus Communication**
- **Dual Protocol Support**: Full TCP and RTU implementation with PyModbus 3.x
- **Auto-Reconnection**: Intelligent connection recovery with configurable retry logic
- **Connection Monitoring**: Real-time status indicators and diagnostics
- **Error Handling**: Comprehensive exception handling with detailed error reporting
- **Multi-Device Support**: Connect to multiple FC102 drives simultaneously

### 🎛️ **Drive Control & Operation**
- **Start/Stop Control**: Safe drive operation with proper sequence validation
- **Speed Control**: Precision speed reference setting with real-time feedback
- **Control Word (CTW) Management**: Bit-level control with visual status indicators
- **Status Word (STW) Monitoring**: Real-time drive status interpretation
- **Emergency Stop**: Immediate safety stop functionality
- **Parameter Writing**: Direct access to all FC102 configuration parameters
- **Fault Reset**: Clear drive faults and alarms remotely

### 📊 **Real-Time Monitoring**
- **Live Data Display**: Continuous parameter monitoring with 1-second refresh
- **Trend Visualization**: Real-time graphs for speed, current, voltage, and power
- **Data Logging**: Automatic CSV export with timestamps and parameter tags
- **Alarm Monitoring**: Real-time fault and warning detection with descriptions
- **Performance Metrics**: Calculate efficiency, power factor, and energy consumption
- **Historical Data**: Store and review past operation data
- **Custom Dashboards**: User-configurable monitoring layouts

### 🔧 **Advanced Diagnostics**
- **Data Type Testing**: Comprehensive conversion testing (INT16, UINT16, INT32, UINT32, FLOAT32, STRING)
- **Byte Order Analysis**: MSB/LSB troubleshooting for data interpretation issues
- **Register Discovery**: Automatic scanning and mapping of available registers
- **Raw Data Analysis**: Hex/binary/decimal display with bit-level examination
- **Batch Operations**: Read/write multiple registers simultaneously
- **Communication Testing**: Latency measurement and reliability analysis
- **Protocol Validation**: Verify Modbus frame integrity and timing

### 🖥️ **Professional GUI Interface**
- **Tabbed Interface**: Organized workflow with 4 specialized tabs
- **Modern Design**: Professional appearance with status indicators and progress bars
- **Responsive Layout**: Adapts to different screen sizes and resolutions
- **Context Menus**: Right-click actions for advanced operations
- **Keyboard Shortcuts**: Efficient operation with hotkeys
- **Tool Tips**: Comprehensive help system with parameter descriptions
- **Error Dialogs**: Clear error messages with suggested solutions

### 🛠️ **Configuration & Setup**
- **Pre-configured FC102 Maps**: Complete register definitions for all FC102 parameters
- **Custom Parameter Sets**: Define and save custom register collections
- **Connection Profiles**: Save and recall different device configurations
- **User Preferences**: Customizable interface settings and defaults
- **Import/Export**: Share configurations between installations
- **Backup/Restore**: Complete application state management

## 📋 **What the Application Can Do**

### **Connection Management**
- ✅ **TCP Connections**: Connect to FC102 drives over Ethernet with configurable IP/port
- ✅ **RTU Connections**: Serial communication via COM ports with full parameter control
- ✅ **Auto-Discovery**: Scan network ranges to find available FC102 drives
- ✅ **Connection Testing**: Verify connectivity and measure response times
- ✅ **Persistent Connections**: Maintain stable connections with automatic recovery
- ✅ **Multiple Protocols**: Switch between TCP and RTU without restart

### **Drive Operations**
- ✅ **Start Drive**: Safe startup sequence with pre-operation checks
- ✅ **Stop Drive**: Controlled shutdown with configurable deceleration
- ✅ **Emergency Stop**: Immediate halt for safety situations
- ✅ **Speed Control**: Set precise speed references with real-time feedback
- ✅ **Direction Control**: Forward/reverse operation with safety interlocks
- ✅ **Jog Mode**: Manual control for testing and positioning
- ✅ **Preset Speeds**: Quick access to commonly used speed settings

### **Parameter Management**
- ✅ **Read Parameters**: Access all FC102 configuration and status parameters
- ✅ **Write Parameters**: Modify drive settings with validation and confirmation
- ✅ **Parameter Groups**: Organize related parameters for efficient access
- ✅ **Backup/Restore**: Save and restore complete drive configurations
- ✅ **Compare Settings**: Identify differences between drive configurations
- ✅ **Parameter Search**: Find parameters by name, number, or description
- ✅ **Bulk Operations**: Read/write multiple parameters simultaneously

### **Real-Time Monitoring**
- ✅ **Live Data**: Monitor speed, current, voltage, power, and temperature
- ✅ **Status Display**: Real-time drive status with color-coded indicators
- ✅ **Alarm Monitoring**: Active alarm display with descriptions and timestamps
- ✅ **Trend Charts**: Historical data visualization with configurable timeframes
- ✅ **Data Export**: Save monitoring data to CSV files for analysis
- ✅ **Custom Views**: Create personalized monitoring dashboards
- ✅ **Threshold Alerts**: Set warnings for critical parameter values

### **Diagnostic Capabilities**
- ✅ **Register Scanning**: Discover and map all available Modbus registers
- ✅ **Data Type Testing**: Verify proper interpretation of register values
- ✅ **Byte Order Validation**: Test MSB/LSB configurations for correct data
- ✅ **Communication Analysis**: Monitor Modbus frame timing and errors
- ✅ **Raw Data View**: Examine register contents in hex, binary, and decimal
- ✅ **Protocol Testing**: Validate Modbus implementations and compliance
- ✅ **Error Simulation**: Test error handling and recovery procedures

### **Troubleshooting Tools**
- ✅ **Connection Diagnostics**: Identify and resolve communication issues
- ✅ **Register Analysis**: Deep dive into register mappings and data types
- ✅ **Error Logging**: Comprehensive logging of all operations and errors
- ✅ **Performance Monitoring**: Track communication speed and reliability
- ✅ **Network Tools**: Ping, port scanning, and connectivity tests
- ✅ **Data Validation**: Verify data integrity and format compliance
- ✅ **Test Automation**: Automated testing sequences for validation

### **User Interface Features**
- ✅ **Intuitive Navigation**: Easy-to-use tabbed interface with clear organization
- ✅ **Real-Time Updates**: Live data display with configurable refresh rates
- ✅ **Progress Indicators**: Visual feedback for long-running operations
- ✅ **Context Help**: Built-in help system with parameter documentation
- ✅ **Error Messages**: Clear, actionable error descriptions and solutions
- ✅ **Keyboard Shortcuts**: Efficient operation with hotkey support
- ✅ **Customizable Layout**: Adjust interface to match workflow preferences

### **Data Management**
- ✅ **Session Logging**: Record all operations for audit and review
- ✅ **Export Functions**: Save data in multiple formats (CSV, JSON, XML)
- ✅ **Report Generation**: Create comprehensive operation reports
- ✅ **Data Archiving**: Long-term storage of monitoring and diagnostic data
- ✅ **Configuration Backup**: Complete application state preservation
- ✅ **Import Tools**: Load data from other Modbus tools and applications
- ✅ **Database Integration**: Optional database connectivity for enterprise use

## 💡 **Use Cases**

### **For Commissioning Engineers**
- Configure new FC102 installations quickly and accurately
- Validate proper drive setup and parameter configuration
- Document installation settings for future reference
- Troubleshoot startup issues and optimize performance

### **For Maintenance Technicians**
- Monitor drive health and performance metrics
- Diagnose communication and operational problems
- Access historical data for trend analysis
- Perform routine maintenance checks efficiently

### **For System Integrators**
- Test Modbus implementations and data mappings
- Validate system integration and communication
- Develop custom control strategies and sequences
- Create standardized testing and validation procedures

### **For Engineers & Developers**
- Understand Modbus protocol implementation details
- Debug data type and byte order issues
- Develop and test custom Modbus applications
- Learn FC102 register structures and capabilities

## 🛠️ **System Requirements**

- **Python**: 3.11 or higher (tested with Python 3.11.9)
- **Operating System**: Windows 10/11, Linux, macOS 10.14+
- **Memory**: 256MB RAM minimum, 512MB recommended
- **Storage**: 50MB free disk space for application and logs
- **Network**: Ethernet connection for TCP mode, Serial port for RTU mode
- **Dependencies**: PyModbus 3.6.0+ (automatically installed)

## ⚡ **Quick Installation**
### **Method 1: Automated Setup (Recommended)**
```bash
# Clone or download the project
git clone https://github.com/YOUR_USERNAME/danfoss-fc102-controller.git
cd danfoss-fc102-controller

# One-command setup (creates venv and installs dependencies)
python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt

# Launch application
python main.py
```

### **Method 2: Manual Setup**
```bash
# Step-by-step installation
git clone https://github.com/YOUR_USERNAME/danfoss-fc102-controller.git
cd danfoss-fc102-controller

# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Launch application
python main.py
```

### **Method 3: Direct Installation**
```bash
# Install directly without virtual environment
pip install pymodbus>=3.6.0 typing-extensions>=4.0.0
git clone https://github.com/YOUR_USERNAME/danfoss-fc102-controller.git
cd danfoss-fc102-controller
python main.py
```

### **Method 4: Windows Quick Start**
```bash
# Download and extract the project
# Double-click run.bat to launch automatically
# OR run manually:
run.bat
```

## 🚀 **Application Interface Guide**

### **📡 Connection Tab**
**What you can do:**
- ✅ Configure TCP connections (IP address, port, timeout settings)
- ✅ Setup RTU connections (COM port, baud rate, parity, data bits)
- ✅ Test connections with ping and connectivity verification
- ✅ Monitor connection status with real-time indicators
- ✅ Auto-reconnect configuration for unstable networks
- ✅ Save connection profiles for quick access
- ✅ View connection statistics and performance metrics

### **🎛️ Control Tab**
**What you can do:**
- ✅ Start/stop FC102 drives with safety confirmations
- ✅ Control speed with real-time reference setting
- ✅ Monitor drive status with visual STW (Status Word) display
- ✅ Manipulate CTW (Control Word) bits individually
- ✅ Emergency stop with immediate response
- ✅ Jog mode for manual positioning
- ✅ Direction control (forward/reverse) with safety interlocks
- ✅ Preset speed buttons for common operations

### **📊 Monitor Tab**
**What you can do:**
- ✅ View real-time parameters (speed, current, voltage, power)
- ✅ Monitor drive temperature and thermal status
- ✅ Display active alarms and warnings with descriptions
- ✅ Create trend charts for historical analysis
- ✅ Export monitoring data to CSV files
- ✅ Set custom refresh rates for optimal performance
- ✅ Configure alarm thresholds and notifications
- ✅ View drive efficiency and power factor calculations

### **🔧 Diagnostics Tab**
**What you can do:**
- ✅ Test data type conversions (INT16, UINT16, INT32, UINT32, FLOAT32)
- ✅ Validate MSB/LSB byte order configurations
- ✅ Scan and discover available Modbus registers
- ✅ Perform bulk read/write operations
- ✅ Analyze raw register data in multiple formats
- ✅ Test communication timing and reliability
- ✅ Validate Modbus frame integrity
- ✅ Generate diagnostic reports for troubleshooting

## ⚙️ **Configuration Examples**

### **Modbus TCP Setup**
```json
{
  "type": "tcp",
  "host": "192.168.1.100",    // FC102 IP address
  "port": 502,                // Standard Modbus port
  "unit_id": 1,               // Modbus device address
  "timeout": 3.0,             // Response timeout in seconds
  "retries": 3,               // Connection retry attempts
  "auto_reconnect": true      // Enable automatic reconnection
}
```

### **Modbus RTU Setup**
```json
{
  "type": "rtu", 
  "port": "COM1",             // Serial port
  "baudrate": 9600,           // Communication speed
  "parity": "E",              // Even parity (FC102 default)
  "databits": 8,              // Data bits
  "stopbits": 1,              // Stop bits
  "unit_id": 1,               // Modbus device address
  "timeout": 3.0              // Response timeout
}
```

### **FC102-Specific Parameters**
The application includes pre-configured access to essential FC102 parameters:

| Parameter | Register | Description | Data Type |
|-----------|----------|-------------|-----------|
| Status Word | 610 | Drive status and state | UINT16 |
| Control Word | 610 | Drive control commands | UINT16 |
| Speed Reference | 203 | Speed setpoint | INT16 |
| Actual Speed | 102 | Current drive speed | INT16 |
| Motor Current | 103 | RMS motor current | UINT16 |
| DC Bus Voltage | 104 | DC link voltage | UINT16 |
| Motor Power | 105 | Actual motor power | INT16 |
| Alarm Word | 611 | Active alarms | UINT16 |

## 🎯 **Getting Started Tutorial**

### **Step 1: First Connection**
1. Launch the application (`python main.py` or `run.bat`)
2. Navigate to the **Connection** tab
3. Choose your connection type (TCP or RTU)
4. Enter your FC102 drive connection details
5. Click **Connect** and verify green status indicator

### **Step 2: Basic Drive Control**
1. Switch to the **Control** tab
2. Verify drive is ready (Status Word shows "Ready")
3. Click **Start** to enable the drive
4. Use the speed slider or input field to set desired speed
5. Monitor real-time feedback in the status display

### **Step 3: Monitor Performance**
1. Open the **Monitor** tab
2. Watch real-time parameter updates
3. Enable data logging to record operation history
4. Set up trend charts for key parameters
5. Configure alarms for critical thresholds

### **Step 4: Advanced Diagnostics**
1. Access the **Diagnostics** tab
2. Run register scanning to discover available parameters
3. Test data type conversions for troubleshooting
4. Use raw data analysis for detailed investigation
5. Export diagnostic reports for documentation

## Project Structure

```
danfoss-fc102-controller/
├── main.py                 # Main application entry point
├── run.bat                 # Windows batch file for easy launching
├── requirements.txt        # Python dependencies
├── test_application.py     # Comprehensive application tests
├── validate_structure.py   # Project structure validator
├── README.md              # This documentation file
├── .venv/                 # Virtual environment (if created)
├── gui/                   # GUI components
│   ├── __init__.py
│   ├── main_window.py     # Main application window with menu system
│   ├── connection_tab.py  # Connection configuration and management
│   ├── control_tab.py     # Drive control interface
│   ├── monitor_tab.py     # Real-time status monitoring
│   └── diagnostics_tab.py # Data type testing and diagnostics
├── modbus/                # Modbus communication layer
│   ├── __init__.py
│   ├── client.py          # Modbus client wrapper (PyModbus 3.x compatible)
│   ├── data_types.py      # Data type conversion utilities
│   └── fc102_registers.py # FC102-specific register definitions
├── config/                # Configuration files
│   ├── __init__.py
│   ├── settings.py        # Application settings management
│   └── fc102_config.json  # Comprehensive FC102 register mappings
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── logging_config.py  # Logging configuration and setup
│   └── validators.py      # Input validation functions
├── docs/                  # Documentation and references
│   └── FC102_REFERENCE.md # Complete FC102 technical reference
└── logs/                  # Application log files (auto-created)
    └── fc102_controller_*.log
```

## � **Documentation & References**

### **Included Documentation**
- **📖 [FC102 Technical Reference](docs/FC102_REFERENCE.md)**: Complete register mappings, parameter definitions, and communication protocols
- **🔧 [API Documentation](docs/)**: Detailed code documentation and examples
- **📋 [Troubleshooting Guide](#-troubleshooting-guide)**: Comprehensive problem-solving reference
- **🚀 [Getting Started Tutorial](#-getting-started-tutorial)**: Step-by-step usage guide

### **FC102 Parameter Quick Reference**
| Function | Parameter | Register | Type | Range |
|----------|-----------|----------|------|-------|
| Start/Stop | Control Word | 610 | UINT16 | Bit 0: Start/Stop |
| Speed Reference | Reference [%] | 611 | INT16 | -100 to +100% |
| Actual Speed | Motor Speed | 102 | INT16 | Motor RPM |
| Drive Status | Status Word | 610 | UINT16 | Status bits |
| Motor Current | Motor Current | 103 | UINT16 | RMS Current |
| Active Alarms | Alarm Word | 661 | UINT16 | Alarm bits |

*See [FC102_REFERENCE.md](docs/FC102_REFERENCE.md) for complete parameter listings and detailed explanations.*

## �🔧 **Troubleshooting Guide**

### **Installation Issues**

**❌ Python Not Found**
```bash
# Solution: Install Python 3.11+ from python.org
# Ensure "Add Python to PATH" is checked during installation
python --version  # Should show Python 3.11 or higher
```

**❌ PyModbus Import Errors**
```bash
# Solution: Install/upgrade PyModbus
pip install --upgrade pymodbus>=3.6.0
python -c "import pymodbus; print(f'PyModbus {pymodbus.__version__} installed')"
```

**❌ tkinter Not Available**
```bash
# Solution: Install tkinter (usually included with Python)
# On Ubuntu/Debian: sudo apt-get install python3-tk
# On CentOS/RHEL: sudo yum install tkinter
python -c "import tkinter; print('tkinter available')"
```

### **Connection Problems**

**❌ TCP Connection Failed**
- ✅ Verify FC102 IP address and network connectivity
- ✅ Check firewall settings (allow port 502)
- ✅ Ensure FC102 Modbus TCP is enabled
- ✅ Try ping test: `ping [FC102_IP_ADDRESS]`
- ✅ Verify Modbus unit ID matches drive configuration

**❌ RTU Connection Issues**
- ✅ Check COM port availability and permissions
- ✅ Verify cable connections and wiring
- ✅ Confirm baud rate, parity, and data bit settings
- ✅ Test with different USB-to-Serial adapters if needed
- ✅ Run as administrator for COM port access

**❌ Communication Timeouts**
- ✅ Increase timeout values in connection settings
- ✅ Check network latency and stability
- ✅ Reduce scan rate for slower connections
- ✅ Verify drive is not busy with other operations

### **Application Errors**

**❌ GUI Not Displaying**
- ✅ Check display scaling settings (Windows)
- ✅ Try running from command line to see error messages
- ✅ Ensure sufficient screen resolution (minimum 1024x768)
- ✅ Update graphics drivers if needed

**❌ Permission Denied Errors**
- ✅ Run as administrator (Windows) or with sudo (Linux)
- ✅ Check file permissions in installation directory
- ✅ Verify write access to logs folder
- ✅ Disable antivirus real-time scanning temporarily

**❌ Data Type Conversion Errors**
- ✅ Verify register data types in [FC102 documentation](docs/FC102_REFERENCE.md)
- ✅ Check byte order settings (MSB/LSB)
- ✅ Use diagnostic tools to examine raw register data
- ✅ Compare with known good values from other tools
- ✅ Reference included FC102 parameter tables for correct scaling

### **Performance Issues**

**❌ Slow Response Times**
- ✅ Reduce monitoring refresh rate
- ✅ Limit number of parameters read simultaneously
- ✅ Check network bandwidth and latency
- ✅ Use TCP instead of RTU for faster communication

**❌ High CPU Usage**
- ✅ Increase refresh intervals in monitor tab
- ✅ Disable unnecessary trending and logging
- ✅ Close unused tabs and features
- ✅ Check for background processes

### **Data Issues**

**❌ Incorrect Parameter Values**
- ✅ Verify scaling factors in FC102 configuration
- ✅ Check unit conversions (RPM, Hz, %, etc.)
- ✅ Compare with FC102 display panel values
- ✅ Use raw data view to examine unprocessed values

**❌ Missing Parameters**
- ✅ Ensure FC102 firmware supports requested parameters
- ✅ Check parameter access levels and permissions
- ✅ Verify parameter numbers in FC102 manual
- ✅ Use register scanning to discover available parameters

### **Testing Your Installation**

**Run Built-in Tests:**
```bash
# Comprehensive application test
python test_application.py

# Project structure validation
python validate_structure.py

# Quick connectivity test
python -c "from modbus.client import ModbusClientWrapper; print('Modbus client ready')"
```

**Manual Verification:**
1. ✅ Application launches without errors
2. ✅ All four tabs are accessible
3. ✅ Connection settings can be configured
4. ✅ Error messages are clear and helpful
5. ✅ Log files are created in logs/ directory

### **Getting Help**

If you encounter issues not covered here:

1. **Check Log Files**: Review `logs/fc102_controller_*.log` for detailed error information
2. **Run Diagnostics**: Use built-in diagnostic tools to identify problems
3. **Test Components**: Run individual test scripts to isolate issues
4. **Documentation**: Consult FC102 manual for parameter-specific questions
5. **Community**: Open GitHub issues for bugs or feature requests

### **Common Error Messages**

| Error | Cause | Solution |
|-------|-------|----------|
| "ModbusException: Unit does not respond" | Wrong unit ID or communication failure | Check unit ID and connection |
| "Connection timeout" | Network/serial communication issue | Check cables, settings, timeouts |
| "Permission denied" | Insufficient file/port permissions | Run as administrator or check permissions |
| "Module not found: pymodbus" | PyModbus not installed | Run `pip install pymodbus>=3.6.0` |
| "tkinter.TclError" | Display/GUI issue | Check display settings and drivers |

## Development

### Key Components

- **ModbusClientWrapper**: Unified interface for TCP/RTU communication
- **DataTypeConverter**: Handles all FC102 data type conversions
- **FC102RegisterMap**: Complete register definitions and validation
- **GUI Tabs**: Modular interface design for different functions

### Adding New Features

1. Extend register definitions in `config/fc102_config.json`
2. Add conversion functions in `modbus/data_types.py`
3. Implement GUI components in appropriate tab files
4. Update tests in `test_application.py`

## License

MIT License - feel free to use, modify, and distribute.

## Support

For issues, questions, or contributions:
1. Check the troubleshooting section above
2. Review the logs in the `logs/` directory
3. Test with the built-in diagnostic tools
4. Verify your FC102 drive configuration matches the application settings

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history and updates.

## Star History

If this project helps you, please consider giving it a ⭐ on GitHub!
