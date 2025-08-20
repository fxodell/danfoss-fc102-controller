"""
FC102 Register Definitions and Utilities
Provides register mappings and utilities specific to Danfoss VLT HVAC Drive FC102
"""

import json
import os
import logging
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum

class RegisterType(Enum):
    """Register type enumeration"""
    READ_ONLY = "read_only"
    READ_WRITE = "read_write"
    WRITE_ONLY = "write_only"

class DataFormat(Enum):
    """Data format enumeration"""
    UINT16 = "uint16"
    INT16 = "int16"
    UINT32 = "uint32"
    INT32 = "int32"
    FLOAT32 = "float32"
    STRING = "string"
    BITFIELD = "bitfield"
    BCD = "bcd"

@dataclass
class RegisterInfo:
    """Register information structure"""
    parameter: str
    register: int
    description: str
    type: RegisterType
    data_format: DataFormat
    unit: Optional[str] = None
    scale: Optional[float] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    values: Optional[Dict[int, str]] = None
    bits: Optional[Dict[int, str]] = None
    readonly: bool = False

class FC102Registers:
    """FC102 register definitions and utilities"""
    
    def __init__(self, config_file: str = "config/fc102_config.json"):
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        self.registers = {}
        self.parameter_map = {}
        self.load_register_definitions()
    
    def load_register_definitions(self):
        """Load register definitions from configuration file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                
                self._parse_register_config(config)
                self.logger.info(f"Loaded {len(self.registers)} register definitions")
            else:
                self.logger.warning(f"Config file not found: {self.config_file}")
                self._load_default_registers()
                
        except Exception as e:
            self.logger.error(f"Error loading register definitions: {e}")
            self._load_default_registers()
    
    def _parse_register_config(self, config: Dict[str, Any]):
        """Parse register configuration and create RegisterInfo objects"""
        # Parse status registers
        for name, reg_config in config.get('status_registers', {}).items():
            register_info = self._create_register_info(name, reg_config, RegisterType.READ_ONLY)
            if register_info:
                self.registers[register_info.register] = register_info
                self.parameter_map[register_info.parameter] = register_info
        
        # Parse operational registers
        for name, reg_config in config.get('operational_registers', {}).items():
            register_info = self._create_register_info(name, reg_config, RegisterType.READ_WRITE)
            if register_info:
                self.registers[register_info.register] = register_info
                self.parameter_map[register_info.parameter] = register_info
        
        # Parse read-only registers
        for name, reg_config in config.get('read_only_registers', {}).items():
            register_info = self._create_register_info(name, reg_config, RegisterType.READ_ONLY)
            if register_info:
                self.registers[register_info.register] = register_info
                self.parameter_map[register_info.parameter] = register_info
    
    def _create_register_info(self, name: str, config: Dict[str, Any], 
                             default_type: RegisterType) -> Optional[RegisterInfo]:
        """Create RegisterInfo object from configuration"""
        try:
            # Determine data format
            data_format = DataFormat.UINT16  # Default
            if config.get('bits'):
                data_format = DataFormat.BITFIELD
            elif config.get('type') == 'string':
                data_format = DataFormat.STRING
            elif config.get('scale') is not None:
                if config.get('type') == 'int16':
                    data_format = DataFormat.INT16
                else:
                    data_format = DataFormat.UINT16
            
            return RegisterInfo(
                parameter=config['parameter'],
                register=config['register'],
                description=config['description'],
                type=default_type,
                data_format=data_format,
                unit=config.get('unit'),
                scale=config.get('scale'),
                min_value=config.get('min'),
                max_value=config.get('max'),
                values=config.get('values'),
                bits=config.get('bits'),
                readonly=config.get('readonly', default_type == RegisterType.READ_ONLY)
            )
            
        except KeyError as e:
            self.logger.error(f"Missing required field in register config {name}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error creating register info for {name}: {e}")
            return None
    
    def _load_default_registers(self):
        """Load basic default register definitions"""
        # Essential registers for basic operation
        defaults = [
            {
                'name': 'status_word',
                'parameter': '6-10',
                'register': 610,
                'description': 'Status Word (STW)',
                'type': RegisterType.READ_ONLY,
                'data_format': DataFormat.BITFIELD,
                'bits': {
                    0: 'Ready',
                    1: 'Operation Enabled',
                    2: 'Fault Present',
                    3: 'Warning Present',
                    4: 'Drive Running'
                }
            },
            {
                'name': 'control_word',
                'parameter': '6-11',
                'register': 611,
                'description': 'Control Word (CTW)',
                'type': RegisterType.READ_WRITE,
                'data_format': DataFormat.BITFIELD,
                'bits': {
                    0: 'Start',
                    1: 'Coast Stop',
                    2: 'Quick Stop',
                    3: 'Hold Frequency',
                    4: 'Ramp Stop',
                    10: 'Reset Fault',
                    14: 'Bus Control'
                }
            },
            {
                'name': 'actual_frequency',
                'parameter': '16-00',
                'register': 1600,
                'description': 'Actual Output Frequency',
                'type': RegisterType.READ_ONLY,
                'data_format': DataFormat.UINT16,
                'unit': 'Hz',
                'scale': 0.01
            },
            {
                'name': 'reference_frequency',
                'parameter': '3-41',
                'register': 341,
                'description': 'Reference Frequency',
                'type': RegisterType.READ_WRITE,
                'data_format': DataFormat.UINT16,
                'unit': 'Hz',
                'scale': 0.01
            }
        ]
        
        for reg_def in defaults:
            register_info = RegisterInfo(
                parameter=reg_def['parameter'],
                register=reg_def['register'],
                description=reg_def['description'],
                type=reg_def['type'],
                data_format=reg_def['data_format'],
                unit=reg_def.get('unit'),
                scale=reg_def.get('scale'),
                bits=reg_def.get('bits')
            )
            
            self.registers[register_info.register] = register_info
            self.parameter_map[register_info.parameter] = register_info
    
    def get_register_info(self, register: int) -> Optional[RegisterInfo]:
        """Get register information by register address"""
        return self.registers.get(register)
    
    def get_register_by_parameter(self, parameter: str) -> Optional[RegisterInfo]:
        """Get register information by parameter number"""
        return self.parameter_map.get(parameter)
    
    def get_all_registers(self) -> Dict[int, RegisterInfo]:
        """Get all register definitions"""
        return self.registers.copy()
    
    def get_registers_by_type(self, register_type: RegisterType) -> Dict[int, RegisterInfo]:
        """Get registers filtered by type"""
        return {addr: info for addr, info in self.registers.items() 
                if info.type == register_type}
    
    def get_status_registers(self) -> Dict[int, RegisterInfo]:
        """Get status/monitoring registers"""
        return {addr: info for addr, info in self.registers.items() 
                if info.type == RegisterType.READ_ONLY}
    
    def get_control_registers(self) -> Dict[int, RegisterInfo]:
        """Get control/configuration registers"""
        return {addr: info for addr, info in self.registers.items() 
                if info.type == RegisterType.READ_WRITE}
    
    def is_register_valid(self, register: int) -> bool:
        """Check if register address is valid"""
        return register in self.registers
    
    def is_register_writable(self, register: int) -> bool:
        """Check if register is writable"""
        reg_info = self.get_register_info(register)
        return reg_info is not None and not reg_info.readonly
    
    def format_register_value(self, register: int, raw_value: int) -> str:
        """Format register value for display"""
        reg_info = self.get_register_info(register)
        if not reg_info:
            return str(raw_value)
        
        try:
            if reg_info.data_format == DataFormat.BITFIELD:
                return f"0x{raw_value:04X}"
            elif reg_info.scale is not None:
                scaled_value = raw_value * reg_info.scale
                if reg_info.unit:
                    return f"{scaled_value:.2f} {reg_info.unit}"
                else:
                    return f"{scaled_value:.2f}"
            elif reg_info.values and raw_value in reg_info.values:
                return reg_info.values[raw_value]
            else:
                return str(raw_value)
                
        except Exception as e:
            self.logger.error(f"Error formatting register {register} value {raw_value}: {e}")
            return str(raw_value)
    
    def parse_register_value(self, register: int, input_value: str) -> Optional[int]:
        """Parse input value for register writing"""
        reg_info = self.get_register_info(register)
        if not reg_info:
            try:
                return int(input_value)
            except ValueError:
                return None
        
        try:
            # Handle hex input
            if input_value.lower().startswith('0x'):
                return int(input_value, 16)
            
            # Handle scaled values
            if reg_info.scale is not None:
                float_value = float(input_value)
                return int(round(float_value / reg_info.scale))
            
            # Handle enumerated values
            if reg_info.values:
                # Try to find by value name
                for val, name in reg_info.values.items():
                    if name.lower() == input_value.lower():
                        return val
            
            # Default to integer
            return int(input_value)
            
        except (ValueError, TypeError):
            return None
    
    def validate_register_value(self, register: int, value: int) -> Tuple[bool, str]:
        """Validate register value against constraints"""
        reg_info = self.get_register_info(register)
        if not reg_info:
            # Basic validation for unknown registers
            if 0 <= value <= 65535:
                return True, ""
            else:
                return False, "Value must be between 0 and 65535"
        
        # Check basic range
        if value < 0 or value > 65535:
            return False, "Value must be between 0 and 65535"
        
        # Check scaled range if applicable
        if reg_info.scale is not None:
            scaled_value = value * reg_info.scale
            
            if reg_info.min_value is not None and scaled_value < reg_info.min_value:
                return False, f"Value must be >= {reg_info.min_value} {reg_info.unit or ''}"
            
            if reg_info.max_value is not None and scaled_value > reg_info.max_value:
                return False, f"Value must be <= {reg_info.max_value} {reg_info.unit or ''}"
        
        # Check enumerated values
        if reg_info.values and value not in reg_info.values:
            valid_values = ', '.join(f"{k}: {v}" for k, v in reg_info.values.items())
            return False, f"Invalid value. Valid values: {valid_values}"
        
        return True, ""
    
    def get_register_description(self, register: int) -> str:
        """Get human-readable register description"""
        reg_info = self.get_register_info(register)
        if reg_info:
            return f"{reg_info.parameter}: {reg_info.description}"
        else:
            return f"Register {register}: Unknown"
    
    def decode_status_bits(self, register: int, value: int) -> Dict[str, bool]:
        """Decode bitfield register value to individual bits"""
        reg_info = self.get_register_info(register)
        if not reg_info or not reg_info.bits:
            return {}
        
        bit_states = {}
        for bit_num, bit_name in reg_info.bits.items():
            bit_states[bit_name] = bool(value & (1 << int(bit_num)))
        
        return bit_states
    
    def encode_control_bits(self, register: int, bit_states: Dict[str, bool]) -> int:
        """Encode individual bit states to register value"""
        reg_info = self.get_register_info(register)
        if not reg_info or not reg_info.bits:
            return 0
        
        value = 0
        for bit_num, bit_name in reg_info.bits.items():
            if bit_states.get(bit_name, False):
                value |= (1 << int(bit_num))
        
        return value
    
    def get_register_ranges(self) -> List[Tuple[int, int, str]]:
        """Get register ranges for scanning"""
        ranges = []
        
        # Group consecutive registers
        sorted_registers = sorted(self.registers.keys())
        if not sorted_registers:
            return ranges
        
        start = sorted_registers[0]
        end = start
        current_type = self.registers[start].type.value
        
        for reg in sorted_registers[1:]:
            reg_type = self.registers[reg].type.value
            
            if reg == end + 1 and reg_type == current_type:
                end = reg  # Extend current range
            else:
                ranges.append((start, end, current_type))
                start = reg
                end = reg
                current_type = reg_type
        
        # Add final range
        ranges.append((start, end, current_type))
        
        return ranges
    
    def search_registers(self, search_term: str) -> List[RegisterInfo]:
        """Search registers by description or parameter"""
        search_term = search_term.lower()
        results = []
        
        for reg_info in self.registers.values():
            if (search_term in reg_info.description.lower() or 
                search_term in reg_info.parameter.lower()):
                results.append(reg_info)
        
        return results

# Global register manager instance
_register_manager: Optional[FC102Registers] = None

def get_register_manager() -> FC102Registers:
    """Get global register manager instance"""
    global _register_manager
    if _register_manager is None:
        _register_manager = FC102Registers()
    return _register_manager
