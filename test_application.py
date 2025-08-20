#!/usr/bin/env python3
"""
Test script to verify the Danfoss FC102 Controller application
Checks all major components without launching the GUI
"""

import sys
import os
import importlib

def test_imports():
    """Test all critical imports"""
    print("Testing imports...")
    
    try:
        # Test standard library imports
        import tkinter as tk
        import logging
        import json
        print("✓ Standard library imports successful")
        
        # Test PyModbus imports
        from pymodbus.client import ModbusTcpClient, ModbusSerialClient
        print("✓ PyModbus imports successful")
        
        # Test application module imports
        from modbus.client import ModbusClientWrapper
        from modbus.data_types import DataTypeConverter
        from modbus.fc102_registers import FC102RegisterMap
        print("✓ Modbus module imports successful")
        
        from gui.main_window import MainWindow
        from gui.connection_tab import ConnectionTab
        from gui.control_tab import ControlTab
        from gui.monitor_tab import MonitorTab
        from gui.diagnostics_tab import DiagnosticsTab
        print("✓ GUI module imports successful")
        
        from utils.logging_config import setup_logging
        from utils.validators import validate_ip_address, validate_port
        print("✓ Utils module imports successful")
        
        from config.settings import load_config, save_config
        print("✓ Config module imports successful")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def test_configuration():
    """Test configuration files"""
    print("\nTesting configuration...")
    
    try:
        # Test config file exists and is valid JSON
        config_file = "config/fc102_config.json"
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            print("✓ FC102 configuration file valid")
        else:
            print("✗ FC102 configuration file missing")
            return False
            
        # Test that key sections exist
        required_sections = ['drive_info', 'status_registers', 'control_registers', 'parameter_registers']
        for section in required_sections:
            if section in config_data:
                print(f"✓ Configuration section '{section}' present")
            else:
                print(f"✗ Configuration section '{section}' missing")
                return False
                
        return True
        
    except json.JSONDecodeError as e:
        print(f"✗ Configuration JSON error: {e}")
        return False
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False

def test_modbus_client():
    """Test Modbus client creation"""
    print("\nTesting Modbus client...")
    
    try:
        from modbus.client import ModbusClientWrapper
        
        # Test TCP client creation
        tcp_config = {
            'type': 'tcp',
            'host': '127.0.0.1',
            'port': 502,
            'unit_id': 1,
            'timeout': 3.0
        }
        tcp_client = ModbusClientWrapper(tcp_config)
        print("✓ TCP client creation successful")
        
        # Test RTU client creation
        rtu_config = {
            'type': 'rtu',
            'port': 'COM1',
            'baudrate': 9600,
            'unit_id': 1,
            'timeout': 3.0
        }
        rtu_client = ModbusClientWrapper(rtu_config)
        print("✓ RTU client creation successful")
        
        return True
        
    except Exception as e:
        print(f"✗ Modbus client error: {e}")
        return False

def test_data_types():
    """Test data type conversion utilities"""
    print("\nTesting data type conversions...")
    
    try:
        from modbus.data_types import DataTypeConverter
        
        converter = DataTypeConverter()
        
        # Test basic conversions
        test_value = 12345
        
        # Test INT16 conversion
        int16_result = converter.to_int16(test_value)
        print(f"✓ INT16 conversion: {test_value} -> {int16_result}")
        
        # Test UINT16 conversion
        uint16_result = converter.to_uint16(test_value)
        print(f"✓ UINT16 conversion: {test_value} -> {uint16_result}")
        
        # Test FLOAT32 conversion
        float_bytes = [0x42, 0x48, 0x00, 0x00]  # 50.0 in IEEE 754
        float32_result = converter.bytes_to_float32(float_bytes)
        print(f"✓ FLOAT32 conversion: {float_bytes} -> {float32_result}")
        
        return True
        
    except Exception as e:
        print(f"✗ Data type conversion error: {e}")
        return False

def test_logging():
    """Test logging configuration"""
    print("\nTesting logging...")
    
    try:
        from utils.logging_config import setup_logging
        
        # Setup logging
        setup_logging()
        
        # Test logging
        logger = logging.getLogger("test")
        logger.info("Test log message")
        print("✓ Logging setup successful")
        
        # Check if log file exists
        log_dir = "logs"
        if os.path.exists(log_dir) and os.listdir(log_dir):
            print("✓ Log files created successfully")
        else:
            print("✗ Log files not found")
            return False
            
        return True
        
    except Exception as e:
        print(f"✗ Logging error: {e}")
        return False

def main():
    """Run all tests"""
    print("Danfoss FC102 Controller - Application Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_configuration,
        test_modbus_client,
        test_data_types,
        test_logging
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Application is ready for deployment.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
