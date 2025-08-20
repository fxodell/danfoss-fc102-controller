"""
Diagnostics Tab for Danfoss FC102 Controller
Provides data type testing, byte order troubleshooting, and register scanning
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
import struct
import threading
import time

class DiagnosticsTab:
    """Diagnostics tab for data type testing and troubleshooting"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__)
        self.modbus_client = None
        self.scan_active = False
        self.scan_thread = None
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        
        self.logger.info("Diagnostics tab initialized")
    
    def create_widgets(self):
        """Create all widgets for the diagnostics tab"""
        # Main container with padding
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create notebook for diagnostic tools
        self.diag_notebook = ttk.Notebook(main_frame)
        self.diag_notebook.pack(fill='both', expand=True)
        
        # Data type testing tab
        self.create_data_type_tab()
        
        # Register scanner tab
        self.create_register_scanner_tab()
        
        # Byte order testing tab
        self.create_byte_order_tab()
        
        # Communication testing tab
        self.create_comm_test_tab()
    
    def create_data_type_tab(self):
        """Create data type testing tab"""
        dt_frame = ttk.Frame(self.diag_notebook)
        self.diag_notebook.add(dt_frame, text="Data Types")
        
        # Single register testing
        single_frame = ttk.LabelFrame(dt_frame, text="Single Register Testing", padding=10)
        single_frame.pack(fill='x', pady=(10, 5))
        
        # Register input
        input_frame = ttk.Frame(single_frame)
        input_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(input_frame, text="Register Address:", width=15).pack(side='left')
        self.single_reg_addr = tk.StringVar(value="610")
        ttk.Entry(input_frame, textvariable=self.single_reg_addr, width=10).pack(side='left', padx=5)
        
        ttk.Button(input_frame, text="Read Register", 
                  command=self.read_single_register).pack(side='left', padx=10)
        
        # Results display
        results_frame = ttk.Frame(single_frame)
        results_frame.pack(fill='x')
        
        # Raw value
        ttk.Label(results_frame, text="Raw Value:", width=15).pack(side='left')
        self.raw_value_var = tk.StringVar(value="---")
        ttk.Label(results_frame, textvariable=self.raw_value_var, 
                 font=("Courier", 10)).pack(side='left', padx=5)
        
        # Data type interpretations
        interp_frame = ttk.LabelFrame(dt_frame, text="Data Type Interpretations", padding=10)
        interp_frame.pack(fill='both', expand=True, pady=5)
        
        # Create interpretation display
        self.create_interpretation_display(interp_frame)
        
        # Multi-register testing
        multi_frame = ttk.LabelFrame(dt_frame, text="Multi-Register Testing", padding=10)
        multi_frame.pack(fill='x', pady=5)
        
        # Multi-register controls
        multi_input_frame = ttk.Frame(multi_frame)
        multi_input_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(multi_input_frame, text="Start Address:", width=15).pack(side='left')
        self.multi_start_addr = tk.StringVar(value="610")
        ttk.Entry(multi_input_frame, textvariable=self.multi_start_addr, width=10).pack(side='left', padx=5)
        
        ttk.Label(multi_input_frame, text="Count:", width=8).pack(side='left', padx=(10, 0))
        self.multi_count = tk.StringVar(value="2")
        ttk.Entry(multi_input_frame, textvariable=self.multi_count, width=8).pack(side='left', padx=5)
        
        ttk.Button(multi_input_frame, text="Read Registers", 
                  command=self.read_multi_registers).pack(side='left', padx=10)
        
        # Multi-register results
        self.multi_results = tk.Text(multi_frame, height=6, wrap='word', font=('Courier', 9))
        multi_scroll = ttk.Scrollbar(multi_frame, orient='vertical', command=self.multi_results.yview)
        self.multi_results.configure(yscrollcommand=multi_scroll.set)
        
        self.multi_results.pack(side='left', fill='both', expand=True)
        multi_scroll.pack(side='right', fill='y')
    
    def create_interpretation_display(self, parent):
        """Create data type interpretation display"""
        # Create frame for interpretations
        interp_display_frame = ttk.Frame(parent)
        interp_display_frame.pack(fill='both', expand=True)
        
        # Left column - Integer types
        left_frame = ttk.Frame(interp_display_frame)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        ttk.Label(left_frame, text="Integer Types:", font=('Arial', 10, 'bold')).pack(anchor='w')
        
        self.interpretations = {}
        
        # Integer interpretations
        int_types = [
            ('uint16', 'Unsigned 16-bit'),
            ('int16', 'Signed 16-bit'),
            ('uint16_swap', 'Unsigned 16-bit (Swapped)'),
            ('int16_swap', 'Signed 16-bit (Swapped)'),
        ]
        
        for type_key, type_name in int_types:
            frame = ttk.Frame(left_frame)
            frame.pack(fill='x', pady=1)
            ttk.Label(frame, text=f"{type_name}:", width=20).pack(side='left')
            var = tk.StringVar(value="---")
            self.interpretations[type_key] = var
            ttk.Label(frame, textvariable=var, font=('Courier', 9)).pack(side='left')
        
        # Right column - Other types
        right_frame = ttk.Frame(interp_display_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        ttk.Label(right_frame, text="Other Types:", font=('Arial', 10, 'bold')).pack(anchor='w')
        
        # Binary and bit interpretations
        other_types = [
            ('binary', 'Binary'),
            ('bcd', 'BCD'),
            ('ascii', 'ASCII (2 chars)'),
            ('float_check', 'Float Candidate Check'),
        ]
        
        for type_key, type_name in other_types:
            frame = ttk.Frame(right_frame)
            frame.pack(fill='x', pady=1)
            ttk.Label(frame, text=f"{type_name}:", width=20).pack(side='left')
            var = tk.StringVar(value="---")
            self.interpretations[type_key] = var
            ttk.Label(frame, textvariable=var, font=('Courier', 9)).pack(side='left')
        
        # Bit breakdown
        bit_frame = ttk.Frame(parent)
        bit_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(bit_frame, text="Bit Breakdown:", font=('Arial', 10, 'bold')).pack(anchor='w')
        self.bit_breakdown_var = tk.StringVar(value="---")
        ttk.Label(bit_frame, textvariable=self.bit_breakdown_var, 
                 font=('Courier', 9)).pack(anchor='w')
    
    def create_register_scanner_tab(self):
        """Create register scanner tab"""
        scanner_frame = ttk.Frame(self.diag_notebook)
        self.diag_notebook.add(scanner_frame, text="Register Scanner")
        
        # Scanner controls
        controls_frame = ttk.LabelFrame(scanner_frame, text="Scanner Controls", padding=10)
        controls_frame.pack(fill='x', pady=(10, 5))
        
        # Scan range
        range_frame = ttk.Frame(controls_frame)
        range_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(range_frame, text="Start Address:", width=15).pack(side='left')
        self.scan_start = tk.StringVar(value="0")
        ttk.Entry(range_frame, textvariable=self.scan_start, width=10).pack(side='left', padx=5)
        
        ttk.Label(range_frame, text="End Address:", width=12).pack(side='left', padx=(10, 0))
        self.scan_end = tk.StringVar(value="100")
        ttk.Entry(range_frame, textvariable=self.scan_end, width=10).pack(side='left', padx=5)
        
        ttk.Label(range_frame, text="Step:", width=8).pack(side='left', padx=(10, 0))
        self.scan_step = tk.StringVar(value="1")
        ttk.Entry(range_frame, textvariable=self.scan_step, width=8).pack(side='left', padx=5)
        
        # Control buttons
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(fill='x')
        
        self.start_scan_btn = ttk.Button(button_frame, text="Start Scan", 
                                       command=self.start_register_scan)
        self.start_scan_btn.pack(side='left', padx=(0, 10))
        
        self.stop_scan_btn = ttk.Button(button_frame, text="Stop Scan", 
                                      command=self.stop_register_scan, state='disabled')
        self.stop_scan_btn.pack(side='left', padx=(0, 10))
        
        ttk.Button(button_frame, text="Export Results", 
                  command=self.export_scan_results).pack(side='left', padx=(0, 20))
        
        # Scan options
        options_frame = ttk.Frame(button_frame)
        options_frame.pack(side='right')
        
        self.scan_valid_only = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Valid registers only", 
                       variable=self.scan_valid_only).pack(side='left', padx=5)
        
        self.scan_delay = tk.StringVar(value="0.1")
        ttk.Label(options_frame, text="Delay:").pack(side='left', padx=(10, 0))
        ttk.Entry(options_frame, textvariable=self.scan_delay, width=8).pack(side='left', padx=5)
        ttk.Label(options_frame, text="s").pack(side='left')
        
        # Scan results
        results_frame = ttk.LabelFrame(scanner_frame, text="Scan Results", padding=10)
        results_frame.pack(fill='both', expand=True, pady=5)
        
        # Progress bar
        self.scan_progress = ttk.Progressbar(results_frame, mode='determinate')
        self.scan_progress.pack(fill='x', pady=(0, 10))
        
        # Results tree
        self.scan_tree = ttk.Treeview(results_frame, columns=('Address', 'Value', 'Hex', 'Type'), 
                                     show='headings', height=15)
        
        self.scan_tree.heading('Address', text='Address')
        self.scan_tree.heading('Value', text='Value')
        self.scan_tree.heading('Hex', text='Hex')
        self.scan_tree.heading('Type', text='Likely Type')
        
        self.scan_tree.column('Address', width=100)
        self.scan_tree.column('Value', width=100)
        self.scan_tree.column('Hex', width=100)
        self.scan_tree.column('Type', width=150)
        
        scan_tree_scroll = ttk.Scrollbar(results_frame, orient='vertical', command=self.scan_tree.yview)
        self.scan_tree.configure(yscrollcommand=scan_tree_scroll.set)
        
        self.scan_tree.pack(side='left', fill='both', expand=True)
        scan_tree_scroll.pack(side='right', fill='y')
    
    def create_byte_order_tab(self):
        """Create byte order testing tab"""
        bo_frame = ttk.Frame(self.diag_notebook)
        self.diag_notebook.add(bo_frame, text="Byte Order")
        
        # Byte order testing controls
        controls_frame = ttk.LabelFrame(bo_frame, text="Byte Order Testing", padding=10)
        controls_frame.pack(fill='x', pady=(10, 5))
        
        # Register inputs for multi-register values
        input_frame = ttk.Frame(controls_frame)
        input_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(input_frame, text="First Register:", width=15).pack(side='left')
        self.bo_reg1 = tk.StringVar(value="610")
        ttk.Entry(input_frame, textvariable=self.bo_reg1, width=10).pack(side='left', padx=5)
        
        ttk.Label(input_frame, text="Second Register:", width=15).pack(side='left', padx=(10, 0))
        self.bo_reg2 = tk.StringVar(value="611")
        ttk.Entry(input_frame, textvariable=self.bo_reg2, width=10).pack(side='left', padx=5)
        
        ttk.Button(input_frame, text="Test Byte Order", 
                  command=self.test_byte_order).pack(side='left', padx=10)
        
        # Byte order results
        results_frame = ttk.LabelFrame(bo_frame, text="Byte Order Test Results", padding=10)
        results_frame.pack(fill='both', expand=True, pady=5)
        
        # Create results display
        self.bo_results = tk.Text(results_frame, wrap='word', font=('Courier', 10))
        bo_scroll = ttk.Scrollbar(results_frame, orient='vertical', command=self.bo_results.yview)
        self.bo_results.configure(yscrollcommand=bo_scroll.set)
        
        self.bo_results.pack(side='left', fill='both', expand=True)
        bo_scroll.pack(side='right', fill='y')
        
        # Insert explanatory text
        explanation = """
Byte Order Testing - for 32-bit values across two 16-bit registers:

This tool reads two consecutive registers and shows how to interpret them as 32-bit values
with different byte orders (endianness):

1. Big Endian (High-Low): First register contains high 16 bits
2. Little Endian (Low-High): First register contains low 16 bits
3. Word Swap: Swap the order of the 16-bit words
4. Byte Swap: Swap bytes within each 16-bit word

Select two registers and click "Test Byte Order" to see all interpretations.
        """
        self.bo_results.insert(tk.END, explanation)
    
    def create_comm_test_tab(self):
        """Create communication testing tab"""
        comm_frame = ttk.Frame(self.diag_notebook)
        self.diag_notebook.add(comm_frame, text="Comm Test")
        
        # Communication test controls
        test_frame = ttk.LabelFrame(comm_frame, text="Communication Tests", padding=10)
        test_frame.pack(fill='x', pady=(10, 5))
        
        # Test buttons
        button_frame = ttk.Frame(test_frame)
        button_frame.pack(fill='x')
        
        ttk.Button(button_frame, text="Connection Test", 
                  command=self.test_connection).pack(side='left', padx=(0, 10))
        ttk.Button(button_frame, text="Read Test", 
                  command=self.test_read_speed).pack(side='left', padx=(0, 10))
        ttk.Button(button_frame, text="Write Test", 
                  command=self.test_write_speed).pack(side='left', padx=(0, 10))
        ttk.Button(button_frame, text="Response Time", 
                  command=self.test_response_time).pack(side='left', padx=(0, 10))
        
        # Test results
        results_frame = ttk.LabelFrame(comm_frame, text="Test Results", padding=10)
        results_frame.pack(fill='both', expand=True, pady=5)
        
        self.comm_results = tk.Text(results_frame, wrap='word', font=('Courier', 10))
        comm_scroll = ttk.Scrollbar(results_frame, orient='vertical', command=self.comm_results.yview)
        self.comm_results.configure(yscrollcommand=comm_scroll.set)
        
        self.comm_results.pack(side='left', fill='both', expand=True)
        comm_scroll.pack(side='right', fill='y')
    
    def set_modbus_client(self, client):
        """Set the modbus client reference"""
        self.modbus_client = client
        
        if client is None:
            self.stop_register_scan()
    
    def read_single_register(self):
        """Read and interpret a single register"""
        if not self.check_connection():
            return
        
        try:
            addr = int(self.single_reg_addr.get())
            result = self.modbus_client.read_holding_registers(addr, 1)
            
            if result and not result.isError():
                raw_value = result.registers[0]
                self.raw_value_var.set(f"{raw_value} (0x{raw_value:04X})")
                
                # Update all interpretations
                self.update_interpretations(raw_value)
                
            else:
                self.raw_value_var.set("READ ERROR")
                self.clear_interpretations()
                
        except ValueError:
            messagebox.showerror("Invalid Address", "Please enter a valid register address")
        except Exception as e:
            self.logger.error(f"Read single register error: {e}")
            messagebox.showerror("Read Error", f"Error reading register: {str(e)}")
    
    def update_interpretations(self, value):
        """Update data type interpretations for a value"""
        # Unsigned 16-bit
        self.interpretations['uint16'].set(str(value))
        
        # Signed 16-bit
        signed_val = value if value < 32768 else value - 65536
        self.interpretations['int16'].set(str(signed_val))
        
        # Byte-swapped versions
        swapped = ((value & 0xFF) << 8) | ((value & 0xFF00) >> 8)
        self.interpretations['uint16_swap'].set(str(swapped))
        
        signed_swap = swapped if swapped < 32768 else swapped - 65536
        self.interpretations['int16_swap'].set(str(signed_swap))
        
        # Binary representation
        self.interpretations['binary'].set(f"{value:016b}")
        
        # BCD interpretation
        try:
            bcd_str = f"{(value >> 12) & 0xF}{(value >> 8) & 0xF}{(value >> 4) & 0xF}{value & 0xF}"
            if all(c in '0123456789' for c in bcd_str):
                self.interpretations['bcd'].set(bcd_str)
            else:
                self.interpretations['bcd'].set("Invalid BCD")
        except:
            self.interpretations['bcd'].set("Invalid BCD")
        
        # ASCII interpretation
        try:
            char1 = chr((value >> 8) & 0xFF) if 32 <= (value >> 8) & 0xFF <= 126 else '.'
            char2 = chr(value & 0xFF) if 32 <= (value & 0xFF) <= 126 else '.'
            self.interpretations['ascii'].set(f"'{char1}{char2}'")
        except:
            self.interpretations['ascii'].set("Non-ASCII")
        
        # Float candidate check
        if 0x3F80 <= value <= 0x4F7F or 0xBF80 <= value <= 0xCF7F:
            self.interpretations['float_check'].set("Possible float high word")
        elif value == 0x0000:
            self.interpretations['float_check'].set("Possible float low word (zero)")
        else:
            self.interpretations['float_check'].set("Unlikely float component")
        
        # Bit breakdown
        bit_str = ""
        for i in range(15, -1, -1):
            if i in [15, 11, 7, 3]:
                bit_str += " "
            bit_str += "1" if (value & (1 << i)) else "0"
        
        # Add bit meanings for common registers
        addr = int(self.single_reg_addr.get())
        if addr == 610:  # Status Word
            bit_meanings = "\nSTW: Ready(0) OpEn(1) Fault(2) Warn(3) Run(4)"
            bit_str += bit_meanings
        elif addr == 611:  # Control Word
            bit_meanings = "\nCTW: Start(0) Coast(1) Quick(2) Hold(3) Ramp(4) Reset(10) Bus(14)"
            bit_str += bit_meanings
        
        self.bit_breakdown_var.set(bit_str)
    
    def clear_interpretations(self):
        """Clear all interpretation displays"""
        for var in self.interpretations.values():
            var.set("---")
        self.bit_breakdown_var.set("---")
    
    def read_multi_registers(self):
        """Read and interpret multiple registers"""
        if not self.check_connection():
            return
        
        try:
            start_addr = int(self.multi_start_addr.get())
            count = int(self.multi_count.get())
            
            if count > 20:
                messagebox.showwarning("Too Many Registers", "Maximum 20 registers allowed")
                return
            
            result = self.modbus_client.read_holding_registers(start_addr, count)
            
            if result and not result.isError():
                self.multi_results.delete(1.0, tk.END)
                
                # Display individual registers
                self.multi_results.insert(tk.END, f"Reading {count} registers from {start_addr}:\n\n")
                
                for i, value in enumerate(result.registers):
                    addr = start_addr + i
                    self.multi_results.insert(tk.END, 
                        f"Reg {addr:4d}: {value:5d} (0x{value:04X}) {value:016b}\n")
                
                # If we have 2 registers, show 32-bit interpretations
                if count >= 2:
                    self.multi_results.insert(tk.END, "\n32-bit interpretations:\n")
                    
                    for i in range(count - 1):
                        high_reg = result.registers[i]
                        low_reg = result.registers[i + 1]
                        
                        # Big endian (high-low)
                        big_endian = (high_reg << 16) | low_reg
                        # Little endian (low-high)  
                        little_endian = (low_reg << 16) | high_reg
                        
                        self.multi_results.insert(tk.END, 
                            f"Regs {start_addr + i}-{start_addr + i + 1}:\n")
                        self.multi_results.insert(tk.END, 
                            f"  Big Endian:    {big_endian:10d} (0x{big_endian:08X})\n")
                        self.multi_results.insert(tk.END, 
                            f"  Little Endian: {little_endian:10d} (0x{little_endian:08X})\n")
                        
                        # Try float interpretation
                        try:
                            float_be = struct.unpack('>f', struct.pack('>I', big_endian))[0]
                            float_le = struct.unpack('<f', struct.pack('<I', little_endian))[0]
                            
                            if -1e6 < float_be < 1e6:
                                self.multi_results.insert(tk.END, 
                                    f"  Float BE:      {float_be:.6f}\n")
                            if -1e6 < float_le < 1e6:
                                self.multi_results.insert(tk.END, 
                                    f"  Float LE:      {float_le:.6f}\n")
                        except:
                            pass
                        
                        self.multi_results.insert(tk.END, "\n")
                
            else:
                self.multi_results.delete(1.0, tk.END)
                self.multi_results.insert(tk.END, "ERROR: Failed to read registers")
                
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers")
        except Exception as e:
            self.logger.error(f"Read multi registers error: {e}")
            messagebox.showerror("Read Error", f"Error reading registers: {str(e)}")
    
    def start_register_scan(self):
        """Start register scanning"""
        if not self.check_connection():
            return
        
        try:
            start = int(self.scan_start.get())
            end = int(self.scan_end.get())
            step = int(self.scan_step.get())
            
            if start >= end or step <= 0:
                messagebox.showerror("Invalid Range", "Please check scan range and step")
                return
            
            # Clear previous results
            for item in self.scan_tree.get_children():
                self.scan_tree.delete(item)
            
            # Start scan thread
            self.scan_active = True
            self.scan_thread = threading.Thread(target=self._scan_loop, args=(start, end, step))
            self.scan_thread.daemon = True
            self.scan_thread.start()
            
            # Update UI
            self.start_scan_btn.config(state='disabled')
            self.stop_scan_btn.config(state='normal')
            
            # Setup progress bar
            total_regs = (end - start) // step + 1
            self.scan_progress.config(maximum=total_regs, value=0)
            
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers")
    
    def _scan_loop(self):
        """Register scan loop running in separate thread"""
        try:
            start = int(self.scan_start.get())
            end = int(self.scan_end.get())
            step = int(self.scan_step.get())
            delay = float(self.scan_delay.get())
            valid_only = self.scan_valid_only.get()
            
            progress = 0
            
            for addr in range(start, end + 1, step):
                if not self.scan_active:
                    break
                
                try:
                    result = self.modbus_client.read_holding_registers(addr, 1)
                    
                    if result and not result.isError():
                        value = result.registers[0]
                        hex_val = f"0x{value:04X}"
                        
                        # Determine likely type
                        likely_type = self._guess_register_type(value, addr)
                        
                        # Add to tree (in main thread)
                        self.frame.after(0, self._add_scan_result, addr, value, hex_val, likely_type)
                        
                    elif not valid_only:
                        # Add error entry if showing all
                        self.frame.after(0, self._add_scan_result, addr, "ERROR", "---", "Read Error")
                    
                    progress += 1
                    self.frame.after(0, self._update_scan_progress, progress)
                    
                    if delay > 0:
                        time.sleep(delay)
                        
                except Exception as e:
                    if not valid_only:
                        self.frame.after(0, self._add_scan_result, addr, "EXCEPTION", "---", str(e))
            
        except Exception as e:
            self.logger.error(f"Scan loop error: {e}")
        
        # Scan complete
        self.frame.after(0, self._scan_complete)
    
    def _add_scan_result(self, addr, value, hex_val, likely_type):
        """Add scan result to tree (called from main thread)"""
        self.scan_tree.insert('', 'end', values=(addr, value, hex_val, likely_type))
    
    def _update_scan_progress(self, progress):
        """Update scan progress bar (called from main thread)"""
        self.scan_progress.config(value=progress)
    
    def _scan_complete(self):
        """Handle scan completion (called from main thread)"""
        self.scan_active = False
        self.start_scan_btn.config(state='normal')
        self.stop_scan_btn.config(state='disabled')
        self.scan_progress.config(value=self.scan_progress['maximum'])
    
    def _guess_register_type(self, value, addr):
        """Guess the likely type of a register value"""
        # FC102 specific register type guessing
        if addr == 610:
            return "Status Word (STW)"
        elif addr == 611:
            return "Control Word (CTW)"
        elif 1600 <= addr <= 1699:
            return "Read-only Parameter"
        elif 300 <= addr <= 899:
            return "Configuration Parameter"
        elif value == 0:
            return "Zero/Unused"
        elif value == 0xFFFF:
            return "Not Available"
        elif 0 <= value <= 100:
            return "Small Integer/Percentage"
        elif 1000 <= value <= 9999:
            return "Scaled Value"
        elif value > 32767:
            return "Large/Negative Integer"
        else:
            return "Integer"
    
    def stop_register_scan(self):
        """Stop register scanning"""
        self.scan_active = False
        self.start_scan_btn.config(state='normal')
        self.stop_scan_btn.config(state='disabled')
    
    def export_scan_results(self):
        """Export scan results to file"""
        # Implementation for exporting scan results
        messagebox.showinfo("Export", "Export functionality will be implemented")
    
    def test_byte_order(self):
        """Test byte order interpretations"""
        if not self.check_connection():
            return
        
        try:
            reg1_addr = int(self.bo_reg1.get())
            reg2_addr = int(self.bo_reg2.get())
            
            # Read both registers
            result1 = self.modbus_client.read_holding_registers(reg1_addr, 1)
            result2 = self.modbus_client.read_holding_registers(reg2_addr, 1)
            
            if result1 and not result1.isError() and result2 and not result2.isError():
                val1 = result1.registers[0]
                val2 = result2.registers[0]
                
                self.bo_results.delete(1.0, tk.END)
                
                # Display results
                self.bo_results.insert(tk.END, f"Byte Order Test Results:\n")
                self.bo_results.insert(tk.END, f"Register {reg1_addr}: {val1} (0x{val1:04X})\n")
                self.bo_results.insert(tk.END, f"Register {reg2_addr}: {val2} (0x{val2:04X})\n\n")
                
                # 32-bit interpretations
                big_endian = (val1 << 16) | val2
                little_endian = (val2 << 16) | val1
                word_swap = (val2 << 16) | val1
                byte_swap1 = ((val1 & 0xFF) << 8) | ((val1 & 0xFF00) >> 8)
                byte_swap2 = ((val2 & 0xFF) << 8) | ((val2 & 0xFF00) >> 8)
                byte_swap_combined = (byte_swap1 << 16) | byte_swap2
                
                self.bo_results.insert(tk.END, "32-bit Value Interpretations:\n")
                self.bo_results.insert(tk.END, f"Big Endian (High-Low):     {big_endian:10d} (0x{big_endian:08X})\n")
                self.bo_results.insert(tk.END, f"Little Endian (Low-High):  {little_endian:10d} (0x{little_endian:08X})\n")
                self.bo_results.insert(tk.END, f"Byte Swapped:              {byte_swap_combined:10d} (0x{byte_swap_combined:08X})\n\n")
                
                # Float interpretations
                self.bo_results.insert(tk.END, "Float Interpretations:\n")
                
                for name, val in [("Big Endian", big_endian), ("Little Endian", little_endian), 
                                ("Byte Swapped", byte_swap_combined)]:
                    try:
                        float_val = struct.unpack('>f', struct.pack('>I', val))[0]
                        if abs(float_val) < 1e6 and not (float_val != float_val):  # Check for NaN
                            self.bo_results.insert(tk.END, f"{name:15s}: {float_val:12.6f}\n")
                        else:
                            self.bo_results.insert(tk.END, f"{name:15s}: Invalid/Too Large\n")
                    except:
                        self.bo_results.insert(tk.END, f"{name:15s}: Conversion Error\n")
                
            else:
                self.bo_results.delete(1.0, tk.END)
                self.bo_results.insert(tk.END, "ERROR: Failed to read one or both registers\n")
                
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid register addresses")
        except Exception as e:
            self.logger.error(f"Byte order test error: {e}")
            messagebox.showerror("Test Error", f"Error testing byte order: {str(e)}")
    
    def test_connection(self):
        """Test basic connection"""
        if not self.check_connection():
            return
        
        self.comm_results.delete(1.0, tk.END)
        self.comm_results.insert(tk.END, "Connection Test:\n")
        
        try:
            # Simple read test
            start_time = time.time()
            result = self.modbus_client.read_holding_registers(610, 1)
            end_time = time.time()
            
            if result and not result.isError():
                response_time = (end_time - start_time) * 1000
                self.comm_results.insert(tk.END, f"✓ Connection OK\n")
                self.comm_results.insert(tk.END, f"✓ Response time: {response_time:.1f} ms\n")
                self.comm_results.insert(tk.END, f"✓ Read value: {result.registers[0]}\n")
            else:
                self.comm_results.insert(tk.END, "✗ Connection test failed\n")
                
        except Exception as e:
            self.comm_results.insert(tk.END, f"✗ Connection error: {e}\n")
    
    def test_read_speed(self):
        """Test read speed"""
        if not self.check_connection():
            return
        
        self.comm_results.insert(tk.END, "\nRead Speed Test:\n")
        
        # Test different read sizes
        test_sizes = [1, 5, 10, 20]
        
        for size in test_sizes:
            try:
                start_time = time.time()
                for _ in range(10):  # 10 iterations
                    result = self.modbus_client.read_holding_registers(610, size)
                    if not result or result.isError():
                        break
                end_time = time.time()
                
                total_time = (end_time - start_time) * 1000
                avg_time = total_time / 10
                
                self.comm_results.insert(tk.END, 
                    f"  {size:2d} registers: {avg_time:6.1f} ms/read\n")
                
            except Exception as e:
                self.comm_results.insert(tk.END, f"  {size:2d} registers: Error - {e}\n")
    
    def test_write_speed(self):
        """Test write speed"""
        if not self.check_connection():
            return
        
        self.comm_results.insert(tk.END, "\nWrite Speed Test (to test register):\n")
        
        try:
            # Find a safe test register (usually a reference or test register)
            test_reg = 341  # Speed reference register
            
            # Read original value
            original = self.modbus_client.read_holding_registers(test_reg, 1)
            if not original or original.isError():
                self.comm_results.insert(tk.END, "✗ Cannot read test register\n")
                return
            
            original_value = original.registers[0]
            test_value = 1234  # Test value
            
            # Test write speed
            start_time = time.time()
            for i in range(5):  # 5 write operations
                success = self.modbus_client.write_register(test_reg, test_value + i)
                if not success:
                    break
            end_time = time.time()
            
            # Restore original value
            self.modbus_client.write_register(test_reg, original_value)
            
            if success:
                total_time = (end_time - start_time) * 1000
                avg_time = total_time / 5
                self.comm_results.insert(tk.END, f"✓ Write speed: {avg_time:.1f} ms/write\n")
            else:
                self.comm_results.insert(tk.END, "✗ Write test failed\n")
                
        except Exception as e:
            self.comm_results.insert(tk.END, f"✗ Write test error: {e}\n")
    
    def test_response_time(self):
        """Test response time statistics"""
        if not self.check_connection():
            return
        
        self.comm_results.insert(tk.END, "\nResponse Time Statistics (100 reads):\n")
        
        times = []
        
        try:
            for i in range(100):
                start_time = time.time()
                result = self.modbus_client.read_holding_registers(610, 1)
                end_time = time.time()
                
                if result and not result.isError():
                    times.append((end_time - start_time) * 1000)
                else:
                    break
            
            if times:
                min_time = min(times)
                max_time = max(times)
                avg_time = sum(times) / len(times)
                
                self.comm_results.insert(tk.END, f"  Successful reads: {len(times)}/100\n")
                self.comm_results.insert(tk.END, f"  Min time: {min_time:.1f} ms\n")
                self.comm_results.insert(tk.END, f"  Max time: {max_time:.1f} ms\n")
                self.comm_results.insert(tk.END, f"  Avg time: {avg_time:.1f} ms\n")
            else:
                self.comm_results.insert(tk.END, "✗ No successful reads\n")
                
        except Exception as e:
            self.comm_results.insert(tk.END, f"✗ Response time test error: {e}\n")
    
    def check_connection(self):
        """Check if modbus client is connected"""
        if not self.modbus_client or not self.modbus_client.is_connected():
            messagebox.showwarning("No Connection", "Please connect to the drive first")
            return False
        return True
