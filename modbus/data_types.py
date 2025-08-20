"""
Data type conversion utilities for PyModbus FC102 Controller
Handles conversion between raw register values and engineering units
"""

import struct
import logging
from typing import Union, List, Tuple, Optional
from enum import Enum

class ByteOrder(Enum):
    """Byte order enumeration for multi-register values"""
    BIG_ENDIAN = "big_endian"      # High register first (ABCD)
    LITTLE_ENDIAN = "little_endian"  # Low register first (DCBA)
    BIG_ENDIAN_SWAP = "big_endian_swap"    # High register first, bytes swapped (BADC)
    LITTLE_ENDIAN_SWAP = "little_endian_swap"  # Low register first, bytes swapped (CDAB)

class DataConverter:
    """Data type conversion utilities"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    # Single register conversions
    
    def uint16_to_int(self, value: int) -> int:
        """Convert uint16 to signed int16"""
        return value if value < 32768 else value - 65536
    
    def int_to_uint16(self, value: int) -> int:
        """Convert signed int to uint16"""
        return value if value >= 0 else value + 65536
    
    def uint16_to_float_scaled(self, value: int, scale: float) -> float:
        """Convert uint16 to scaled float value"""
        return value * scale
    
    def float_to_uint16_scaled(self, value: float, scale: float) -> int:
        """Convert scaled float to uint16"""
        return int(round(value / scale))
    
    def uint16_to_bcd(self, value: int) -> str:
        """Convert uint16 to BCD string"""
        try:
            digits = []
            for i in range(4):
                digit = (value >> (12 - i * 4)) & 0xF
                if digit > 9:
                    return None  # Invalid BCD
                digits.append(str(digit))
            return ''.join(digits)
        except:
            return None
    
    def bcd_to_uint16(self, bcd_str: str) -> Optional[int]:
        """Convert BCD string to uint16"""
        try:
            if len(bcd_str) != 4 or not bcd_str.isdigit():
                return None
            
            value = 0
            for i, digit in enumerate(bcd_str):
                digit_val = int(digit)
                if digit_val > 9:
                    return None
                value |= digit_val << (12 - i * 4)
            
            return value
        except:
            return None
    
    def uint16_to_ascii(self, value: int) -> str:
        """Convert uint16 to ASCII characters"""
        try:
            char1 = chr((value >> 8) & 0xFF)
            char2 = chr(value & 0xFF)
            
            # Replace non-printable characters
            if not (32 <= ord(char1) <= 126):
                char1 = '.'
            if not (32 <= ord(char2) <= 126):
                char2 = '.'
            
            return char1 + char2
        except:
            return '..'
    
    def ascii_to_uint16(self, chars: str) -> int:
        """Convert 2 ASCII characters to uint16"""
        if len(chars) >= 2:
            return (ord(chars[0]) << 8) | ord(chars[1])
        elif len(chars) == 1:
            return ord(chars[0]) << 8
        else:
            return 0
    
    def swap_bytes(self, value: int) -> int:
        """Swap bytes in a 16-bit value"""
        return ((value & 0xFF) << 8) | ((value & 0xFF00) >> 8)
    
    # Multi-register conversions
    
    def registers_to_uint32(self, high_reg: int, low_reg: int, 
                           byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> int:
        """Convert two registers to uint32"""
        if byte_order == ByteOrder.BIG_ENDIAN:
            return (high_reg << 16) | low_reg
        elif byte_order == ByteOrder.LITTLE_ENDIAN:
            return (low_reg << 16) | high_reg
        elif byte_order == ByteOrder.BIG_ENDIAN_SWAP:
            high_swapped = self.swap_bytes(high_reg)
            low_swapped = self.swap_bytes(low_reg)
            return (high_swapped << 16) | low_swapped
        elif byte_order == ByteOrder.LITTLE_ENDIAN_SWAP:
            high_swapped = self.swap_bytes(high_reg)
            low_swapped = self.swap_bytes(low_reg)
            return (low_swapped << 16) | high_swapped
        else:
            raise ValueError(f"Unknown byte order: {byte_order}")
    
    def uint32_to_registers(self, value: int, 
                           byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> Tuple[int, int]:
        """Convert uint32 to two registers"""
        high_reg = (value >> 16) & 0xFFFF
        low_reg = value & 0xFFFF
        
        if byte_order == ByteOrder.BIG_ENDIAN:
            return high_reg, low_reg
        elif byte_order == ByteOrder.LITTLE_ENDIAN:
            return low_reg, high_reg
        elif byte_order == ByteOrder.BIG_ENDIAN_SWAP:
            return self.swap_bytes(high_reg), self.swap_bytes(low_reg)
        elif byte_order == ByteOrder.LITTLE_ENDIAN_SWAP:
            return self.swap_bytes(low_reg), self.swap_bytes(high_reg)
        else:
            raise ValueError(f"Unknown byte order: {byte_order}")
    
    def registers_to_int32(self, high_reg: int, low_reg: int, 
                          byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> int:
        """Convert two registers to signed int32"""
        uint32_val = self.registers_to_uint32(high_reg, low_reg, byte_order)
        return uint32_val if uint32_val < 2147483648 else uint32_val - 4294967296
    
    def int32_to_registers(self, value: int, 
                          byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> Tuple[int, int]:
        """Convert signed int32 to two registers"""
        uint32_val = value if value >= 0 else value + 4294967296
        return self.uint32_to_registers(uint32_val, byte_order)
    
    def registers_to_float32(self, high_reg: int, low_reg: int, 
                            byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> float:
        """Convert two registers to IEEE 754 float32"""
        uint32_val = self.registers_to_uint32(high_reg, low_reg, byte_order)
        
        try:
            # Pack as uint32, unpack as float
            packed = struct.pack('>I', uint32_val)  # Big endian uint32
            return struct.unpack('>f', packed)[0]   # Big endian float
        except:
            return float('nan')
    
    def float32_to_registers(self, value: float, 
                            byte_order: ByteOrder = ByteOrder.BIG_ENDIAN) -> Tuple[int, int]:
        """Convert IEEE 754 float32 to two registers"""
        try:
            # Pack as float, unpack as uint32
            packed = struct.pack('>f', value)       # Big endian float
            uint32_val = struct.unpack('>I', packed)[0]  # Big endian uint32
            return self.uint32_to_registers(uint32_val, byte_order)
        except:
            return 0, 0
    
    def registers_to_string(self, registers: List[int], encoding: str = 'ascii') -> str:
        """Convert list of registers to string"""
        try:
            chars = []
            for reg in registers:
                chars.append(chr((reg >> 8) & 0xFF))
                chars.append(chr(reg & 0xFF))
            
            # Join and strip null characters
            result = ''.join(chars).rstrip('\x00')
            
            # Replace non-printable characters
            printable = ''
            for char in result:
                if 32 <= ord(char) <= 126:
                    printable += char
                else:
                    printable += '.'
            
            return printable
        except:
            return ''
    
    def string_to_registers(self, text: str, num_registers: int) -> List[int]:
        """Convert string to list of registers"""
        registers = []
        
        # Pad or truncate to fit exact number of registers
        padded_text = text.ljust(num_registers * 2, '\x00')[:num_registers * 2]
        
        for i in range(0, len(padded_text), 2):
            char1 = ord(padded_text[i]) if i < len(padded_text) else 0
            char2 = ord(padded_text[i + 1]) if i + 1 < len(padded_text) else 0
            
            register_value = (char1 << 8) | char2
            registers.append(register_value)
        
        return registers
    
    # FC102 specific conversions
    
    def fc102_frequency_to_register(self, frequency_hz: float) -> int:
        """Convert frequency in Hz to FC102 register value"""
        # FC102 uses 0.01 Hz resolution
        return int(round(frequency_hz * 100))
    
    def fc102_register_to_frequency(self, register_value: int) -> float:
        """Convert FC102 register value to frequency in Hz"""
        return register_value / 100.0
    
    def fc102_current_to_register(self, current_a: float) -> int:
        """Convert current in Amperes to FC102 register value"""
        # FC102 uses 0.01 A resolution
        return int(round(current_a * 100))
    
    def fc102_register_to_current(self, register_value: int) -> float:
        """Convert FC102 register value to current in Amperes"""
        return register_value / 100.0
    
    def fc102_voltage_to_register(self, voltage_v: float) -> int:
        """Convert voltage in Volts to FC102 register value"""
        # FC102 uses 0.1 V resolution
        return int(round(voltage_v * 10))
    
    def fc102_register_to_voltage(self, register_value: int) -> float:
        """Convert FC102 register value to voltage in Volts"""
        return register_value / 10.0
    
    def fc102_temperature_to_register(self, temp_c: float) -> int:
        """Convert temperature in Celsius to FC102 register value"""
        # FC102 uses 0.1 °C resolution
        return int(round(temp_c * 10))
    
    def fc102_register_to_temperature(self, register_value: int) -> float:
        """Convert FC102 register value to temperature in Celsius"""
        return register_value / 10.0
    
    def fc102_power_to_register(self, power_kw: float) -> int:
        """Convert power in kW to FC102 register value"""
        # FC102 uses 0.01 kW resolution
        return int(round(power_kw * 100))
    
    def fc102_register_to_power(self, register_value: int) -> float:
        """Convert FC102 register value to power in kW"""
        return register_value / 100.0
    
    def fc102_torque_to_register(self, torque_percent: float) -> int:
        """Convert torque percentage to FC102 register value"""
        # FC102 uses 0.1% resolution
        return int(round(torque_percent * 10))
    
    def fc102_register_to_torque(self, register_value: int) -> float:
        """Convert FC102 register value to torque percentage"""
        return register_value / 10.0
    
    def fc102_time_to_register(self, time_s: float) -> int:
        """Convert time in seconds to FC102 register value"""
        # FC102 uses 0.1 s resolution
        return int(round(time_s * 10))
    
    def fc102_register_to_time(self, register_value: int) -> float:
        """Convert FC102 register value to time in seconds"""
        return register_value / 10.0
    
    # Status and control word utilities
    
    def decode_status_word(self, stw_value: int) -> dict:
        """Decode FC102 Status Word bits"""
        return {
            'ready': bool(stw_value & (1 << 0)),
            'operation_enabled': bool(stw_value & (1 << 1)),
            'fault_present': bool(stw_value & (1 << 2)),
            'warning_present': bool(stw_value & (1 << 3)),
            'drive_running': bool(stw_value & (1 << 4)),
            'direction': bool(stw_value & (1 << 5)),
            'voltage_warning': bool(stw_value & (1 << 6)),
            'current_limit': bool(stw_value & (1 << 7)),
            'thermal_warning': bool(stw_value & (1 << 8)),
            'local_operation': bool(stw_value & (1 << 10))
        }
    
    def encode_control_word(self, start: bool = False, coast_stop: bool = False,
                           quick_stop: bool = False, hold_frequency: bool = False,
                           ramp_stop: bool = False, reset_fault: bool = False,
                           bus_control: bool = True) -> int:
        """Encode FC102 Control Word from individual bits"""
        ctw_value = 0
        
        if start:
            ctw_value |= (1 << 0)
        if coast_stop:
            ctw_value |= (1 << 1)
        if quick_stop:
            ctw_value |= (1 << 2)
        if hold_frequency:
            ctw_value |= (1 << 3)
        if ramp_stop:
            ctw_value |= (1 << 4)
        if reset_fault:
            ctw_value |= (1 << 10)
        if bus_control:
            ctw_value |= (1 << 14)
        
        return ctw_value
    
    def decode_control_word(self, ctw_value: int) -> dict:
        """Decode FC102 Control Word bits"""
        return {
            'start': bool(ctw_value & (1 << 0)),
            'coast_stop': bool(ctw_value & (1 << 1)),
            'quick_stop': bool(ctw_value & (1 << 2)),
            'hold_frequency': bool(ctw_value & (1 << 3)),
            'ramp_stop': bool(ctw_value & (1 << 4)),
            'reset_fault': bool(ctw_value & (1 << 10)),
            'bus_control': bool(ctw_value & (1 << 14))
        }
    
    # Utility functions
    
    def try_all_interpretations(self, registers: List[int]) -> dict:
        """Try all possible data type interpretations for register values"""
        interpretations = {}
        
        if len(registers) >= 1:
            reg = registers[0]
            interpretations['uint16'] = reg
            interpretations['int16'] = self.uint16_to_int(reg)
            interpretations['uint16_swapped'] = self.swap_bytes(reg)
            interpretations['int16_swapped'] = self.uint16_to_int(self.swap_bytes(reg))
            interpretations['bcd'] = self.uint16_to_bcd(reg)
            interpretations['ascii'] = self.uint16_to_ascii(reg)
            interpretations['binary'] = f"{reg:016b}"
        
        if len(registers) >= 2:
            high_reg, low_reg = registers[0], registers[1]
            
            for byte_order in ByteOrder:
                try:
                    uint32_val = self.registers_to_uint32(high_reg, low_reg, byte_order)
                    int32_val = self.registers_to_int32(high_reg, low_reg, byte_order)
                    float32_val = self.registers_to_float32(high_reg, low_reg, byte_order)
                    
                    interpretations[f'uint32_{byte_order.value}'] = uint32_val
                    interpretations[f'int32_{byte_order.value}'] = int32_val
                    
                    if not (float32_val != float32_val):  # Check for NaN
                        interpretations[f'float32_{byte_order.value}'] = float32_val
                        
                except:
                    pass
        
        if len(registers) >= 1:
            string_val = self.registers_to_string(registers)
            if string_val:
                interpretations['string'] = string_val
        
        return interpretations

# Global converter instance
_converter_instance: Optional[DataConverter] = None

def get_converter() -> DataConverter:
    """Get global data converter instance"""
    global _converter_instance
    if _converter_instance is None:
        _converter_instance = DataConverter()
    return _converter_instance
