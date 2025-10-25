#!/usr/bin/env python3
"""
File Utilities

Common file handling and processing utilities for the migration toolkit.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd

logger = logging.getLogger(__name__)

class FileUtils:
    """Utility class for file operations."""
    
    @staticmethod
    def ensure_directory(path: str) -> Path:
        """Ensure directory exists, create if it doesn't."""
        path_obj = Path(path)
        path_obj.mkdir(parents=True, exist_ok=True)
        return path_obj
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict[str, Any]:
        """Get comprehensive file information."""
        path = Path(file_path)
        
        if not path.exists():
            return {"exists": False}
        
        stat = path.stat()
        return {
            "exists": True,
            "name": path.name,
            "stem": path.stem,
            "suffix": path.suffix,
            "size": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "modified": stat.st_mtime,
            "created": stat.st_ctime,
            "is_file": path.is_file(),
            "is_dir": path.is_dir()
        }
    
    @staticmethod
    def load_json(file_path: str) -> Dict:
        """Load JSON file safely."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load JSON file {file_path}: {e}")
            return {}
    
    @staticmethod
    def save_json(data: Dict, file_path: str, indent: int = 2) -> bool:
        """Save data to JSON file safely."""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save JSON file {file_path}: {e}")
            return False
    
    @staticmethod
    def load_data_file(file_path: str) -> Optional[pd.DataFrame]:
        """Load data file (CSV, Excel) safely."""
        try:
            path = Path(file_path)
            
            if path.suffix.lower() == '.csv':
                return pd.read_csv(file_path)
            elif path.suffix.lower() in ['.xlsx', '.xls']:
                return pd.read_excel(file_path)
            else:
                logger.error(f"Unsupported file format: {path.suffix}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load data file {file_path}: {e}")
            return None
    
    @staticmethod
    def save_data_file(df: pd.DataFrame, file_path: str) -> bool:
        """Save DataFrame to file safely."""
        try:
            path = Path(file_path)
            
            if path.suffix.lower() == '.csv':
                df.to_csv(file_path, index=False)
            elif path.suffix.lower() in ['.xlsx', '.xls']:
                df.to_excel(file_path, index=False)
            else:
                logger.error(f"Unsupported file format: {path.suffix}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save data file {file_path}: {e}")
            return False
    
    @staticmethod
    def find_files(directory: str, extensions: List[str] = None) -> List[str]:
        """Find files in directory with specified extensions."""
        if extensions is None:
            extensions = ['.csv', '.xlsx', '.xls', '.json']
        
        path = Path(directory)
        if not path.exists():
            return []
        
        files = []
        for ext in extensions:
            files.extend([str(p) for p in path.glob(f"*{ext}")])
        
        return sorted(files)
    
    @staticmethod
    def backup_file(file_path: str, backup_dir: str = None) -> Optional[str]:
        """Create backup of file."""
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            if backup_dir is None:
                backup_dir = path.parent / "backups"
            
            backup_path = Path(backup_dir)
            backup_path.mkdir(parents=True, exist_ok=True)
            
            backup_file = backup_path / f"{path.stem}_backup_{path.suffix}"
            
            # Copy file
            import shutil
            shutil.copy2(file_path, backup_file)
            
            return str(backup_file)
            
        except Exception as e:
            logger.error(f"Failed to backup file {file_path}: {e}")
            return None
