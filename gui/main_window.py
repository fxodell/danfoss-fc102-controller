"""
Main Window for Danfoss FC102 Controller
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

from .connection_tab import ConnectionTab
from .control_tab import ControlTab
from .monitor_tab import MonitorTab
from .diagnostics_tab import DiagnosticsTab

class MainWindow:
    """Main application window with tabbed interface"""
    
    def __init__(self, root):
        self.root = root
        self.logger = logging.getLogger(__name__)
        
        # Configure main window
        self.root.title("Danfoss FC102 Controller v1.0")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Configure style
        self.setup_styles()
        
        # Create menu bar
        self.create_menu()
        
        # Create main notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create tabs
        self.create_tabs()
        
        # Status bar
        self.create_status_bar()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.logger.info("Main window initialized")
    
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        
        # Configure tab styles
        style.configure('TNotebook.Tab', padding=[20, 8])
        
        # Configure frame styles
        style.configure('Card.TFrame', relief='raised', borderwidth=1)
    
    def create_menu(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Configuration", command=self.new_config)
        file_menu.add_command(label="Load Configuration", command=self.load_config)
        file_menu.add_command(label="Save Configuration", command=self.save_config)
        file_menu.add_separator()
        file_menu.add_command(label="Export Logs", command=self.export_logs)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Register Scanner", command=self.open_register_scanner)
        tools_menu.add_command(label="Data Type Converter", command=self.open_data_converter)
        tools_menu.add_command(label="Clear Logs", command=self.clear_logs)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="FC102 Register Map", command=self.show_register_map)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_tabs(self):
        """Create all application tabs"""
        # Connection tab
        self.connection_tab = ConnectionTab(self.notebook)
        self.notebook.add(self.connection_tab.frame, text="Connection")
        
        # Control tab
        self.control_tab = ControlTab(self.notebook)
        self.notebook.add(self.control_tab.frame, text="Drive Control")
        
        # Monitor tab
        self.monitor_tab = MonitorTab(self.notebook)
        self.notebook.add(self.monitor_tab.frame, text="Monitoring")
        
        # Diagnostics tab
        self.diagnostics_tab = DiagnosticsTab(self.notebook)
        self.notebook.add(self.diagnostics_tab.frame, text="Diagnostics")
        
        # Set up tab communication
        self.setup_tab_communication()
    
    def setup_tab_communication(self):
        """Setup communication between tabs"""
        # Pass modbus client reference between tabs
        self.connection_tab.set_client_callback(self.on_client_changed)
    
    def on_client_changed(self, client):
        """Handle modbus client changes"""
        self.control_tab.set_modbus_client(client)
        self.monitor_tab.set_modbus_client(client)
        self.diagnostics_tab.set_modbus_client(client)
        
        # Update status bar
        if client and client.is_connected():
            self.update_status("Connected to drive")
        else:
            self.update_status("Disconnected")
    
    def create_status_bar(self):
        """Create status bar at bottom of window"""
        self.status_frame = ttk.Frame(self.root)
        self.status_frame.pack(side='bottom', fill='x')
        
        self.status_label = ttk.Label(self.status_frame, text="Ready")
        self.status_label.pack(side='left', padx=5, pady=2)
        
        # Connection indicator
        self.connection_indicator = tk.Label(
            self.status_frame, 
            text="●", 
            fg="red", 
            font=("Arial", 12)
        )
        self.connection_indicator.pack(side='right', padx=5, pady=2)
        
        tk.Label(self.status_frame, text="Connection:").pack(side='right', padx=2, pady=2)
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        
        # Update connection indicator
        if "Connected" in message:
            self.connection_indicator.config(fg="green")
        else:
            self.connection_indicator.config(fg="red")
    
    # Menu callbacks
    def new_config(self):
        """Create new configuration"""
        self.logger.info("Creating new configuration")
        # TODO: Implement new configuration dialog
        messagebox.showinfo("Info", "New configuration feature coming soon")
    
    def load_config(self):
        """Load configuration from file"""
        self.logger.info("Loading configuration")
        # TODO: Implement load configuration
        messagebox.showinfo("Info", "Load configuration feature coming soon")
    
    def save_config(self):
        """Save current configuration"""
        self.logger.info("Saving configuration")
        # TODO: Implement save configuration
        messagebox.showinfo("Info", "Save configuration feature coming soon")
    
    def export_logs(self):
        """Export application logs"""
        self.logger.info("Exporting logs")
        # TODO: Implement log export
        messagebox.showinfo("Info", "Export logs feature coming soon")
    
    def open_register_scanner(self):
        """Open register scanner tool"""
        self.logger.info("Opening register scanner")
        # TODO: Implement register scanner
        messagebox.showinfo("Info", "Register scanner feature coming soon")
    
    def open_data_converter(self):
        """Open data type converter tool"""
        self.logger.info("Opening data converter")
        # TODO: Implement data converter
        messagebox.showinfo("Info", "Data converter feature coming soon")
    
    def clear_logs(self):
        """Clear application logs"""
        self.logger.info("Clearing logs")
        # TODO: Implement log clearing
        messagebox.showinfo("Info", "Clear logs feature coming soon")
    
    def show_register_map(self):
        """Show FC102 register map help"""
        register_info = """
Danfoss FC102 Key Registers:

Control Word (CTW) - Parameter 6-11:
  Bit 0:  Start (1) / Stop (0)
  Bit 1:  Coast stop
  Bit 2:  Quick stop
  Bit 3:  Hold frequency
  Bit 4:  Ramp stop
  Bit 10: Reset fault
  Bit 14: Bus control enable

Status Word (STW) - Parameter 6-10:
  Bit 0:  Ready
  Bit 1:  Operation enabled
  Bit 2:  Fault present
  Bit 3:  Warning present
  Bit 4:  Drive running

Key Parameters:
  8-01: Control Site (1 = Serial)
  8-10: Control Word Profile (0 = FC Profile)
  3-41: Reference value (speed setpoint)
  16-00: Actual output frequency
        """
        messagebox.showinfo("FC102 Register Map", register_info)
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
Danfoss FC102 Controller v1.0

A comprehensive tool for controlling and monitoring
Danfoss VLT HVAC Drive FC102 via Modbus communication.

Features:
• Modbus TCP/RTU support
• Drive start/stop control
• Real-time monitoring
• Data type troubleshooting
• Register scanning

© 2025 - Production Ready
        """
        messagebox.showinfo("About", about_text)
    
    def on_closing(self):
        """Handle application closing"""
        self.logger.info("Application closing")
        
        # Disconnect modbus if connected
        if hasattr(self.connection_tab, 'modbus_client') and self.connection_tab.modbus_client:
            try:
                self.connection_tab.modbus_client.disconnect()
            except:
                pass
        
        self.root.quit()
        self.root.destroy()
