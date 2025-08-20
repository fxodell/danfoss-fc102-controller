"""
Control Tab for Danfoss FC102 Controller
Handles drive control operations including start/stop and speed control
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
import threading
import time

class ControlTab:
    """Drive control tab for start/stop and speed control"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__)
        self.modbus_client = None
        self.monitoring_active = False
        self.monitor_thread = None
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        
        self.logger.info("Control tab initialized")
    
    def create_widgets(self):
        """Create all widgets for the control tab"""
        # Main container with padding
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Control status frame
        self.create_status_frame(main_frame)
        
        # Drive control frame
        self.create_control_frame(main_frame)
        
        # Speed control frame
        self.create_speed_frame(main_frame)
        
        # Control word frame
        self.create_control_word_frame(main_frame)
        
        # Quick actions frame
        self.create_quick_actions_frame(main_frame)
    
    def create_status_frame(self, parent):
        """Create drive status display frame"""
        status_frame = ttk.LabelFrame(parent, text="Drive Status", padding=10)
        status_frame.pack(fill='x', pady=(0, 10))
        
        # Status indicators grid
        indicators_frame = ttk.Frame(status_frame)
        indicators_frame.pack(fill='x')
        
        # Row 1
        row1 = ttk.Frame(indicators_frame)
        row1.pack(fill='x', pady=2)
        
        ttk.Label(row1, text="Ready:", width=12).pack(side='left')
        self.ready_indicator = tk.Label(row1, text="●", fg="red", font=("Arial", 12))
        self.ready_indicator.pack(side='left', padx=(0, 20))
        
        ttk.Label(row1, text="Running:", width=12).pack(side='left')
        self.running_indicator = tk.Label(row1, text="●", fg="red", font=("Arial", 12))
        self.running_indicator.pack(side='left', padx=(0, 20))
        
        ttk.Label(row1, text="Fault:", width=12).pack(side='left')
        self.fault_indicator = tk.Label(row1, text="●", fg="red", font=("Arial", 12))
        self.fault_indicator.pack(side='left')
        
        # Row 2
        row2 = ttk.Frame(indicators_frame)
        row2.pack(fill='x', pady=2)
        
        ttk.Label(row2, text="Operation Enabled:", width=18).pack(side='left')
        self.operation_indicator = tk.Label(row2, text="●", fg="red", font=("Arial", 12))
        self.operation_indicator.pack(side='left', padx=(0, 20))
        
        ttk.Label(row2, text="Warning:", width=12).pack(side='left')
        self.warning_indicator = tk.Label(row2, text="●", fg="red", font=("Arial", 12))
        self.warning_indicator.pack(side='left')
        
        # Current values display
        values_frame = ttk.Frame(status_frame)
        values_frame.pack(fill='x', pady=(10, 0))
        
        # Current speed
        speed_frame = ttk.Frame(values_frame)
        speed_frame.pack(fill='x', pady=2)
        ttk.Label(speed_frame, text="Current Speed:", width=15).pack(side='left')
        self.current_speed_var = tk.StringVar(value="0.0 Hz")
        self.current_speed_label = ttk.Label(speed_frame, textvariable=self.current_speed_var, 
                                           font=("Arial", 12, "bold"))
        self.current_speed_label.pack(side='left', padx=10)
        
        # Status word
        stw_frame = ttk.Frame(values_frame)
        stw_frame.pack(fill='x', pady=2)
        ttk.Label(stw_frame, text="Status Word:", width=15).pack(side='left')
        self.status_word_var = tk.StringVar(value="0x0000")
        ttk.Label(stw_frame, textvariable=self.status_word_var, font=("Courier", 10)).pack(side='left', padx=10)
    
    def create_control_frame(self, parent):
        """Create main drive control frame"""
        control_frame = ttk.LabelFrame(parent, text="Drive Control", padding=10)
        control_frame.pack(fill='x', pady=(0, 10))
        
        # Control buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill='x')
        
        self.start_btn = ttk.Button(
            button_frame, 
            text="START", 
            command=self.start_drive,
            style='Accent.TButton'
        )
        self.start_btn.pack(side='left', padx=(0, 10))
        
        self.stop_btn = ttk.Button(
            button_frame, 
            text="STOP", 
            command=self.stop_drive
        )
        self.stop_btn.pack(side='left', padx=(0, 10))
        
        self.emergency_stop_btn = ttk.Button(
            button_frame, 
            text="EMERGENCY STOP", 
            command=self.emergency_stop
        )
        self.emergency_stop_btn.pack(side='left', padx=(0, 10))
        
        self.reset_btn = ttk.Button(
            button_frame, 
            text="RESET FAULT", 
            command=self.reset_fault
        )
        self.reset_btn.pack(side='left', padx=(0, 20))
        
        # Monitor toggle
        self.monitor_var = tk.BooleanVar()
        self.monitor_check = ttk.Checkbutton(
            button_frame,
            text="Real-time Monitoring",
            variable=self.monitor_var,
            command=self.toggle_monitoring
        )
        self.monitor_check.pack(side='right')
    
    def create_speed_frame(self, parent):
        """Create speed control frame"""
        speed_frame = ttk.LabelFrame(parent, text="Speed Control", padding=10)
        speed_frame.pack(fill='x', pady=(0, 10))
        
        # Speed setpoint
        setpoint_frame = ttk.Frame(speed_frame)
        setpoint_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(setpoint_frame, text="Speed Setpoint:", width=15).pack(side='left')
        self.speed_setpoint = tk.StringVar(value="0.0")
        speed_entry = ttk.Entry(setpoint_frame, textvariable=self.speed_setpoint, width=12)
        speed_entry.pack(side='left', padx=(5, 5))
        ttk.Label(setpoint_frame, text="Hz").pack(side='left', padx=(0, 20))
        
        ttk.Button(
            setpoint_frame, 
            text="Set Speed", 
            command=self.set_speed
        ).pack(side='left', padx=10)
        
        # Speed preset buttons
        preset_frame = ttk.Frame(speed_frame)
        preset_frame.pack(fill='x')
        
        ttk.Label(preset_frame, text="Quick Presets:").pack(side='left', padx=(0, 10))
        
        presets = [("0 Hz", 0), ("25 Hz", 25), ("50 Hz", 50), ("60 Hz", 60)]
        for label, value in presets:
            ttk.Button(
                preset_frame, 
                text=label, 
                command=lambda v=value: self.set_preset_speed(v),
                width=8
            ).pack(side='left', padx=2)
    
    def create_control_word_frame(self, parent):
        """Create control word manipulation frame"""
        ctw_frame = ttk.LabelFrame(parent, text="Control Word (CTW)", padding=10)
        ctw_frame.pack(fill='x', pady=(0, 10))
        
        # Current CTW display
        current_frame = ttk.Frame(ctw_frame)
        current_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(current_frame, text="Current CTW:", width=15).pack(side='left')
        self.control_word_var = tk.StringVar(value="0x0000")
        ttk.Label(current_frame, textvariable=self.control_word_var, 
                 font=("Courier", 10)).pack(side='left', padx=10)
        
        # CTW bit controls
        bits_frame = ttk.Frame(ctw_frame)
        bits_frame.pack(fill='x')
        
        # Create checkboxes for important CTW bits
        self.ctw_bits = {}
        bit_definitions = [
            (0, "Start"),
            (1, "Coast Stop"),
            (2, "Quick Stop"),
            (3, "Hold Freq"),
            (4, "Ramp Stop"),
            (10, "Reset"),
            (14, "Bus Control")
        ]
        
        for i, (bit_num, label) in enumerate(bit_definitions):
            if i % 4 == 0:  # New row every 4 items
                bit_row = ttk.Frame(bits_frame)
                bit_row.pack(fill='x', pady=2)
            
            var = tk.BooleanVar()
            self.ctw_bits[bit_num] = var
            
            ttk.Checkbutton(
                bit_row, 
                text=f"Bit {bit_num}: {label}",
                variable=var,
                command=self.update_control_word,
                width=15
            ).pack(side='left', padx=5)
        
        # Manual CTW entry
        manual_frame = ttk.Frame(ctw_frame)
        manual_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(manual_frame, text="Manual CTW:", width=15).pack(side='left')
        self.manual_ctw = tk.StringVar(value="0x0000")
        ttk.Entry(manual_frame, textvariable=self.manual_ctw, width=12).pack(side='left', padx=5)
        
        ttk.Button(
            manual_frame, 
            text="Send CTW", 
            command=self.send_manual_ctw
        ).pack(side='left', padx=10)
    
    def create_quick_actions_frame(self, parent):
        """Create quick actions frame"""
        actions_frame = ttk.LabelFrame(parent, text="Quick Actions", padding=10)
        actions_frame.pack(fill='both', expand=True)
        
        # Action buttons grid
        button_grid = ttk.Frame(actions_frame)
        button_grid.pack(fill='x')
        
        # Row 1
        row1 = ttk.Frame(button_grid)
        row1.pack(fill='x', pady=2)
        
        ttk.Button(row1, text="Enable Bus Control", 
                  command=self.enable_bus_control).pack(side='left', padx=5)
        ttk.Button(row1, text="Disable Bus Control", 
                  command=self.disable_bus_control).pack(side='left', padx=5)
        ttk.Button(row1, text="Read All Status", 
                  command=self.read_all_status).pack(side='left', padx=5)
        
        # Action log
        log_frame = ttk.Frame(actions_frame)
        log_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        ttk.Label(log_frame, text="Action Log:").pack(anchor='w')
        
        self.action_log = tk.Text(log_frame, height=6, wrap='word', state='disabled')
        log_scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=self.action_log.yview)
        self.action_log.configure(yscrollcommand=log_scrollbar.set)
        
        self.action_log.pack(side='left', fill='both', expand=True)
        log_scrollbar.pack(side='right', fill='y')
    
    def set_modbus_client(self, client):
        """Set the modbus client reference"""
        self.modbus_client = client
        
        if client is None:
            self.stop_monitoring()
            self.reset_indicators()
        else:
            self.log_action("Modbus client connected")
    
    def start_drive(self):
        """Start the drive"""
        if not self.check_connection():
            return
        
        try:
            # Set CTW bits for start: Start(0), Reset(10), Bus Control(14)
            ctw_value = 0x4401  # 0100010000000001 = bits 0, 10, 14
            
            success = self.write_control_word(ctw_value)
            if success:
                self.log_action("Drive START command sent successfully")
                messagebox.showinfo("Start Drive", "Start command sent successfully")
            else:
                self.log_action("Failed to send drive START command")
                messagebox.showerror("Start Drive", "Failed to send start command")
                
        except Exception as e:
            self.logger.error(f"Start drive error: {e}")
            self.log_action(f"Start drive error: {e}")
            messagebox.showerror("Start Drive", f"Error: {str(e)}")
    
    def stop_drive(self):
        """Stop the drive"""
        if not self.check_connection():
            return
        
        try:
            # Set CTW bits for stop: clear Start(0), keep Bus Control(14)
            ctw_value = 0x4400  # 0100010000000000 = bit 14 only
            
            success = self.write_control_word(ctw_value)
            if success:
                self.log_action("Drive STOP command sent successfully")
                messagebox.showinfo("Stop Drive", "Stop command sent successfully")
            else:
                self.log_action("Failed to send drive STOP command")
                messagebox.showerror("Stop Drive", "Failed to send stop command")
                
        except Exception as e:
            self.logger.error(f"Stop drive error: {e}")
            self.log_action(f"Stop drive error: {e}")
            messagebox.showerror("Stop Drive", f"Error: {str(e)}")
    
    def emergency_stop(self):
        """Emergency stop the drive"""
        if not self.check_connection():
            return
        
        result = messagebox.askyesno("Emergency Stop", 
                                   "Are you sure you want to emergency stop the drive?")
        if not result:
            return
        
        try:
            # Set CTW for quick stop: Quick Stop(2), Bus Control(14)
            ctw_value = 0x4404  # 0100010000000100 = bits 2, 14
            
            success = self.write_control_word(ctw_value)
            if success:
                self.log_action("EMERGENCY STOP command sent successfully")
                messagebox.showwarning("Emergency Stop", "Emergency stop command sent")
            else:
                self.log_action("Failed to send EMERGENCY STOP command")
                messagebox.showerror("Emergency Stop", "Failed to send emergency stop command")
                
        except Exception as e:
            self.logger.error(f"Emergency stop error: {e}")
            self.log_action(f"Emergency stop error: {e}")
            messagebox.showerror("Emergency Stop", f"Error: {str(e)}")
    
    def reset_fault(self):
        """Reset drive fault"""
        if not self.check_connection():
            return
        
        try:
            # Set CTW for reset: Reset(10), Bus Control(14)
            ctw_value = 0x4400  # First clear reset bit
            self.write_control_word(ctw_value)
            time.sleep(0.1)
            
            ctw_value = 0x4400 | (1 << 10)  # Then set reset bit
            success = self.write_control_word(ctw_value)
            
            if success:
                self.log_action("Drive RESET command sent successfully")
                messagebox.showinfo("Reset Fault", "Reset command sent successfully")
            else:
                self.log_action("Failed to send drive RESET command")
                messagebox.showerror("Reset Fault", "Failed to send reset command")
                
        except Exception as e:
            self.logger.error(f"Reset fault error: {e}")
            self.log_action(f"Reset fault error: {e}")
            messagebox.showerror("Reset Fault", f"Error: {str(e)}")
    
    def set_speed(self):
        """Set drive speed"""
        if not self.check_connection():
            return
        
        try:
            speed_hz = float(self.speed_setpoint.get())
            
            # Convert Hz to internal units (typically 0.01 Hz resolution)
            speed_internal = int(speed_hz * 100)
            
            # Write to speed reference register (parameter 3-41 = register 341)
            success = self.modbus_client.write_register(341, speed_internal)
            
            if success:
                self.log_action(f"Speed setpoint set to {speed_hz} Hz")
                messagebox.showinfo("Set Speed", f"Speed set to {speed_hz} Hz")
            else:
                self.log_action(f"Failed to set speed to {speed_hz} Hz")
                messagebox.showerror("Set Speed", "Failed to set speed")
                
        except ValueError:
            messagebox.showerror("Set Speed", "Invalid speed value. Please enter a number.")
        except Exception as e:
            self.logger.error(f"Set speed error: {e}")
            self.log_action(f"Set speed error: {e}")
            messagebox.showerror("Set Speed", f"Error: {str(e)}")
    
    def set_preset_speed(self, speed):
        """Set preset speed"""
        self.speed_setpoint.set(str(float(speed)))
        self.set_speed()
    
    def write_control_word(self, value):
        """Write control word to drive"""
        try:
            # Write to CTW register (parameter 6-11, typically register 611)
            success = self.modbus_client.write_register(611, value)
            
            if success:
                self.control_word_var.set(f"0x{value:04X}")
                self.update_ctw_checkboxes(value)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Write control word error: {e}")
            return False
    
    def update_control_word(self):
        """Update control word based on checkbox states"""
        ctw_value = 0
        
        for bit_num, var in self.ctw_bits.items():
            if var.get():
                ctw_value |= (1 << bit_num)
        
        self.control_word_var.set(f"0x{ctw_value:04X}")
    
    def update_ctw_checkboxes(self, value):
        """Update CTW checkboxes based on value"""
        for bit_num, var in self.ctw_bits.items():
            bit_set = bool(value & (1 << bit_num))
            var.set(bit_set)
    
    def send_manual_ctw(self):
        """Send manually entered control word"""
        if not self.check_connection():
            return
        
        try:
            ctw_str = self.manual_ctw.get()
            if ctw_str.startswith('0x') or ctw_str.startswith('0X'):
                ctw_value = int(ctw_str, 16)
            else:
                ctw_value = int(ctw_str)
            
            success = self.write_control_word(ctw_value)
            
            if success:
                self.log_action(f"Manual CTW {ctw_str} sent successfully")
            else:
                self.log_action(f"Failed to send manual CTW {ctw_str}")
                
        except ValueError:
            messagebox.showerror("Manual CTW", "Invalid CTW value. Use decimal or hex (0x) format.")
        except Exception as e:
            self.logger.error(f"Manual CTW error: {e}")
            messagebox.showerror("Manual CTW", f"Error: {str(e)}")
    
    def enable_bus_control(self):
        """Enable bus control"""
        if not self.check_connection():
            return
        
        try:
            # Set parameter 8-01 to 1 (Serial bus control)
            success = self.modbus_client.write_register(801, 1)
            
            if success:
                self.log_action("Bus control ENABLED")
                messagebox.showinfo("Bus Control", "Bus control enabled")
            else:
                self.log_action("Failed to enable bus control")
                messagebox.showerror("Bus Control", "Failed to enable bus control")
                
        except Exception as e:
            self.logger.error(f"Enable bus control error: {e}")
            self.log_action(f"Enable bus control error: {e}")
            messagebox.showerror("Bus Control", f"Error: {str(e)}")
    
    def disable_bus_control(self):
        """Disable bus control"""
        if not self.check_connection():
            return
        
        try:
            # Set parameter 8-01 to 0 (Hand/Auto control)
            success = self.modbus_client.write_register(801, 0)
            
            if success:
                self.log_action("Bus control DISABLED")
                messagebox.showinfo("Bus Control", "Bus control disabled")
            else:
                self.log_action("Failed to disable bus control")
                messagebox.showerror("Bus Control", "Failed to disable bus control")
                
        except Exception as e:
            self.logger.error(f"Disable bus control error: {e}")
            self.log_action(f"Disable bus control error: {e}")
            messagebox.showerror("Bus Control", f"Error: {str(e)}")
    
    def read_all_status(self):
        """Read all status registers"""
        if not self.check_connection():
            return
        
        try:
            self.read_status_registers()
            self.log_action("All status registers read successfully")
            
        except Exception as e:
            self.logger.error(f"Read all status error: {e}")
            self.log_action(f"Read all status error: {e}")
            messagebox.showerror("Read Status", f"Error: {str(e)}")
    
    def toggle_monitoring(self):
        """Toggle real-time monitoring"""
        if self.monitor_var.get():
            self.start_monitoring()
        else:
            self.stop_monitoring()
    
    def start_monitoring(self):
        """Start real-time monitoring"""
        if not self.check_connection():
            self.monitor_var.set(False)
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        self.log_action("Real-time monitoring STARTED")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread = None
        
        self.log_action("Real-time monitoring STOPPED")
    
    def _monitor_loop(self):
        """Monitoring loop running in separate thread"""
        while self.monitoring_active and self.modbus_client:
            try:
                # Schedule status read in main thread
                self.frame.after(0, self.read_status_registers)
                time.sleep(1)  # Update every second
                
            except Exception as e:
                self.logger.error(f"Monitor loop error: {e}")
                break
    
    def read_status_registers(self):
        """Read status registers and update display"""
        if not self.check_connection():
            return
        
        try:
            # Read Status Word (STW) - parameter 6-10 = register 610
            stw_result = self.modbus_client.read_holding_registers(610, 1)
            if stw_result and not stw_result.isError():
                stw_value = stw_result.registers[0]
                self.status_word_var.set(f"0x{stw_value:04X}")
                self.update_status_indicators(stw_value)
            
            # Read actual output frequency - parameter 16-00 = register 1600
            freq_result = self.modbus_client.read_holding_registers(1600, 1)
            if freq_result and not freq_result.isError():
                freq_internal = freq_result.registers[0]
                freq_hz = freq_internal / 100.0  # Convert from internal units
                self.current_speed_var.set(f"{freq_hz:.1f} Hz")
            
            # Read current CTW
            ctw_result = self.modbus_client.read_holding_registers(611, 1)
            if ctw_result and not ctw_result.isError():
                ctw_value = ctw_result.registers[0]
                self.control_word_var.set(f"0x{ctw_value:04X}")
                self.update_ctw_checkboxes(ctw_value)
                
        except Exception as e:
            self.logger.error(f"Read status registers error: {e}")
    
    def update_status_indicators(self, stw_value):
        """Update status indicators based on STW value"""
        # STW bit definitions for FC102
        ready = bool(stw_value & (1 << 0))
        operation_enabled = bool(stw_value & (1 << 1))
        fault = bool(stw_value & (1 << 2))
        warning = bool(stw_value & (1 << 3))
        running = bool(stw_value & (1 << 4))
        
        # Update indicators
        self.ready_indicator.config(fg="green" if ready else "red")
        self.operation_indicator.config(fg="green" if operation_enabled else "red")
        self.fault_indicator.config(fg="red" if fault else "green")
        self.warning_indicator.config(fg="orange" if warning else "green")
        self.running_indicator.config(fg="green" if running else "red")
    
    def reset_indicators(self):
        """Reset all status indicators"""
        indicators = [
            self.ready_indicator,
            self.operation_indicator,
            self.fault_indicator,
            self.warning_indicator,
            self.running_indicator
        ]
        
        for indicator in indicators:
            indicator.config(fg="red")
        
        self.current_speed_var.set("0.0 Hz")
        self.status_word_var.set("0x0000")
        self.control_word_var.set("0x0000")
    
    def check_connection(self):
        """Check if modbus client is connected"""
        if not self.modbus_client or not self.modbus_client.is_connected():
            messagebox.showwarning("No Connection", "Please connect to the drive first")
            return False
        return True
    
    def log_action(self, message):
        """Log action to the action log"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.action_log.config(state='normal')
        self.action_log.insert(tk.END, log_message)
        self.action_log.config(state='disabled')
        self.action_log.see(tk.END)
        
        self.logger.info(message)
