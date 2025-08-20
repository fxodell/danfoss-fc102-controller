"""
Modbus Client Wrapper for PyModbus FC102 Controller
Provides a unified interface for Modbus TCP and RTU communication
"""

import logging
from typing import Optional, Dict, Any, Union

# Import PyModbus clients - compatible with multiple versions
try:
    # Try modern pymodbus (v3.x+) import structure
    from pymodbus.client import ModbusTcpClient, ModbusSerialClient
except ImportError:
    try:
        # Fallback for pymodbus v2.x
        from pymodbus.client.sync import ModbusTcpClient, ModbusSerialClient
    except ImportError:
        # Final fallback - raise a clear error
        raise ImportError(
            "Cannot import PyModbus clients. Please install pymodbus>=3.0.0 or check your installation."
        )

# Import exceptions
try:
    from pymodbus.exceptions import ModbusException, ConnectionException
except ImportError:
    # Fallback for older versions
    ModbusException = Exception
    ConnectionException = Exception

# Import response types
try:
    from pymodbus.pdu import ExceptionResponse
except ImportError:
    # Create a fallback class for older versions
    class ExceptionResponse:
        def __init__(self):
            self.exception_code = 0

class ModbusClientWrapper:
    """Wrapper for PyModbus client with enhanced error handling and logging"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Modbus client wrapper
        
        Args:
            config: Configuration dictionary containing connection parameters
        """
        self.config = config
        self.client = None
        self.logger = logging.getLogger(__name__)
        self.connected = False
        
        # Create appropriate client based on type
        self._create_client()
    
    def _create_client(self):
        """Create the appropriate Modbus client based on configuration"""
        conn_type = self.config.get('type', 'tcp').lower()
        
        try:
            if conn_type == 'tcp':
                self.client = ModbusTcpClient(
                    host=self.config.get('host', 'localhost'),
                    port=self.config.get('port', 502),
                    timeout=self.config.get('timeout', 3.0),
                    retries=self.config.get('retries', 3),
                    retry_on_empty=True
                )
                self.logger.info(f"Created TCP client for {self.config.get('host')}:{self.config.get('port')}")
                
            elif conn_type == 'rtu':
                self.client = ModbusSerialClient(
                    method='rtu',
                    port=self.config.get('port', 'COM1'),
                    baudrate=self.config.get('baudrate', 9600),
                    parity=self.config.get('parity', 'E'),
                    databits=self.config.get('databits', 8),
                    stopbits=self.config.get('stopbits', 1),
                    timeout=self.config.get('timeout', 3.0),
                    retries=self.config.get('retries', 3)
                )
                self.logger.info(f"Created RTU client for {self.config.get('port')}")
                
            else:
                raise ValueError(f"Unsupported connection type: {conn_type}")
                
        except Exception as e:
            self.logger.error(f"Failed to create Modbus client: {e}")
            raise
    
    def connect(self) -> bool:
        """
        Connect to the Modbus device
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            if not self.client:
                self._create_client()
            
            self.connected = self.client.connect()
            
            if self.connected:
                self.logger.info("Successfully connected to Modbus device")
                
                # Test connection with a simple read
                # Try to read device identification if supported
                try:
                    self.read_holding_registers(0, 1)  # Simple test read
                except:
                    pass  # Don't fail connection for test read failure
                    
            else:
                self.logger.error("Failed to connect to Modbus device")
                
            return self.connected
            
        except Exception as e:
            self.logger.error(f"Connection error: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Disconnect from the Modbus device"""
        try:
            if self.client and self.connected:
                self.client.close()
                self.connected = False
                self.logger.info("Disconnected from Modbus device")
        except Exception as e:
            self.logger.error(f"Disconnect error: {e}")
    
    def is_connected(self) -> bool:
        """
        Check if client is connected
        
        Returns:
            bool: True if connected, False otherwise
        """
        return self.connected and self.client is not None
    
    def read_holding_registers(self, address: int, count: int, unit_id: Optional[int] = None):
        """
        Read holding registers
        
        Args:
            address: Starting register address
            count: Number of registers to read
            unit_id: Modbus unit ID (optional, uses config default)
            
        Returns:
            Register values or None on error
        """
        if not self.is_connected():
            self.logger.error("Cannot read registers - not connected")
            return None
        
        try:
            unit = unit_id or self.config.get('unit_id', 1)
            result = self.client.read_holding_registers(address, count=count, device_id=unit)
            
            if isinstance(result, ExceptionResponse):
                self.logger.error(f"Modbus exception reading registers {address}-{address+count-1}: {result}")
                return None
            
            # Check if result has error attribute (different in v3.x)
            if hasattr(result, 'isError') and result.isError():
                self.logger.error(f"Error reading registers {address}-{address+count-1}: {result}")
                return None
            elif hasattr(result, 'exception_code'):
                self.logger.error(f"Exception reading registers {address}-{address+count-1}: {result.exception_code}")
                return None
            
            self.logger.debug(f"Successfully read {count} registers from address {address}")
            return result
            
        except Exception as e:
            self.logger.error(f"Exception reading registers {address}-{address+count-1}: {e}")
            return None
    
    def write_register(self, address: int, value: int, unit_id: Optional[int] = None):
        """
        Write single holding register
        
        Args:
            address: Register address
            value: Value to write
            unit_id: Modbus unit ID (optional, uses config default)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.is_connected():
            self.logger.error("Cannot write register - not connected")
            return False
        
        try:
            unit = unit_id or self.config.get('unit_id', 1)
            result = self.client.write_register(address, value, device_id=unit)
            
            if isinstance(result, ExceptionResponse):
                self.logger.error(f"Modbus exception writing register {address}: {result}")
                return False
            
            # Check if result has error attribute (different in v3.x)
            if hasattr(result, 'isError') and result.isError():
                self.logger.error(f"Error writing register {address}: {result}")
                return False
            elif hasattr(result, 'exception_code'):
                self.logger.error(f"Exception writing register {address}: {result.exception_code}")
                return False
            
            self.logger.debug(f"Successfully wrote value {value} to register {address}")
            return True
            
        except Exception as e:
            self.logger.error(f"Exception writing register {address}: {e}")
            return False
    
    def write_registers(self, address: int, values: list, unit_id: Optional[int] = None):
        """
        Write multiple holding registers
        
        Args:
            address: Starting register address
            values: List of values to write
            unit_id: Modbus unit ID (optional, uses config default)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.is_connected():
            self.logger.error("Cannot write registers - not connected")
            return False
        
        try:
            unit = unit_id or self.config.get('unit_id', 1)
            result = self.client.write_registers(address, values, device_id=unit)
            
            if isinstance(result, ExceptionResponse):
                self.logger.error(f"Modbus exception writing registers {address}-{address+len(values)-1}: {result}")
                return False
            
            # Check if result has error attribute (different in v3.x)
            if hasattr(result, 'isError') and result.isError():
                self.logger.error(f"Error writing registers {address}-{address+len(values)-1}: {result}")
                return False
            elif hasattr(result, 'exception_code'):
                self.logger.error(f"Exception writing registers {address}-{address+len(values)-1}: {result.exception_code}")
                return False
            
            self.logger.debug(f"Successfully wrote {len(values)} registers starting at address {address}")
            return True
            
        except Exception as e:
            self.logger.error(f"Exception writing registers {address}-{address+len(values)-1}: {e}")
            return False
    
    def read_coils(self, address: int, count: int, unit_id: Optional[int] = None):
        """
        Read coils
        
        Args:
            address: Starting coil address
            count: Number of coils to read
            unit_id: Modbus unit ID (optional, uses config default)
            
        Returns:
            Coil values or None on error
        """
        if not self.is_connected():
            self.logger.error("Cannot read coils - not connected")
            return None
        
        try:
            unit = unit_id or self.config.get('unit_id', 1)
            result = self.client.read_coils(address, count=count, device_id=unit)
            
            if isinstance(result, ExceptionResponse):
                self.logger.error(f"Modbus exception reading coils {address}-{address+count-1}: {result}")
                return None
            
            # Check if result has error attribute (different in v3.x)
            if hasattr(result, 'isError') and result.isError():
                self.logger.error(f"Error reading coils {address}-{address+count-1}: {result}")
                return None
            elif hasattr(result, 'exception_code'):
                self.logger.error(f"Exception reading coils {address}-{address+count-1}: {result.exception_code}")
                return None
            
            self.logger.debug(f"Successfully read {count} coils from address {address}")
            return result
            
        except Exception as e:
            self.logger.error(f"Exception reading coils {address}-{address+count-1}: {e}")
            return None
    
    def write_coil(self, address: int, value: bool, unit_id: Optional[int] = None):
        """
        Write single coil
        
        Args:
            address: Coil address
            value: Value to write (True/False)
            unit_id: Modbus unit ID (optional, uses config default)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.is_connected():
            self.logger.error("Cannot write coil - not connected")
            return False
        
        try:
            unit = unit_id or self.config.get('unit_id', 1)
            result = self.client.write_coil(address, value, device_id=unit)
            
            if isinstance(result, ExceptionResponse):
                self.logger.error(f"Modbus exception writing coil {address}: {result}")
                return False
            
            # Check if result has error attribute (different in v3.x)
            if hasattr(result, 'isError') and result.isError():
                self.logger.error(f"Error writing coil {address}: {result}")
                return False
            elif hasattr(result, 'exception_code'):
                self.logger.error(f"Exception writing coil {address}: {result.exception_code}")
                return False
            
            self.logger.debug(f"Successfully wrote value {value} to coil {address}")
            return True
            
        except Exception as e:
            self.logger.error(f"Exception writing coil {address}: {e}")
            return False
    
    def get_client_info(self) -> Dict[str, Any]:
        """
        Get client configuration information
        
        Returns:
            Dictionary with client configuration details
        """
        info = {
            'type': self.config.get('type', 'unknown'),
            'connected': self.connected,
            'unit_id': self.config.get('unit_id', 1),
            'timeout': self.config.get('timeout', 3.0),
            'retries': self.config.get('retries', 3)
        }
        
        if self.config.get('type') == 'tcp':
            info.update({
                'host': self.config.get('host', 'localhost'),
                'port': self.config.get('port', 502)
            })
        elif self.config.get('type') == 'rtu':
            info.update({
                'port': self.config.get('port', 'COM1'),
                'baudrate': self.config.get('baudrate', 9600),
                'parity': self.config.get('parity', 'E'),
                'databits': self.config.get('databits', 8),
                'stopbits': self.config.get('stopbits', 1)
            })
        
        return info
