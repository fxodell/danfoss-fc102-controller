"""
Connection Tab for Danfoss FC102 Controller
Handles Modbus connection configuration and management
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
import threading
import time

from modbus.client import ModbusClientWrapper

class ConnectionTab:
    """Connection configuration and management tab"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__)
        self.modbus_client = None
        self.client_callback = None
        self.connection_thread = None
        self.auto_reconnect = False
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        
        self.logger.info("Connection tab initialized")
    
    def create_widgets(self):
        """Create all widgets for the connection tab"""
        # Main container with padding
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Connection type selection
        self.create_connection_type_frame(main_frame)
        
        # Connection parameters
        self.create_connection_params_frame(main_frame)
        
        # Connection controls
        self.create_connection_controls_frame(main_frame)
        
        # Connection status
        self.create_connection_status_frame(main_frame)
        
        # Advanced settings
        self.create_advanced_settings_frame(main_frame)
    
    def create_connection_type_frame(self, parent):
        """Create connection type selection frame"""
        type_frame = ttk.LabelFrame(parent, text="Connection Type", padding=10)
        type_frame.pack(fill='x', pady=(0, 10))
        
        self.connection_type = tk.StringVar(value="tcp")
        
        ttk.Radiobutton(
            type_frame, 
            text="Modbus TCP", 
            variable=self.connection_type, 
            value="tcp",
            command=self.on_connection_type_changed
        ).pack(side='left', padx=(0, 20))
        
        ttk.Radiobutton(
            type_frame, 
            text="Modbus RTU", 
            variable=self.connection_type, 
            value="rtu",
            command=self.on_connection_type_changed
        ).pack(side='left')
    
    def create_connection_params_frame(self, parent):
        """Create connection parameters frame"""
        params_frame = ttk.LabelFrame(parent, text="Connection Parameters", padding=10)
        params_frame.pack(fill='x', pady=(0, 10))
        
        # Create TCP and RTU parameter frames
        self.tcp_frame = ttk.Frame(params_frame)
        self.rtu_frame = ttk.Frame(params_frame)
        
        # TCP Parameters
        self.create_tcp_params()
        
        # RTU Parameters
        self.create_rtu_params()
        
        # Show TCP frame by default
        self.tcp_frame.pack(fill='x')
    
    def create_tcp_params(self):
        """Create TCP connection parameters"""
        # IP Address
        ip_frame = ttk.Frame(self.tcp_frame)
        ip_frame.pack(fill='x', pady=2)
        ttk.Label(ip_frame, text="IP Address:", width=15).pack(side='left')
        self.tcp_ip = tk.StringVar(value="192.168.1.100")
        ttk.Entry(ip_frame, textvariable=self.tcp_ip, width=20).pack(side='left', padx=(5, 20))
        
        # Port
        ttk.Label(ip_frame, text="Port:", width=8).pack(side='left')
        self.tcp_port = tk.StringVar(value="502")
        ttk.Entry(ip_frame, textvariable=self.tcp_port, width=8).pack(side='left', padx=5)
        
        # Unit ID
        unit_frame = ttk.Frame(self.tcp_frame)
        unit_frame.pack(fill='x', pady=2)
        ttk.Label(unit_frame, text="Unit ID:", width=15).pack(side='left')
        self.tcp_unit_id = tk.StringVar(value="1")
        ttk.Entry(unit_frame, textvariable=self.tcp_unit_id, width=8).pack(side='left', padx=5)
    
    def create_rtu_params(self):
        """Create RTU connection parameters"""
        # Serial Port
        port_frame = ttk.Frame(self.rtu_frame)
        port_frame.pack(fill='x', pady=2)
        ttk.Label(port_frame, text="Serial Port:", width=15).pack(side='left')
        self.rtu_port = tk.StringVar(value="COM1")
        ttk.Entry(port_frame, textvariable=self.rtu_port, width=15).pack(side='left', padx=(5, 20))
        
        # Baud Rate
        ttk.Label(port_frame, text="Baud Rate:", width=10).pack(side='left')
        self.rtu_baudrate = tk.StringVar(value="9600")
        baud_combo = ttk.Combobox(
            port_frame, 
            textvariable=self.rtu_baudrate,
            values=["9600", "19200", "38400", "57600", "115200"],
            width=10,
            state="readonly"
        )
        baud_combo.pack(side='left', padx=5)
        
        # Parity, Data Bits, Stop Bits
        settings_frame = ttk.Frame(self.rtu_frame)
        settings_frame.pack(fill='x', pady=2)
        
        ttk.Label(settings_frame, text="Parity:", width=15).pack(side='left')
        self.rtu_parity = tk.StringVar(value="E")
        parity_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.rtu_parity,
            values=["N", "E", "O"],
            width=5,
            state="readonly"
        )
        parity_combo.pack(side='left', padx=(5, 20))
        
        ttk.Label(settings_frame, text="Data Bits:", width=10).pack(side='left')
        self.rtu_databits = tk.StringVar(value="8")
        ttk.Entry(settings_frame, textvariable=self.rtu_databits, width=5).pack(side='left', padx=(5, 20))
        
        ttk.Label(settings_frame, text="Stop Bits:", width=10).pack(side='left')
        self.rtu_stopbits = tk.StringVar(value="1")
        ttk.Entry(settings_frame, textvariable=self.rtu_stopbits, width=5).pack(side='left', padx=5)
        
        # Unit ID
        unit_frame = ttk.Frame(self.rtu_frame)
        unit_frame.pack(fill='x', pady=2)
        ttk.Label(unit_frame, text="Unit ID:", width=15).pack(side='left')
        self.rtu_unit_id = tk.StringVar(value="1")
        ttk.Entry(unit_frame, textvariable=self.rtu_unit_id, width=8).pack(side='left', padx=5)
    
    def create_connection_controls_frame(self, parent):
        """Create connection control buttons"""
        controls_frame = ttk.LabelFrame(parent, text="Connection Control", padding=10)
        controls_frame.pack(fill='x', pady=(0, 10))
        
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(fill='x')
        
        self.connect_btn = ttk.Button(
            button_frame, 
            text="Connect", 
            command=self.connect,
            style='Accent.TButton'
        )
        self.connect_btn.pack(side='left', padx=(0, 10))
        
        self.disconnect_btn = ttk.Button(
            button_frame, 
            text="Disconnect", 
            command=self.disconnect,
            state='disabled'
        )
        self.disconnect_btn.pack(side='left', padx=(0, 10))
        
        self.test_btn = ttk.Button(
            button_frame, 
            text="Test Connection", 
            command=self.test_connection
        )
        self.test_btn.pack(side='left', padx=(0, 20))
        
        # Auto-reconnect checkbox
        self.auto_reconnect_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            button_frame,
            text="Auto-reconnect",
            variable=self.auto_reconnect_var,
            command=self.on_auto_reconnect_changed
        ).pack(side='left')
    
    def create_connection_status_frame(self, parent):
        """Create connection status display"""
        status_frame = ttk.LabelFrame(parent, text="Connection Status", padding=10)
        status_frame.pack(fill='x', pady=(0, 10))
        
        # Status indicator
        indicator_frame = ttk.Frame(status_frame)
        indicator_frame.pack(fill='x', pady=(0, 5))
        
        ttk.Label(indicator_frame, text="Status:").pack(side='left')
        self.status_indicator = tk.Label(
            indicator_frame, 
            text="● Disconnected", 
            fg="red",
            font=("Arial", 10, "bold")
        )
        self.status_indicator.pack(side='left', padx=10)
        
        # Connection details
        self.connection_details = tk.Text(
            status_frame, 
            height=3, 
            wrap='word',
            state='disabled',
            bg='#f0f0f0'
        )
        self.connection_details.pack(fill='x')
    
    def create_advanced_settings_frame(self, parent):
        """Create advanced settings frame"""
        advanced_frame = ttk.LabelFrame(parent, text="Advanced Settings", padding=10)
        advanced_frame.pack(fill='both', expand=True)
        
        # Timeout settings
        timeout_frame = ttk.Frame(advanced_frame)
        timeout_frame.pack(fill='x', pady=2)
        
        ttk.Label(timeout_frame, text="Timeout (s):", width=15).pack(side='left')
        self.timeout = tk.StringVar(value="3.0")
        ttk.Entry(timeout_frame, textvariable=self.timeout, width=8).pack(side='left', padx=(5, 20))
        
        ttk.Label(timeout_frame, text="Retries:", width=10).pack(side='left')
        self.retries = tk.StringVar(value="3")
        ttk.Entry(timeout_frame, textvariable=self.retries, width=8).pack(side='left', padx=5)
        
        # Frame delay (RTU specific)
        delay_frame = ttk.Frame(advanced_frame)
        delay_frame.pack(fill='x', pady=2)
        
        ttk.Label(delay_frame, text="Frame Delay (ms):", width=15).pack(side='left')
        self.frame_delay = tk.StringVar(value="10")
        ttk.Entry(delay_frame, textvariable=self.frame_delay, width=8).pack(side='left', padx=5)
    
    def on_connection_type_changed(self):
        """Handle connection type change"""
        conn_type = self.connection_type.get()
        
        # Hide all parameter frames
        self.tcp_frame.pack_forget()
        self.rtu_frame.pack_forget()
        
        # Show selected frame
        if conn_type == "tcp":
            self.tcp_frame.pack(fill='x')
        else:
            self.rtu_frame.pack(fill='x')
        
        self.logger.info(f"Connection type changed to: {conn_type}")
    
    def on_auto_reconnect_changed(self):
        """Handle auto-reconnect setting change"""
        self.auto_reconnect = self.auto_reconnect_var.get()
        self.logger.info(f"Auto-reconnect: {self.auto_reconnect}")
    
    def connect(self):
        """Connect to Modbus device"""
        try:
            # Create modbus client based on connection type
            conn_type = self.connection_type.get()
            
            if conn_type == "tcp":
                config = {
                    'type': 'tcp',
                    'host': self.tcp_ip.get(),
                    'port': int(self.tcp_port.get()),
                    'unit_id': int(self.tcp_unit_id.get()),
                    'timeout': float(self.timeout.get()),
                    'retries': int(self.retries.get())
                }
            else:  # RTU
                config = {
                    'type': 'rtu',
                    'port': self.rtu_port.get(),
                    'baudrate': int(self.rtu_baudrate.get()),
                    'parity': self.rtu_parity.get(),
                    'databits': int(self.rtu_databits.get()),
                    'stopbits': int(self.rtu_stopbits.get()),
                    'unit_id': int(self.rtu_unit_id.get()),
                    'timeout': float(self.timeout.get()),
                    'retries': int(self.retries.get())
                }
            
            # Create and connect client
            self.modbus_client = ModbusClientWrapper(config)
            
            # Connect in separate thread to avoid UI blocking
            self.connection_thread = threading.Thread(target=self._connect_thread)
            self.connection_thread.daemon = True
            self.connection_thread.start()
            
            # Update UI immediately
            self.connect_btn.config(state='disabled', text="Connecting...")
            self.update_status("Connecting...", "orange")
            
        except Exception as e:
            self.logger.error(f"Connection error: {e}")
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")
    
    def _connect_thread(self):
        """Connection thread to avoid blocking UI"""
        try:
            success = self.modbus_client.connect()
            
            # Update UI in main thread
            self.frame.after(0, self._connection_result, success)
            
        except Exception as e:
            self.frame.after(0, self._connection_error, str(e))
    
    def _connection_result(self, success):
        """Handle connection result in main thread"""
        if success:
            self.connect_btn.config(state='disabled', text="Connect")
            self.disconnect_btn.config(state='normal')
            self.update_status("Connected", "green")
            self.update_connection_details("Successfully connected to drive")
            
            # Notify other tabs
            if self.client_callback:
                self.client_callback(self.modbus_client)
            
            self.logger.info("Successfully connected to Modbus device")
        else:
            self.connect_btn.config(state='normal', text="Connect")
            self.update_status("Connection Failed", "red")
            self.update_connection_details("Failed to connect to drive")
            self.logger.error("Failed to connect to Modbus device")
    
    def _connection_error(self, error_msg):
        """Handle connection error in main thread"""
        self.connect_btn.config(state='normal', text="Connect")
        self.update_status("Connection Error", "red")
        self.update_connection_details(f"Connection error: {error_msg}")
        messagebox.showerror("Connection Error", f"Failed to connect: {error_msg}")
    
    def disconnect(self):
        """Disconnect from Modbus device"""
        try:
            if self.modbus_client:
                self.modbus_client.disconnect()
                self.modbus_client = None
            
            self.connect_btn.config(state='normal')
            self.disconnect_btn.config(state='disabled')
            self.update_status("Disconnected", "red")
            self.update_connection_details("Disconnected from drive")
            
            # Notify other tabs
            if self.client_callback:
                self.client_callback(None)
            
            self.logger.info("Disconnected from Modbus device")
            
        except Exception as e:
            self.logger.error(f"Disconnect error: {e}")
            messagebox.showerror("Disconnect Error", f"Failed to disconnect: {str(e)}")
    
    def test_connection(self):
        """Test current connection"""
        if not self.modbus_client or not self.modbus_client.is_connected():
            messagebox.showwarning("Test Connection", "Not connected to any device")
            return
        
        try:
            # Try to read a simple register (Status Word - parameter 6-10)
            result = self.modbus_client.read_holding_registers(6010, 1)
            
            if result and not result.isError():
                messagebox.showinfo("Test Connection", "Connection test successful!")
                self.update_connection_details("Connection test: PASSED")
            else:
                messagebox.showwarning("Test Connection", "Connection test failed - no response")
                self.update_connection_details("Connection test: FAILED")
                
        except Exception as e:
            self.logger.error(f"Connection test error: {e}")
            messagebox.showerror("Test Connection", f"Connection test error: {str(e)}")
    
    def update_status(self, status_text, color="black"):
        """Update connection status display"""
        self.status_indicator.config(text=f"● {status_text}", fg=color)
    
    def update_connection_details(self, details):
        """Update connection details text"""
        self.connection_details.config(state='normal')
        self.connection_details.delete(1.0, tk.END)
        
        timestamp = time.strftime("%H:%M:%S")
        self.connection_details.insert(tk.END, f"[{timestamp}] {details}\n")
        
        self.connection_details.config(state='disabled')
        self.connection_details.see(tk.END)
    
    def set_client_callback(self, callback):
        """Set callback for client changes"""
        self.client_callback = callback
    
    def get_modbus_client(self):
        """Get current modbus client"""
        return self.modbus_client
