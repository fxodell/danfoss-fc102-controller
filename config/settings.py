"""
Application settings for Danfoss FC102 Controller
"""

import os
import json
import logging
from typing import Dict, Any, Optional

class Settings:
    """Application settings manager"""
    
    def __init__(self, config_file: str = "config/app_settings.json"):
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        self._settings = self._load_default_settings()
        self.load_settings()
    
    def _load_default_settings(self) -> Dict[str, Any]:
        """Load default application settings"""
        return {
            "application": {
                "name": "Danfoss FC102 Controller",
                "version": "1.0.0",
                "window_geometry": "1200x800",
                "theme": "default"
            },
            "connection": {
                "default_type": "tcp",
                "auto_connect": False,
                "connection_timeout": 3.0,
                "retry_attempts": 3,
                "tcp": {
                    "default_host": "192.168.1.100",
                    "default_port": 502,
                    "default_unit_id": 1
                },
                "rtu": {
                    "default_port": "COM1",
                    "default_baudrate": 9600,
                    "default_parity": "E",
                    "default_databits": 8,
                    "default_stopbits": 1,
                    "default_unit_id": 1
                }
            },
            "monitoring": {
                "default_update_interval": 1.0,
                "max_log_entries": 1000,
                "auto_start_monitoring": False,
                "save_data_log": True
            },
            "diagnostics": {
                "default_scan_delay": 0.1,
                "max_scan_range": 1000,
                "show_valid_only": True
            },
            "logging": {
                "log_level": "INFO",
                "log_to_file": True,
                "log_directory": "logs",
                "max_log_files": 5,
                "max_log_size_mb": 10
            },
            "ui": {
                "confirm_dangerous_operations": True,
                "show_tooltips": True,
                "remember_window_position": True,
                "last_tab": 0
            },
            "drive": {
                "default_max_frequency": 60.0,
                "default_ramp_time": 10.0,
                "safety_limits_enabled": True
            }
        }
    
    def load_settings(self) -> bool:
        """
        Load settings from file
        
        Returns:
            bool: True if settings loaded successfully, False otherwise
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    file_settings = json.load(f)
                
                # Merge with defaults (file settings override defaults)
                self._merge_settings(self._settings, file_settings)
                
                self.logger.info(f"Settings loaded from {self.config_file}")
                return True
            else:
                self.logger.info("Settings file not found, using defaults")
                return False
                
        except Exception as e:
            self.logger.error(f"Error loading settings: {e}")
            return False
    
    def save_settings(self) -> bool:
        """
        Save current settings to file
        
        Returns:
            bool: True if settings saved successfully, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w') as f:
                json.dump(self._settings, f, indent=2)
            
            self.logger.info(f"Settings saved to {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving settings: {e}")
            return False
    
    def _merge_settings(self, default: Dict[str, Any], override: Dict[str, Any]):
        """Recursively merge settings dictionaries"""
        for key, value in override.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_settings(default[key], value)
            else:
                default[key] = value
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get setting value using dot notation
        
        Args:
            key_path: Dot-separated path to setting (e.g., 'connection.tcp.default_host')
            default: Default value if key not found
            
        Returns:
            Setting value or default
        """
        try:
            keys = key_path.split('.')
            value = self._settings
            
            for key in keys:
                value = value[key]
            
            return value
            
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> bool:
        """
        Set setting value using dot notation
        
        Args:
            key_path: Dot-separated path to setting
            value: Value to set
            
        Returns:
            bool: True if setting was set successfully
        """
        try:
            keys = key_path.split('.')
            current = self._settings
            
            # Navigate to parent dictionary
            for key in keys[:-1]:
                if key not in current:
                    current[key] = {}
                current = current[key]
            
            # Set the value
            current[keys[-1]] = value
            return True
            
        except Exception as e:
            self.logger.error(f"Error setting {key_path}: {e}")
            return False
    
    def get_connection_config(self, conn_type: str) -> Dict[str, Any]:
        """
        Get connection configuration for specified type
        
        Args:
            conn_type: Connection type ('tcp' or 'rtu')
            
        Returns:
            Dictionary with connection parameters
        """
        base_config = {
            'timeout': self.get('connection.connection_timeout', 3.0),
            'retries': self.get('connection.retry_attempts', 3)
        }
        
        if conn_type.lower() == 'tcp':
            base_config.update({
                'type': 'tcp',
                'host': self.get('connection.tcp.default_host', '192.168.1.100'),
                'port': self.get('connection.tcp.default_port', 502),
                'unit_id': self.get('connection.tcp.default_unit_id', 1)
            })
        elif conn_type.lower() == 'rtu':
            base_config.update({
                'type': 'rtu',
                'port': self.get('connection.rtu.default_port', 'COM1'),
                'baudrate': self.get('connection.rtu.default_baudrate', 9600),
                'parity': self.get('connection.rtu.default_parity', 'E'),
                'databits': self.get('connection.rtu.default_databits', 8),
                'stopbits': self.get('connection.rtu.default_stopbits', 1),
                'unit_id': self.get('connection.rtu.default_unit_id', 1)
            })
        
        return base_config
    
    def update_connection_defaults(self, conn_type: str, config: Dict[str, Any]):
        """
        Update default connection settings
        
        Args:
            conn_type: Connection type ('tcp' or 'rtu')
            config: Configuration dictionary to save as defaults
        """
        if conn_type.lower() == 'tcp':
            self.set('connection.tcp.default_host', config.get('host'))
            self.set('connection.tcp.default_port', config.get('port'))
            self.set('connection.tcp.default_unit_id', config.get('unit_id'))
        elif conn_type.lower() == 'rtu':
            self.set('connection.rtu.default_port', config.get('port'))
            self.set('connection.rtu.default_baudrate', config.get('baudrate'))
            self.set('connection.rtu.default_parity', config.get('parity'))
            self.set('connection.rtu.default_databits', config.get('databits'))
            self.set('connection.rtu.default_stopbits', config.get('stopbits'))
            self.set('connection.rtu.default_unit_id', config.get('unit_id'))
        
        self.set('connection.connection_timeout', config.get('timeout'))
        self.set('connection.retry_attempts', config.get('retries'))
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self._settings = self._load_default_settings()
        self.logger.info("Settings reset to defaults")
    
    def export_settings(self, file_path: str) -> bool:
        """
        Export settings to a file
        
        Args:
            file_path: Path to export file
            
        Returns:
            bool: True if export successful
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(self._settings, f, indent=2)
            
            self.logger.info(f"Settings exported to {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting settings: {e}")
            return False
    
    def import_settings(self, file_path: str) -> bool:
        """
        Import settings from a file
        
        Args:
            file_path: Path to import file
            
        Returns:
            bool: True if import successful
        """
        try:
            with open(file_path, 'r') as f:
                imported_settings = json.load(f)
            
            # Merge with current settings
            self._merge_settings(self._settings, imported_settings)
            
            self.logger.info(f"Settings imported from {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error importing settings: {e}")
            return False

# Global settings instance
_settings_instance: Optional[Settings] = None

def get_settings() -> Settings:
    """Get global settings instance"""
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance
