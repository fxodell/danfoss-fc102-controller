#!/usr/bin/env python3
"""
Test PyModbus installation and imports
"""

import sys
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path}")

try:
    import pymodbus
    print(f"PyModbus version: {pymodbus.__version__}")
    print(f"PyModbus path: {pymodbus.__file__}")
    
    # Test client imports
    try:
        from pymodbus.client import ModbusTcpClient, ModbusSerialClient
        print("✓ Successfully imported from pymodbus.client")
    except ImportError as e:
        print(f"✗ Failed to import from pymodbus.client: {e}")
        
        try:
            from pymodbus.client.sync import ModbusTcpClient, ModbusSerialClient
            print("✓ Successfully imported from pymodbus.client.sync")
        except ImportError as e2:
            print(f"✗ Failed to import from pymodbus.client.sync: {e2}")
    
except ImportError as e:
    print(f"✗ Failed to import pymodbus: {e}")

print("Test completed.")
