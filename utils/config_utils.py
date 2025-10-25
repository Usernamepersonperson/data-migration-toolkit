#!/usr/bin/env python3
"""
Configuration Utilities

Configuration management utilities for the migration toolkit.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ConfigUtils:
    """Utility class for configuration management."""
    
    @staticmethod
    def load_config(config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config from {config_path}: {e}")
            return {}
    
    @staticmethod
    def save_config(config: Dict[str, Any], config_path: str) -> bool:
        """Save configuration to JSON file."""
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save config to {config_path}: {e}")
            return False
    
    @staticmethod
    def get_default_config() -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "data_validation": {
                "remove_duplicates": True,
                "fill_missing_values": True,
                "standardize_formats": True,
                "trim_whitespace": True
            },
            "oracle": {
                "host": "localhost",
                "port": 1521,
                "service_name": "ORCL",
                "username": "",
                "password": ""
            },
            "file_processing": {
                "supported_formats": [".csv", ".xlsx", ".xls"],
                "encoding": "utf-8",
                "chunk_size": 10000
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(levelname)s - %(message)s",
                "file": "migration.log"
            }
        }
    
    @staticmethod
    def merge_configs(base_config: Dict[str, Any], 
                     override_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries."""
        merged = base_config.copy()
        
        for key, value in override_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = ConfigUtils.merge_configs(merged[key], value)
            else:
                merged[key] = value
        
        return merged
    
    @staticmethod
    def get_env_config() -> Dict[str, Any]:
        """Get configuration from environment variables."""
        env_config = {}
        
        # Oracle configuration
        if os.getenv('ORACLE_HOST'):
            env_config['oracle'] = {
                'host': os.getenv('ORACLE_HOST'),
                'port': int(os.getenv('ORACLE_PORT', 1521)),
                'service_name': os.getenv('ORACLE_SERVICE', 'ORCL'),
                'username': os.getenv('ORACLE_USERNAME', ''),
                'password': os.getenv('ORACLE_PASSWORD', '')
            }
        
        # Logging configuration
        if os.getenv('LOG_LEVEL'):
            env_config['logging'] = {
                'level': os.getenv('LOG_LEVEL', 'INFO')
            }
        
        return env_config
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration structure."""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check required sections
        required_sections = ['data_validation', 'file_processing', 'logging']
        for section in required_sections:
            if section not in config:
                validation_result['warnings'].append(f"Missing configuration section: {section}")
        
        # Validate Oracle configuration if present
        if 'oracle' in config:
            oracle_config = config['oracle']
            required_oracle_fields = ['host', 'port', 'service_name']
            for field in required_oracle_fields:
                if field not in oracle_config:
                    validation_result['errors'].append(f"Missing Oracle configuration field: {field}")
                    validation_result['valid'] = False
        
        return validation_result
