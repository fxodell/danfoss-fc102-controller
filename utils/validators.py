"""
Input validators for Danfoss FC102 Controller
"""

import re
from typing import Union, Tuple, Optional

def validate_ip_address(ip: str) -> Tuple[bool, str]:
    """
    Validate IP address format
    
    Args:
        ip: IP address string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Basic IP regex
        ip_pattern = r'^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$'
        match = re.match(ip_pattern, ip.strip())
        
        if not match:
            return False, "Invalid IP address format"
        
        # Check each octet
        for octet in match.groups():
            num = int(octet)
            if num > 255:
                return False, f"IP octet {num} is greater than 255"
        
        return True, ""
        
    except Exception as e:
        return False, f"IP validation error: {str(e)}"

def validate_port(port: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate network port number
    
    Args:
        port: Port number as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        port_num = int(port)
        
        if port_num < 1 or port_num > 65535:
            return False, "Port must be between 1 and 65535"
        
        # Check for reserved ports
        if port_num < 1024:
            return True, f"Warning: Port {port_num} is in reserved range (< 1024)"
        
        return True, ""
        
    except ValueError:
        return False, "Port must be a valid number"
    except Exception as e:
        return False, f"Port validation error: {str(e)}"

def validate_modbus_address(address: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate Modbus register address
    
    Args:
        address: Register address as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        addr_num = int(address)
        
        if addr_num < 0 or addr_num > 65535:
            return False, "Modbus address must be between 0 and 65535"
        
        return True, ""
        
    except ValueError:
        return False, "Address must be a valid number"
    except Exception as e:
        return False, f"Address validation error: {str(e)}"

def validate_unit_id(unit_id: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate Modbus unit ID
    
    Args:
        unit_id: Unit ID as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        unit_num = int(unit_id)
        
        if unit_num < 1 or unit_num > 247:
            return False, "Unit ID must be between 1 and 247"
        
        return True, ""
        
    except ValueError:
        return False, "Unit ID must be a valid number"
    except Exception as e:
        return False, f"Unit ID validation error: {str(e)}"

def validate_serial_port(port: str) -> Tuple[bool, str]:
    """
    Validate serial port name
    
    Args:
        port: Serial port name (e.g., COM1, /dev/ttyUSB0)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        port = port.strip()
        
        if not port:
            return False, "Serial port cannot be empty"
        
        # Windows COM port pattern
        if re.match(r'^COM\d+$', port.upper()):
            return True, ""
        
        # Linux/Unix serial port patterns
        if re.match(r'^/dev/tty(USB|ACM|S)\d+$', port):
            return True, ""
        
        # Generic validation - allow any non-empty string
        if len(port) > 0:
            return True, f"Warning: {port} is not a standard serial port name"
        
        return False, "Invalid serial port format"
        
    except Exception as e:
        return False, f"Serial port validation error: {str(e)}"

def validate_baud_rate(baud_rate: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate serial baud rate
    
    Args:
        baud_rate: Baud rate as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        baud_num = int(baud_rate)
        
        # Common baud rates
        standard_rates = [
            300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 28800, 
            38400, 57600, 76800, 115200, 230400, 460800, 921600
        ]
        
        if baud_num in standard_rates:
            return True, ""
        
        # Allow other rates but warn
        if baud_num > 0:
            return True, f"Warning: {baud_num} is not a standard baud rate"
        
        return False, "Baud rate must be positive"
        
    except ValueError:
        return False, "Baud rate must be a valid number"
    except Exception as e:
        return False, f"Baud rate validation error: {str(e)}"

def validate_timeout(timeout: Union[str, float]) -> Tuple[bool, str]:
    """
    Validate timeout value
    
    Args:
        timeout: Timeout in seconds as string or float
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        timeout_num = float(timeout)
        
        if timeout_num <= 0:
            return False, "Timeout must be greater than 0"
        
        if timeout_num > 300:  # 5 minutes max
            return False, "Timeout cannot exceed 300 seconds"
        
        if timeout_num < 0.1:
            return True, "Warning: Very short timeout may cause communication issues"
        
        return True, ""
        
    except ValueError:
        return False, "Timeout must be a valid number"
    except Exception as e:
        return False, f"Timeout validation error: {str(e)}"

def validate_register_count(count: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate register count for read/write operations
    
    Args:
        count: Number of registers as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        count_num = int(count)
        
        if count_num <= 0:
            return False, "Register count must be greater than 0"
        
        if count_num > 125:  # Modbus limit
            return False, "Register count cannot exceed 125"
        
        return True, ""
        
    except ValueError:
        return False, "Count must be a valid number"
    except Exception as e:
        return False, f"Count validation error: {str(e)}"

def validate_register_value(value: Union[str, int]) -> Tuple[bool, str]:
    """
    Validate register value for write operations
    
    Args:
        value: Register value as string or int
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Handle hex input
        if isinstance(value, str) and value.strip().lower().startswith('0x'):
            value_num = int(value.strip(), 16)
        else:
            value_num = int(value)
        
        if value_num < 0 or value_num > 65535:
            return False, "Register value must be between 0 and 65535"
        
        return True, ""
        
    except ValueError:
        return False, "Value must be a valid number (decimal or hex with 0x prefix)"
    except Exception as e:
        return False, f"Value validation error: {str(e)}"

def validate_frequency(frequency: Union[str, float]) -> Tuple[bool, str]:
    """
    Validate frequency value for drive control
    
    Args:
        frequency: Frequency in Hz as string or float
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        freq_num = float(frequency)
        
        if freq_num < 0:
            return False, "Frequency cannot be negative"
        
        if freq_num > 400:  # Typical VFD maximum
            return False, "Frequency cannot exceed 400 Hz"
        
        return True, ""
        
    except ValueError:
        return False, "Frequency must be a valid number"
    except Exception as e:
        return False, f"Frequency validation error: {str(e)}"

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file operations
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    sanitized = filename
    
    for char in invalid_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Ensure not empty
    if not sanitized:
        sanitized = "unnamed_file"
    
    # Limit length
    if len(sanitized) > 255:
        sanitized = sanitized[:255]
    
    return sanitized

# Dictionary of all validators for easy access
VALIDATORS = {
    'ip_address': validate_ip_address,
    'port': validate_port,
    'modbus_address': validate_modbus_address,
    'unit_id': validate_unit_id,
    'serial_port': validate_serial_port,
    'baud_rate': validate_baud_rate,
    'timeout': validate_timeout,
    'register_count': validate_register_count,
    'register_value': validate_register_value,
    'frequency': validate_frequency
}
