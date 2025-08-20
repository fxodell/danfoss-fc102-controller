"""
Monitor Tab for Danfoss FC102 Controller
Provides real-time monitoring of drive parameters and status
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
import threading
import time
from datetime import datetime
import csv
import os

class MonitorTab:
    """Monitoring tab for real-time drive parameter monitoring"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__)
        self.modbus_client = None
        self.monitoring_active = False
        self.monitor_thread = None
        self.data_log = []
        self.max_log_entries = 1000
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        
        self.logger.info("Monitor tab initialized")
    
    def create_widgets(self):
        """Create all widgets for the monitor tab"""
        # Main container with padding
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Monitor controls
        self.create_monitor_controls(main_frame)
        
        # Parameter monitoring
        self.create_parameter_monitor(main_frame)
        
        # Data logging
        self.create_data_logging(main_frame)
        
        # Trend display (simplified)
        self.create_trend_display(main_frame)
    
    def create_monitor_controls(self, parent):
        """Create monitoring control frame"""
        controls_frame = ttk.LabelFrame(parent, text="Monitor Controls", padding=10)
        controls_frame.pack(fill='x', pady=(0, 10))
        
        # Control buttons
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(fill='x')
        
        self.start_monitor_btn = ttk.Button(
            button_frame,
            text="Start Monitoring",
            command=self.start_monitoring,
            style='Accent.TButton'
        )
        self.start_monitor_btn.pack(side='left', padx=(0, 10))
        
        self.stop_monitor_btn = ttk.Button(
            button_frame,
            text="Stop Monitoring",
            command=self.stop_monitoring,
            state='disabled'
        )
        self.stop_monitor_btn.pack(side='left', padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Refresh Once",
            command=self.refresh_once
        ).pack(side='left', padx=(0, 20))
        
        # Update interval
        ttk.Label(button_frame, text="Update Interval:").pack(side='left', padx=(0, 5))
        self.update_interval = tk.StringVar(value="1.0")
        ttk.Entry(button_frame, textvariable=self.update_interval, width=8).pack(side='left', padx=(0, 5))
        ttk.Label(button_frame, text="seconds").pack(side='left')
        
        # Status
        self.monitor_status = tk.StringVar(value="Monitoring stopped")
        ttk.Label(button_frame, textvariable=self.monitor_status).pack(side='right')
    
    def create_parameter_monitor(self, parent):
        """Create parameter monitoring display"""
        param_frame = ttk.LabelFrame(parent, text="Drive Parameters", padding=10)
        param_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Create treeview for parameters
        self.param_tree = ttk.Treeview(param_frame, columns=('Parameter', 'Value', 'Unit', 'Status'), 
                                      show='tree headings', height=12)
        
        # Configure columns
        self.param_tree.heading('#0', text='Description')
        self.param_tree.heading('Parameter', text='Parameter')
        self.param_tree.heading('Value', text='Value')
        self.param_tree.heading('Unit', text='Unit')
        self.param_tree.heading('Status', text='Status')
        
        self.param_tree.column('#0', width=200)
        self.param_tree.column('Parameter', width=100)
        self.param_tree.column('Value', width=100)
        self.param_tree.column('Unit', width=80)
        self.param_tree.column('Status', width=100)
        
        # Add scrollbar
        param_scrollbar = ttk.Scrollbar(param_frame, orient='vertical', command=self.param_tree.yview)
        self.param_tree.configure(yscrollcommand=param_scrollbar.set)
        
        self.param_tree.pack(side='left', fill='both', expand=True)
        param_scrollbar.pack(side='right', fill='y')
        
        # Initialize parameter list
        self.setup_parameter_list()
    
    def setup_parameter_list(self):
        """Setup the parameter monitoring list"""
        # Define parameters to monitor
        self.parameters = {
            'status': {
                'name': 'Status Parameters',
                'items': {
                    'stw': {'param': '6-10', 'reg': 610, 'desc': 'Status Word', 'unit': 'hex', 'format': 'hex'},
                    'ctw': {'param': '6-11', 'reg': 611, 'desc': 'Control Word', 'unit': 'hex', 'format': 'hex'},
                    'actual_freq': {'param': '16-00', 'reg': 1600, 'desc': 'Actual Output Frequency', 'unit': 'Hz', 'format': 'freq'},
                    'ref_freq': {'param': '3-41', 'reg': 341, 'desc': 'Reference Frequency', 'unit': 'Hz', 'format': 'freq'},
                    'motor_current': {'param': '16-01', 'reg': 1601, 'desc': 'Motor Current', 'unit': 'A', 'format': 'current'},
                    'motor_voltage': {'param': '16-02', 'reg': 1602, 'desc': 'Motor Voltage', 'unit': 'V', 'format': 'voltage'},
                }
            },
            'operational': {
                'name': 'Operational Parameters',
                'items': {
                    'control_site': {'param': '8-01', 'reg': 801, 'desc': 'Control Site', 'unit': '', 'format': 'int'},
                    'control_profile': {'param': '8-10', 'reg': 810, 'desc': 'Control Word Profile', 'unit': '', 'format': 'int'},
                    'min_freq': {'param': '4-12', 'reg': 412, 'desc': 'Motor Speed Low Limit', 'unit': 'Hz', 'format': 'freq'},
                    'max_freq': {'param': '4-13', 'reg': 413, 'desc': 'Motor Speed High Limit', 'unit': 'Hz', 'format': 'freq'},
                    'ramp_up': {'param': '3-41', 'reg': 341, 'desc': 'Ramp Up Time', 'unit': 's', 'format': 'time'},
                    'ramp_down': {'param': '3-42', 'reg': 342, 'desc': 'Ramp Down Time', 'unit': 's', 'format': 'time'},
                }
            },
            'diagnostics': {
                'name': 'Diagnostic Parameters',
                'items': {
                    'dc_voltage': {'param': '16-05', 'reg': 1605, 'desc': 'DC Link Voltage', 'unit': 'V', 'format': 'voltage'},
                    'temp_inverter': {'param': '16-06', 'reg': 1606, 'desc': 'Inverter Temperature', 'unit': '°C', 'format': 'temp'},
                    'power_input': {'param': '16-08', 'reg': 1608, 'desc': 'Power Input', 'unit': 'kW', 'format': 'power'},
                    'power_output': {'param': '16-09', 'reg': 1609, 'desc': 'Power Output', 'unit': 'kW', 'format': 'power'},
                    'torque': {'param': '16-14', 'reg': 1614, 'desc': 'Motor Torque', 'unit': '%', 'format': 'percent'},
                    'fault_code': {'param': '16-92', 'reg': 1692, 'desc': 'Alarm Code', 'unit': '', 'format': 'int'},
                }
            }
        }
        
        # Populate treeview
        for category_key, category in self.parameters.items():
            # Insert category
            category_id = self.param_tree.insert('', 'end', text=category['name'], 
                                                values=('', '', '', ''))
            
            # Insert parameters
            for param_key, param_info in category['items'].items():
                item_id = self.param_tree.insert(category_id, 'end', 
                                                text=param_info['desc'],
                                                values=(param_info['param'], '---', 
                                                       param_info['unit'], 'Not Read'))
                # Store reference for updates
                param_info['tree_id'] = item_id
        
        # Expand all categories
        for item in self.param_tree.get_children():
            self.param_tree.item(item, open=True)
    
    def create_data_logging(self, parent):
        """Create data logging controls"""
        log_frame = ttk.LabelFrame(parent, text="Data Logging", padding=10)
        log_frame.pack(fill='x', pady=(0, 10))
        
        # Logging controls
        controls_frame = ttk.Frame(log_frame)
        controls_frame.pack(fill='x')
        
        self.logging_var = tk.BooleanVar()
        ttk.Checkbutton(
            controls_frame,
            text="Enable Data Logging",
            variable=self.logging_var
        ).pack(side='left', padx=(0, 20))
        
        ttk.Button(
            controls_frame,
            text="Export Log to CSV",
            command=self.export_log
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            controls_frame,
            text="Clear Log",
            command=self.clear_log
        ).pack(side='left', padx=(0, 20))
        
        # Log status
        self.log_status = tk.StringVar(value="Log entries: 0")
        ttk.Label(controls_frame, textvariable=self.log_status).pack(side='right')
    
    def create_trend_display(self, parent):
        """Create simplified trend display"""
        trend_frame = ttk.LabelFrame(parent, text="Parameter Trends (Last 20 readings)", padding=10)
        trend_frame.pack(fill='both', expand=True)
        
        # Simple text-based trend display
        self.trend_text = tk.Text(trend_frame, height=8, wrap='none', font=('Courier', 9))
        trend_scrollbar_v = ttk.Scrollbar(trend_frame, orient='vertical', command=self.trend_text.yview)
        trend_scrollbar_h = ttk.Scrollbar(trend_frame, orient='horizontal', command=self.trend_text.xview)
        
        self.trend_text.configure(yscrollcommand=trend_scrollbar_v.set, 
                                 xscrollcommand=trend_scrollbar_h.set)
        
        self.trend_text.pack(side='left', fill='both', expand=True)
        trend_scrollbar_v.pack(side='right', fill='y')
        trend_scrollbar_h.pack(side='bottom', fill='x')
        
        # Initialize trend data storage
        self.trend_data = []
        self.max_trend_entries = 20
    
    def set_modbus_client(self, client):
        """Set the modbus client reference"""
        self.modbus_client = client
        
        if client is None:
            self.stop_monitoring()
            self.reset_parameter_values()
    
    def start_monitoring(self):
        """Start parameter monitoring"""
        if not self.check_connection():
            return
        
        try:
            interval = float(self.update_interval.get())
            if interval < 0.1:
                messagebox.showwarning("Invalid Interval", "Minimum interval is 0.1 seconds")
                return
        except ValueError:
            messagebox.showerror("Invalid Interval", "Please enter a valid number for interval")
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        # Update UI
        self.start_monitor_btn.config(state='disabled')
        self.stop_monitor_btn.config(state='normal')
        self.monitor_status.set("Monitoring active")
        
        self.logger.info("Parameter monitoring started")
    
    def stop_monitoring(self):
        """Stop parameter monitoring"""
        self.monitoring_active = False
        
        # Update UI
        self.start_monitor_btn.config(state='normal')
        self.stop_monitor_btn.config(state='disabled')
        self.monitor_status.set("Monitoring stopped")
        
        if self.monitor_thread:
            self.monitor_thread = None
        
        self.logger.info("Parameter monitoring stopped")
    
    def _monitor_loop(self):
        """Monitoring loop running in separate thread"""
        while self.monitoring_active and self.modbus_client:
            try:
                interval = float(self.update_interval.get())
                
                # Schedule parameter read in main thread
                self.frame.after(0, self.read_all_parameters)
                
                time.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Monitor loop error: {e}")
                break
        
        # Update UI when loop ends
        self.frame.after(0, self.stop_monitoring)
    
    def refresh_once(self):
        """Refresh all parameters once"""
        if not self.check_connection():
            return
        
        self.read_all_parameters()
    
    def read_all_parameters(self):
        """Read all monitored parameters"""
        if not self.check_connection():
            return
        
        timestamp = datetime.now()
        log_entry = {'timestamp': timestamp}
        
        # Read parameters by category
        for category_key, category in self.parameters.items():
            for param_key, param_info in category['items'].items():
                try:
                    # Read register
                    result = self.modbus_client.read_holding_registers(param_info['reg'], 1)
                    
                    if result and not result.isError():
                        raw_value = result.registers[0]
                        formatted_value = self.format_parameter_value(raw_value, param_info['format'])
                        status = "OK"
                        
                        # Update tree
                        self.param_tree.set(param_info['tree_id'], 'Value', formatted_value)
                        self.param_tree.set(param_info['tree_id'], 'Status', status)
                        
                        # Store for logging
                        log_entry[param_key] = raw_value
                        
                    else:
                        # Error reading
                        self.param_tree.set(param_info['tree_id'], 'Value', 'ERROR')
                        self.param_tree.set(param_info['tree_id'], 'Status', 'Read Error')
                        log_entry[param_key] = None
                
                except Exception as e:
                    self.logger.error(f"Error reading parameter {param_info['param']}: {e}")
                    self.param_tree.set(param_info['tree_id'], 'Value', 'EXCEPTION')
                    self.param_tree.set(param_info['tree_id'], 'Status', 'Exception')
                    log_entry[param_key] = None
        
        # Add to data log if logging enabled
        if self.logging_var.get():
            self.data_log.append(log_entry)
            
            # Limit log size
            if len(self.data_log) > self.max_log_entries:
                self.data_log.pop(0)
            
            self.log_status.set(f"Log entries: {len(self.data_log)}")
        
        # Update trend display
        self.update_trend_display(log_entry)
    
    def format_parameter_value(self, raw_value, format_type):
        """Format parameter value based on type"""
        try:
            if format_type == 'hex':
                return f"0x{raw_value:04X}"
            elif format_type == 'freq':
                return f"{raw_value / 100.0:.1f}"
            elif format_type == 'current':
                return f"{raw_value / 100.0:.2f}"
            elif format_type == 'voltage':
                return f"{raw_value / 10.0:.1f}"
            elif format_type == 'temp':
                return f"{raw_value / 10.0:.1f}"
            elif format_type == 'power':
                return f"{raw_value / 100.0:.2f}"
            elif format_type == 'percent':
                return f"{raw_value / 10.0:.1f}"
            elif format_type == 'time':
                return f"{raw_value / 10.0:.1f}"
            else:  # int
                return str(raw_value)
        except:
            return "FORMAT_ERROR"
    
    def update_trend_display(self, log_entry):
        """Update the trend display with latest data"""
        # Add to trend data
        self.trend_data.append(log_entry)
        
        # Limit trend data size
        if len(self.trend_data) > self.max_trend_entries:
            self.trend_data.pop(0)
        
        # Update trend display
        self.trend_text.delete(1.0, tk.END)
        
        if self.trend_data:
            # Header
            header = "Time".ljust(12)
            header += "Freq(Hz)".ljust(10)
            header += "Current(A)".ljust(12)
            header += "Voltage(V)".ljust(12)
            header += "Power(kW)".ljust(12)
            header += "STW".ljust(8)
            header += "\n" + "-" * 66 + "\n"
            
            self.trend_text.insert(tk.END, header)
            
            # Data rows
            for entry in self.trend_data:
                timestamp = entry['timestamp'].strftime("%H:%M:%S")
                row = timestamp.ljust(12)
                
                # Add key parameters
                actual_freq = entry.get('actual_freq', 0)
                if actual_freq is not None:
                    row += f"{actual_freq / 100.0:.1f}".ljust(10)
                else:
                    row += "---".ljust(10)
                
                motor_current = entry.get('motor_current', 0)
                if motor_current is not None:
                    row += f"{motor_current / 100.0:.2f}".ljust(12)
                else:
                    row += "---".ljust(12)
                
                motor_voltage = entry.get('motor_voltage', 0)
                if motor_voltage is not None:
                    row += f"{motor_voltage / 10.0:.1f}".ljust(12)
                else:
                    row += "---".ljust(12)
                
                power_output = entry.get('power_output', 0)
                if power_output is not None:
                    row += f"{power_output / 100.0:.2f}".ljust(12)
                else:
                    row += "---".ljust(12)
                
                stw = entry.get('stw', 0)
                if stw is not None:
                    row += f"0x{stw:04X}".ljust(8)
                else:
                    row += "---".ljust(8)
                
                row += "\n"
                self.trend_text.insert(tk.END, row)
        
        # Scroll to bottom
        self.trend_text.see(tk.END)
    
    def export_log(self):
        """Export data log to CSV file"""
        if not self.data_log:
            messagebox.showwarning("Export Log", "No data to export")
            return
        
        try:
            # Create filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fc102_log_{timestamp}.csv"
            
            with open(filename, 'w', newline='') as csvfile:
                if self.data_log:
                    fieldnames = list(self.data_log[0].keys())
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for entry in self.data_log:
                        # Format timestamp for CSV
                        csv_entry = entry.copy()
                        csv_entry['timestamp'] = entry['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
                        writer.writerow(csv_entry)
            
            messagebox.showinfo("Export Log", f"Data exported to {filename}")
            self.logger.info(f"Data log exported to {filename}")
            
        except Exception as e:
            self.logger.error(f"Export log error: {e}")
            messagebox.showerror("Export Log", f"Error exporting log: {str(e)}")
    
    def clear_log(self):
        """Clear the data log"""
        result = messagebox.askyesno("Clear Log", "Are you sure you want to clear the data log?")
        if result:
            self.data_log.clear()
            self.trend_data.clear()
            self.log_status.set("Log entries: 0")
            self.trend_text.delete(1.0, tk.END)
            self.logger.info("Data log cleared")
    
    def reset_parameter_values(self):
        """Reset all parameter values to default state"""
        for category_key, category in self.parameters.items():
            for param_key, param_info in category['items'].items():
                if 'tree_id' in param_info:
                    self.param_tree.set(param_info['tree_id'], 'Value', '---')
                    self.param_tree.set(param_info['tree_id'], 'Status', 'Not Connected')
    
    def check_connection(self):
        """Check if modbus client is connected"""
        if not self.modbus_client or not self.modbus_client.is_connected():
            messagebox.showwarning("No Connection", "Please connect to the drive first")
            return False
        return True
