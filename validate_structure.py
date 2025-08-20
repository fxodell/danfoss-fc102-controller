#!/usr/bin/env python3
"""
Project Structure Validator for Danfoss FC102 Controller
Checks that all required files and directories are present
"""

import os
import sys

def check_file_structure():
    """Check that all required files and directories exist"""
    print("Checking project structure...")
    
    required_files = [
        "main.py",
        "requirements.txt",
        "README.md",
        "run.bat",
        "config/__init__.py",
        "config/settings.py", 
        "config/fc102_config.json",
        "gui/__init__.py",
        "gui/main_window.py",
        "gui/connection_tab.py", 
        "gui/control_tab.py",
        "gui/monitor_tab.py",
        "gui/diagnostics_tab.py",
        "modbus/__init__.py",
        "modbus/client.py",
        "modbus/data_types.py",
        "modbus/fc102_registers.py",
        "utils/__init__.py",
        "utils/logging_config.py",
        "utils/validators.py"
    ]
    
    required_dirs = [
        "config",
        "gui", 
        "modbus",
        "utils",
        "logs",
        ".venv"
    ]
    
    missing_files = []
    missing_dirs = []
    
    # Check directories
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ Directory: {directory}")
        else:
            print(f"✗ Missing directory: {directory}")
            missing_dirs.append(directory)
    
    # Check files
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ File: {file_path}")
        else:
            print(f"✗ Missing file: {file_path}")
            missing_files.append(file_path)
    
    return len(missing_files) == 0 and len(missing_dirs) == 0

def main():
    """Main validation function"""
    print("Danfoss FC102 Controller - Structure Validation")
    print("=" * 50)
    
    if check_file_structure():
        print("\n🎉 Project structure is complete!")
        return 0
    else:
        print("\n❌ Project structure has missing components.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
