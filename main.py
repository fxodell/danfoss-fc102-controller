#!/usr/bin/env python3
"""
Danfoss FC102 Controller
Main application entry point
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.logging_config import setup_logging
from gui.main_window import MainWindow

def main():
    """Main application entry point"""
    try:
        # Setup logging
        setup_logging()
        logger = logging.getLogger(__name__)
        logger.info("Starting Danfoss FC102 Controller")
        
        # Create main window
        root = tk.Tk()
        app = MainWindow(root)
        
        # Start the application
        root.mainloop()
        
    except Exception as e:
        error_msg = f"Failed to start application: {str(e)}"
        print(error_msg)
        messagebox.showerror("Startup Error", error_msg)
        sys.exit(1)

if __name__ == "__main__":
    main()
