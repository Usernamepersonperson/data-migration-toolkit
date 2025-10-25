#!/usr/bin/env python3
"""
Data Utilities

Common data manipulation and validation utilities for the migration toolkit.
"""

import pandas as pd
import numpy as np
import re
from typing import Dict, List, Optional, Any, Union
import logging

logger = logging.getLogger(__name__)

class DataUtils:
    """Utility class for data operations."""
    
    @staticmethod
    def clean_string(value: str) -> str:
        """Clean string value by removing extra whitespace and normalizing."""
        if pd.isna(value) or not isinstance(value, str):
            return ""
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', str(value).strip())
        
        # Remove non-printable characters
        cleaned = re.sub(r'[^\x20-\x7E]', '', cleaned)
        
        return cleaned
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        if pd.isna(email) or not isinstance(email, str):
            return False
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email.strip()))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format."""
        if pd.isna(phone) or not isinstance(phone, str):
            return False
        
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', phone)
        
        # Check if it's a valid length (7-15 digits)
        return 7 <= len(digits) <= 15
    
    @staticmethod
    def validate_account_number(account: str, format_type: str = 'alphanumeric') -> bool:
        """Validate account number format."""
        if pd.isna(account) or not isinstance(account, str):
            return False
        
        account = str(account).strip()
        
        patterns = {
            'numeric': r'^\d+$',
            'alphanumeric': r'^[A-Za-z0-9]+$',
            'with_dashes': r'^[A-Za-z0-9\-]+$',
            'customer_format': r'^CUST-\d{6}$',
            'account_format': r'^ACC-\d{8}$'
        }
        
        pattern = patterns.get(format_type, patterns['alphanumeric'])
        return bool(re.match(pattern, account))
    
    @staticmethod
    def standardize_date(date_value: Any, input_format: str = None) -> Optional[str]:
        """Standardize date format."""
        if pd.isna(date_value):
            return None
        
        try:
            if isinstance(date_value, str):
                if input_format:
                    parsed_date = pd.to_datetime(date_value, format=input_format)
                else:
                    parsed_date = pd.to_datetime(date_value, infer_datetime_format=True)
            else:
                parsed_date = pd.to_datetime(date_value)
            
            return parsed_date.strftime('%Y-%m-%d')
            
        except Exception as e:
            logger.warning(f"Failed to standardize date {date_value}: {e}")
            return None
    
    @staticmethod
    def standardize_currency(amount: Any, currency_symbol: str = '$') -> Optional[float]:
        """Standardize currency amount."""
        if pd.isna(amount):
            return None
        
        try:
            # Convert to string and clean
            amount_str = str(amount).strip()
            
            # Remove currency symbols and commas
            cleaned = re.sub(r'[^\d.-]', '', amount_str)
            
            # Convert to float
            return float(cleaned)
            
        except Exception as e:
            logger.warning(f"Failed to standardize currency {amount}: {e}")
            return None
    
    @staticmethod
    def detect_data_type(series: pd.Series) -> str:
        """Detect the most appropriate data type for a series."""
        if series.empty:
            return 'object'
        
        # Check for numeric
        try:
            pd.to_numeric(series, errors='raise')
            return 'numeric'
        except:
            pass
        
        # Check for datetime
        try:
            pd.to_datetime(series, errors='raise')
            return 'datetime'
        except:
            pass
        
        # Check for boolean
        if series.dtype == 'bool':
            return 'boolean'
        
        # Default to object (string)
        return 'object'
    
    @staticmethod
    def find_duplicates(df: pd.DataFrame, subset: List[str] = None) -> pd.DataFrame:
        """Find duplicate rows in DataFrame."""
        if subset is None:
            subset = df.columns.tolist()
        
        return df[df.duplicated(subset=subset, keep=False)]
    
    @staticmethod
    def find_missing_values(df: pd.DataFrame) -> Dict[str, int]:
        """Find missing values in DataFrame."""
        missing = df.isnull().sum()
        return {col: int(count) for col, count in missing.items() if count > 0}
    
    @staticmethod
    def calculate_data_quality_score(df: pd.DataFrame) -> Dict[str, float]:
        """Calculate data quality score for DataFrame."""
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        duplicate_rows = df.duplicated().sum()
        
        completeness = (total_cells - missing_cells) / total_cells if total_cells > 0 else 0
        uniqueness = (len(df) - duplicate_rows) / len(df) if len(df) > 0 else 0
        
        overall_score = (completeness + uniqueness) / 2
        
        return {
            'completeness': completeness,
            'uniqueness': uniqueness,
            'overall_score': overall_score,
            'missing_cells': int(missing_cells),
            'duplicate_rows': int(duplicate_rows)
        }
    
    @staticmethod
    def generate_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
        """Generate comprehensive data summary."""
        summary = {
            'shape': df.shape,
            'columns': list(df.columns),
            'data_types': df.dtypes.to_dict(),
            'missing_values': DataUtils.find_missing_values(df),
            'duplicate_rows': int(df.duplicated().sum()),
            'data_quality': DataUtils.calculate_data_quality_score(df),
            'memory_usage': df.memory_usage(deep=True).sum(),
            'sample_data': df.head(3).to_dict('records')
        }
        
        return summary
    
    @staticmethod
    def merge_dataframes(df1: pd.DataFrame, df2: pd.DataFrame, 
                        on: Union[str, List[str]], 
                        how: str = 'inner') -> pd.DataFrame:
        """Merge two DataFrames with error handling."""
        try:
            return pd.merge(df1, df2, on=on, how=how)
        except Exception as e:
            logger.error(f"Failed to merge DataFrames: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def validate_dataframe_structure(df: pd.DataFrame, 
                                   required_columns: List[str] = None,
                                   data_types: Dict[str, str] = None) -> Dict[str, Any]:
        """Validate DataFrame structure against requirements."""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check required columns
        if required_columns:
            missing_columns = set(required_columns) - set(df.columns)
            if missing_columns:
                validation_result['valid'] = False
                validation_result['errors'].append(f"Missing required columns: {list(missing_columns)}")
        
        # Check data types
        if data_types:
            for col, expected_type in data_types.items():
                if col in df.columns:
                    actual_type = str(df[col].dtype)
                    if actual_type != expected_type:
                        validation_result['warnings'].append(
                            f"Column {col}: expected {expected_type}, got {actual_type}"
                        )
        
        return validation_result
