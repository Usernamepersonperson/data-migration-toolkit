#!/usr/bin/env python3
"""
CSV Data Cleaner

Cleans and standardizes CSV data for migration purposes.
Handles common data quality issues like missing values, formatting inconsistencies,
and data type standardization.

Usage:
    python csv_cleaner.py --input data.csv --output cleaned_data.csv
    python csv_cleaner.py --input data.csv --config cleaning_rules.json --output cleaned_data.csv
"""

import pandas as pd
import argparse
import logging
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('csv_cleaning.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CSVCleaner:
    def __init__(self, config: Dict = None):
        self.config = config or self._get_default_config()
        self.cleaning_stats = {
            'rows_processed': 0,
            'rows_cleaned': 0,
            'columns_processed': 0,
            'missing_values_filled': 0,
            'format_standardized': 0,
            'duplicates_removed': 0
        }
        self.errors = []
        self.warnings = []
    
    def _get_default_config(self) -> Dict:
        """Get default cleaning configuration."""
        return {
            'remove_duplicates': True,
            'fill_missing_values': True,
            'standardize_formats': True,
            'trim_whitespace': True,
            'normalize_case': False,
            'date_format': '%Y-%m-%d',
            'numeric_precision': 2,
            'text_columns': [],
            'numeric_columns': [],
            'date_columns': [],
            'id_columns': []
        }
    
    def clean_file(self, input_file: str, output_file: str = None) -> Dict:
        """
        Clean CSV file according to configuration.
        
        Args:
            input_file: Path to input CSV file
            output_file: Path to output cleaned CSV file
            
        Returns:
            Dictionary containing cleaning results and statistics
        """
        logger.info(f"Starting CSV cleaning for {input_file}")
        
        try:
            # Load CSV file
            df = pd.read_csv(input_file)
            logger.info(f"Loaded {len(df)} rows and {len(df.columns)} columns")
            
            # Store original shape
            original_shape = df.shape
            
            # Apply cleaning operations
            df = self._trim_whitespace(df)
            df = self._standardize_formats(df)
            df = self._fill_missing_values(df)
            df = self._normalize_case(df)
            df = self._remove_duplicates(df)
            df = self._validate_data_types(df)
            
            # Save cleaned file
            if output_file:
                df.to_csv(output_file, index=False)
                logger.info(f"Cleaned data saved to {output_file}")
            
            # Generate results
            results = {
                'input_file': input_file,
                'output_file': output_file,
                'original_shape': original_shape,
                'cleaned_shape': df.shape,
                'statistics': self.cleaning_stats.copy(),
                'errors': self.errors.copy(),
                'warnings': self.warnings.copy()
            }
            
            logger.info("CSV cleaning completed successfully")
            return results
            
        except Exception as e:
            error_msg = f"Error during CSV cleaning: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"error": error_msg}
    
    def _trim_whitespace(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove leading/trailing whitespace from string columns."""
        if not self.config.get('trim_whitespace', True):
            return df
        
        logger.info("Trimming whitespace from string columns")
        
        for col in df.columns:
            if df[col].dtype == 'object':  # String columns
                df[col] = df[col].astype(str).str.strip()
                self.cleaning_stats['format_standardized'] += 1
        
        return df
    
    def _standardize_formats(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize data formats according to configuration."""
        if not self.config.get('standardize_formats', True):
            return df
        
        logger.info("Standardizing data formats")
        
        # Standardize date columns
        date_columns = self.config.get('date_columns', [])
        for col in date_columns:
            if col in df.columns:
                df[col] = self._standardize_dates(df[col])
        
        # Standardize numeric columns
        numeric_columns = self.config.get('numeric_columns', [])
        for col in numeric_columns:
            if col in df.columns:
                df[col] = self._standardize_numeric(df[col])
        
        # Standardize ID columns
        id_columns = self.config.get('id_columns', [])
        for col in id_columns:
            if col in df.columns:
                df[col] = self._standardize_ids(df[col])
        
        return df
    
    def _fill_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill missing values according to configuration."""
        if not self.config.get('fill_missing_values', True):
            return df
        
        logger.info("Filling missing values")
        
        missing_count = df.isnull().sum().sum()
        
        # Fill missing values based on column type
        for col in df.columns:
            if df[col].isnull().any():
                if col in self.config.get('numeric_columns', []):
                    df[col].fillna(0, inplace=True)
                elif col in self.config.get('date_columns', []):
                    df[col].fillna('', inplace=True)
                elif col in self.config.get('text_columns', []):
                    df[col].fillna('', inplace=True)
                else:
                    # Auto-detect and fill
                    if df[col].dtype in ['int64', 'float64']:
                        df[col].fillna(0, inplace=True)
                    else:
                        df[col].fillna('', inplace=True)
        
        self.cleaning_stats['missing_values_filled'] = missing_count
        return df
    
    def _normalize_case(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize case for text columns."""
        if not self.config.get('normalize_case', False):
            return df
        
        logger.info("Normalizing case for text columns")
        
        text_columns = self.config.get('text_columns', [])
        for col in text_columns:
            if col in df.columns and df[col].dtype == 'object':
                df[col] = df[col].str.title()  # Title case
        
        return df
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows."""
        if not self.config.get('remove_duplicates', True):
            return df
        
        original_count = len(df)
        df = df.drop_duplicates()
        removed_count = original_count - len(df)
        
        if removed_count > 0:
            logger.info(f"Removed {removed_count} duplicate rows")
            self.cleaning_stats['duplicates_removed'] = removed_count
        
        return df
    
    def _validate_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and convert data types."""
        logger.info("Validating data types")
        
        # Convert numeric columns
        numeric_columns = self.config.get('numeric_columns', [])
        for col in numeric_columns:
            if col in df.columns:
                try:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                except Exception as e:
                    self.warnings.append(f"Could not convert {col} to numeric: {e}")
        
        # Convert date columns
        date_columns = self.config.get('date_columns', [])
        for col in date_columns:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                except Exception as e:
                    self.warnings.append(f"Could not convert {col} to datetime: {e}")
        
        return df
    
    def _standardize_dates(self, series: pd.Series) -> pd.Series:
        """Standardize date format."""
        try:
            return pd.to_datetime(series, errors='coerce').dt.strftime(self.config.get('date_format', '%Y-%m-%d'))
        except Exception as e:
            self.warnings.append(f"Date standardization failed: {e}")
            return series
    
    def _standardize_numeric(self, series: pd.Series) -> pd.Series:
        """Standardize numeric format."""
        try:
            numeric_series = pd.to_numeric(series, errors='coerce')
            precision = self.config.get('numeric_precision', 2)
            return numeric_series.round(precision)
        except Exception as e:
            self.warnings.append(f"Numeric standardization failed: {e}")
            return series
    
    def _standardize_ids(self, series: pd.Series) -> pd.Series:
        """Standardize ID format."""
        try:
            # Remove special characters and normalize
            return series.astype(str).str.replace(r'[^A-Za-z0-9]', '', regex=True).str.upper()
        except Exception as e:
            self.warnings.append(f"ID standardization failed: {e}")
            return series
    
    def generate_cleaning_report(self, results: Dict, report_file: str = "cleaning_report.json"):
        """Generate detailed cleaning report."""
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Cleaning report saved to {report_file}")

def main():
    parser = argparse.ArgumentParser(description="CSV Data Cleaner")
    parser.add_argument("--input", required=True, help="Input CSV file path")
    parser.add_argument("--output", help="Output CSV file path")
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--report", help="Cleaning report output file")
    
    args = parser.parse_args()
    
    # Validate input file
    if not Path(args.input).exists():
        logger.error(f"Input file not found: {args.input}")
        sys.exit(1)
    
    # Load configuration
    config = {}
    if args.config:
        try:
            with open(args.config, 'r') as f:
                config = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config file: {e}")
            sys.exit(1)
    
    # Set default output file if not provided
    if not args.output:
        input_path = Path(args.input)
        args.output = input_path.parent / f"cleaned_{input_path.name}"
    
    # Run cleaning
    cleaner = CSVCleaner(config)
    results = cleaner.clean_file(args.input, args.output)
    
    if "error" in results:
        logger.error(f"Cleaning failed: {results['error']}")
        sys.exit(1)
    
    # Generate report
    if args.report:
        cleaner.generate_cleaning_report(results, args.report)
    
    # Print summary
    stats = results.get('statistics', {})
    print(f"\nCSV Cleaning Summary:")
    print(f"Original Shape: {results.get('original_shape', (0, 0))}")
    print(f"Cleaned Shape: {results.get('cleaned_shape', (0, 0))}")
    print(f"Missing Values Filled: {stats.get('missing_values_filled', 0)}")
    print(f"Duplicates Removed: {stats.get('duplicates_removed', 0)}")
    print(f"Format Standardizations: {stats.get('format_standardized', 0)}")
    
    if results.get('warnings'):
        print(f"Warnings: {len(results['warnings'])}")
        for warning in results['warnings'][:3]:  # Show first 3 warnings
            print(f"  - {warning}")

if __name__ == "__main__":
    main()
