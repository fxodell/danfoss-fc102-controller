# Danfoss VLT HVAC Drive FC102 - Technical Reference

## Overview
This document provides technical reference information for the Danfoss VLT HVAC Drive FC102, specifically for Modbus communication and parameter access.

## FC102 Modbus Implementation

### Connection Parameters
- **Protocol**: Modbus RTU/TCP
- **Default Address**: 1 (configurable 1-247)
- **Baud Rate**: 9600 bps (RTU mode)
- **Parity**: Even
- **Data Bits**: 8
- **Stop Bits**: 1
- **TCP Port**: 502 (standard Modbus TCP)

### Register Map Overview

#### Control and Status Registers
| Parameter | Register | Type | Description | Units | Range |
|-----------|----------|------|-------------|-------|-------|
| 6-10 Status Word | 610 | UINT16 | Drive status information | - | 0-65535 |
| 6-11 Control Word | 610 | UINT16 | Drive control commands | - | 0-65535 |
| 6-12 Reference [%] | 611 | INT16 | Speed reference | % | -100 to 100 |
| 6-13 Reference [Unit] | 612 | INT16 | Speed reference in units | Unit | Depends on unit |

#### Process Data (Group 1)
| Parameter | Register | Type | Description | Units | Range |
|-----------|----------|------|-------------|-------|-------|
| 1-02 Motor Speed [rpm] | 102 | INT16 | Actual motor speed | rpm | -32768 to 32767 |
| 1-03 Motor Current | 103 | UINT16 | RMS motor current | A | 0-65535 |
| 1-04 DC Link Voltage | 104 | UINT16 | DC bus voltage | V | 0-65535 |
| 1-05 Motor Power [kW] | 105 | INT16 | Actual motor power | kW | -32768 to 32767 |
| 1-06 Motor Voltage | 106 | UINT16 | RMS motor voltage | V | 0-65535 |
| 1-07 Frequency [Hz] | 107 | INT16 | Output frequency | Hz | -3276.8 to 3276.7 |

#### Alarm and Warning Information
| Parameter | Register | Type | Description | Units | Range |
|-----------|----------|------|-------------|-------|-------|
| 6-61 Alarm Word | 661 | UINT16 | Active alarms | - | 0-65535 |
| 6-62 Warning Word | 662 | UINT16 | Active warnings | - | 0-65535 |
| 6-63 Extended Status | 663 | UINT16 | Extended status info | - | 0-65535 |

#### Configuration Parameters (Group 2)
| Parameter | Register | Type | Description | Units | Range |
|-----------|----------|------|-------------|-------|-------|
| 2-01 Motor Nominal Speed | 201 | UINT16 | Motor rated speed | rpm | 0-65535 |
| 2-02 Motor Nominal Voltage | 202 | UINT16 | Motor rated voltage | V | 0-65535 |
| 2-03 Motor Nominal Frequency | 203 | UINT16 | Motor rated frequency | Hz | 0-655.35 |
| 2-04 Motor Nominal Current | 204 | UINT16 | Motor rated current | A | 0-655.35 |
| 2-05 Motor Nominal Power | 205 | UINT16 | Motor rated power | kW | 0-655.35 |

## Status Word (6-10) Bit Definitions
| Bit | Name | Description |
|-----|------|-------------|
| 0 | Ready | Drive is ready to operate |
| 1 | Operation Enabled | Drive operation is enabled |
| 2 | Fault Present | Active fault condition |
| 3 | Warning Present | Active warning condition |
| 4 | Drive Running | Drive is currently running |
| 5 | Direction | Rotation direction (0=Forward, 1=Reverse) |
| 6 | Voltage Warning | DC bus voltage warning |
| 7 | Current Limit | Current limit active |
| 8 | Thermal Warning | Motor thermal warning |
| 9 | Speed Limit | Speed limit active |
| 10 | Local Mode | Local control mode active |
| 11 | Remote Mode | Remote control mode active |
| 12-15 | Reserved | Reserved for future use |

## Control Word (6-11) Bit Definitions
| Bit | Name | Description |
|-----|------|-------------|
| 0 | Start/Stop | 0=Stop, 1=Start |
| 1 | Coast/Brake | 0=Coast stop, 1=Brake stop |
| 2 | Enable | Drive enable signal |
| 3 | Fault Reset | Reset active faults |
| 4 | Direction | 0=Forward, 1=Reverse |
| 5 | Jog Forward | Jog in forward direction |
| 6 | Jog Reverse | Jog in reverse direction |
| 7 | Reserved | Reserved |
| 8 | Quick Stop | Quick stop command |
| 9 | Preset Speed 1 | Activate preset speed 1 |
| 10 | Preset Speed 2 | Activate preset speed 2 |
| 11 | Preset Speed 3 | Activate preset speed 3 |
| 12-15 | Reserved | Reserved for future use |

## Common Alarm Codes
| Code | Description | Possible Causes |
|------|-------------|-----------------|
| 1 | Overcurrent | Motor overload, short circuit, wrong motor data |
| 2 | Overvoltage | High supply voltage, regenerative load |
| 3 | Undervoltage | Low supply voltage, power loss |
| 4 | Overtemperature | High ambient temperature, blocked cooling |
| 5 | Motor Overtemperature | Motor thermal protection activated |
| 6 | Communication Loss | Modbus communication timeout |
| 7 | Parameter Error | Invalid parameter setting |
| 8 | Speed Feedback | Speed feedback signal error |

## Data Type Information

### Scaling Factors
- **Speed**: 1 LSB = 1 rpm
- **Current**: 1 LSB = 0.01 A
- **Voltage**: 1 LSB = 1 V
- **Power**: 1 LSB = 0.1 kW
- **Frequency**: 1 LSB = 0.1 Hz
- **Percentage**: 1 LSB = 0.1%

### Byte Order
- **Default**: Big Endian (MSB first)
- **Alternative**: Little Endian (configurable in some parameters)

## Communication Timing
- **Response Time**: < 50ms typical
- **Scan Rate**: Maximum 10 Hz for continuous polling
- **Timeout**: 3 seconds recommended
- **Retry Count**: 3 attempts recommended

## Application Notes

### Starting the Drive
1. Ensure Status Word bit 0 (Ready) is set
2. Set Control Word bit 2 (Enable) = 1
3. Set speed reference (parameter 6-12 or 6-13)
4. Set Control Word bit 0 (Start) = 1
5. Monitor Status Word bit 4 (Running) for confirmation

### Stopping the Drive
1. Set Control Word bit 0 (Start) = 0
2. Monitor Status Word bit 4 (Running) = 0 for confirmation
3. Optionally set Control Word bit 2 (Enable) = 0

### Speed Control
- Use parameter 6-12 for percentage reference (-100% to +100%)
- Use parameter 6-13 for unit-based reference (depends on configured unit)
- Positive values = forward direction
- Negative values = reverse direction

### Fault Handling
1. Read Status Word bit 2 to detect fault condition
2. Read Alarm Word (6-61) to identify specific fault
3. Correct the fault condition
4. Set Control Word bit 3 (Fault Reset) = 1 briefly
5. Verify Status Word bit 2 = 0 (fault cleared)

## References
- Danfoss VLT HVAC Drive FC 102 Design Guide
- Danfoss VLT HVAC Drive FC 102 Operating Instructions
- Modbus Application Protocol Specification v1.1b3
- Modbus over Serial Line Specification and Implementation Guide v1.02

## Notes
This reference is based on standard FC102 firmware. Some parameters may vary depending on:
- Firmware version
- Application-specific configurations
- Custom parameter sets
- Option card installations

Always consult the official Danfoss documentation for your specific drive configuration.
