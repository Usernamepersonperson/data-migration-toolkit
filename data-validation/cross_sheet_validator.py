#!/usr/bin/env python3
"""
Cross-Sheet Data Validator

Validates data consistency across multiple Excel/CSV files.
Perfect for ensuring account numbers, billing info, and customer data
are consistent across different migration sheets.

Usage:
    python cross_sheet_validator.py --input-dir ./data --config config.json
    python cross_sheet_validator.py --files file1.xlsx file2.csv --key-column account_id
"""

import pandas as pd
import json
import argparse
import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('validation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CrossSheetValidator:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.validation_results = {}
        self.errors = []
        self.warnings = []
    
    def validate_files(self, file_paths: List[str], key_column: str = None) -> Dict:
        """
        Validate consistency across multiple files using a key column.
        
        Args:
            file_paths: List of file paths to validate
            key_column: Column name to use as primary key for comparison
            
        Returns:
            Dictionary containing validation results
        """
        logger.info(f"Starting validation of {len(file_paths)} files")
        
        # Load all files
        dataframes = {}
        for file_path in file_paths:
            try:
                df = self._load_file(file_path)
                dataframes[file_path] = df
                logger.info(f"Loaded {len(df)} rows from {file_path}")
            except Exception as e:
                error_msg = f"Failed to load {file_path}: {str(e)}"
                logger.error(error_msg)
                self.errors.append(error_msg)
                continue
        
        if not dataframes:
            logger.error("No files could be loaded successfully")
            return {"status": "error", "message": "No valid files found"}
        
        # Auto-detect key column if not provided
        if not key_column:
            key_column = self._detect_key_column(dataframes)
            logger.info(f"Auto-detected key column: {key_column}")
        
        # Perform validations
        results = {
            "total_files": len(dataframes),
            "key_column": key_column,
            "validations": {}
        }
        
        # Check for missing keys across files
        results["validations"]["missing_keys"] = self._check_missing_keys(
            dataframes, key_column
        )
        
        # Check for duplicate keys within files
        results["validations"]["duplicate_keys"] = self._check_duplicate_keys(
            dataframes, key_column
        )
        
        # Check for data inconsistencies
        results["validations"]["data_inconsistencies"] = self._check_data_inconsistencies(
            dataframes, key_column
        )
        
        # Generate summary
        results["summary"] = self._generate_summary(results["validations"])
        
        logger.info("Validation completed successfully")
        return results
    
    def _load_file(self, file_path: str) -> pd.DataFrame:
        """Load file based on extension."""
        path = Path(file_path)
        
        if path.suffix.lower() == '.csv':
            return pd.read_csv(file_path)
        elif path.suffix.lower() in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
    
    def _detect_key_column(self, dataframes: Dict[str, pd.DataFrame]) -> str:
        """Auto-detect the most likely key column."""
        common_columns = set.intersection(*[set(df.columns) for df in dataframes.values()])
        
        # Look for common key column names
        key_patterns = ['id', 'account', 'customer', 'key', 'code']
        
        for pattern in key_patterns:
            for col in common_columns:
                if pattern.lower() in col.lower():
                    return col
        
        # Fall back to first common column
        if common_columns:
            return list(common_columns)[0]
        
        raise ValueError("Could not detect a suitable key column")
    
    def _check_missing_keys(self, dataframes: Dict[str, pd.DataFrame], key_column: str) -> Dict:
        """Check for keys that exist in some files but not others."""
        all_keys = {}
        
        # Collect all keys from each file
        for file_path, df in dataframes.items():
            if key_column in df.columns:
                keys = set(df[key_column].dropna().astype(str))
                all_keys[file_path] = keys
            else:
                logger.warning(f"Key column '{key_column}' not found in {file_path}")
        
        # Find missing keys
        missing_keys = {}
        all_unique_keys = set.union(*all_keys.values()) if all_keys else set()
        
        for file_path, keys in all_keys.items():
            missing = all_unique_keys - keys
            if missing:
                missing_keys[file_path] = list(missing)
        
        return {
            "total_unique_keys": len(all_unique_keys),
            "missing_keys": missing_keys,
            "files_with_missing": len(missing_keys)
        }
    
    def _check_duplicate_keys(self, dataframes: Dict[str, pd.DataFrame], key_column: str) -> Dict:
        """Check for duplicate keys within each file."""
        duplicates = {}
        
        for file_path, df in dataframes.items():
            if key_column in df.columns:
                key_counts = df[key_column].value_counts()
                duplicate_keys = key_counts[key_counts > 1].index.tolist()
                
                if duplicate_keys:
                    duplicates[file_path] = {
                        "keys": duplicate_keys,
                        "count": len(duplicate_keys)
                    }
        
        return {
            "files_with_duplicates": len(duplicates),
            "duplicate_details": duplicates
        }
    
    def _check_data_inconsistencies(self, dataframes: Dict[str, pd.DataFrame], key_column: str) -> Dict:
        """Check for data inconsistencies across files."""
        inconsistencies = {}
        
        # Get common columns across all files
        common_columns = set.intersection(*[set(df.columns) for df in dataframes.values()])
        common_columns.discard(key_column)  # Exclude key column
        
        for col in common_columns:
            col_inconsistencies = []
            
            # Collect values for each key across files
            key_values = {}
            for file_path, df in dataframes.items():
                if col in df.columns:
                    for _, row in df.iterrows():
                        key = str(row[key_column])
                        value = str(row[col]) if pd.notna(row[col]) else None
                        
                        if key not in key_values:
                            key_values[key] = {}
                        key_values[key][file_path] = value
            
            # Check for inconsistencies
            for key, file_values in key_values.items():
                unique_values = set(v for v in file_values.values() if v is not None)
                if len(unique_values) > 1:
                    col_inconsistencies.append({
                        "key": key,
                        "values": file_values
                    })
            
            if col_inconsistencies:
                inconsistencies[col] = col_inconsistencies
        
        return {
            "columns_with_inconsistencies": len(inconsistencies),
            "details": inconsistencies
        }
    
    def _generate_summary(self, validations: Dict) -> Dict:
        """Generate validation summary."""
        summary = {
            "status": "success",
            "total_issues": 0,
            "critical_issues": 0,
            "warnings": 0
        }
        
        # Count issues
        if validations.get("missing_keys", {}).get("files_with_missing", 0) > 0:
            summary["critical_issues"] += 1
        
        if validations.get("duplicate_keys", {}).get("files_with_duplicates", 0) > 0:
            summary["critical_issues"] += 1
        
        summary["warnings"] = validations.get("data_inconsistencies", {}).get("columns_with_inconsistencies", 0)
        summary["total_issues"] = summary["critical_issues"] + summary["warnings"]
        
        if summary["critical_issues"] > 0:
            summary["status"] = "error"
        elif summary["warnings"] > 0:
            summary["status"] = "warning"
        
        return summary
    
    def save_report(self, results: Dict, output_file: str = "validation_report.json"):
        """Save validation results to file."""
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Validation report saved to {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Cross-Sheet Data Validator")
    parser.add_argument("--files", nargs="+", help="Files to validate")
    parser.add_argument("--input-dir", help="Directory containing files to validate")
    parser.add_argument("--key-column", help="Column to use as primary key")
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--output", default="validation_report.json", help="Output report file")
    
    args = parser.parse_args()
    
    # Load configuration if provided
    config = {}
    if args.config:
        try:
            with open(args.config, 'r') as f:
                config = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config file: {e}")
            sys.exit(1)
    
    # Determine files to validate
    file_paths = []
    if args.files:
        file_paths = args.files
    elif args.input_dir:
        input_dir = Path(args.input_dir)
        for ext in ['*.csv', '*.xlsx', '*.xls']:
            file_paths.extend(input_dir.glob(ext))
        file_paths = [str(p) for p in file_paths]
    else:
        logger.error("Please provide either --files or --input-dir")
        sys.exit(1)
    
    if not file_paths:
        logger.error("No files found to validate")
        sys.exit(1)
    
    # Run validation
    validator = CrossSheetValidator(config)
    results = validator.validate_files(file_paths, args.key_column)
    
    # Save report
    validator.save_report(results, args.output)
    
    # Print summary
    summary = results.get("summary", {})
    print(f"\nValidation Summary:")
    print(f"Status: {summary.get('status', 'unknown')}")
    print(f"Total Issues: {summary.get('total_issues', 0)}")
    print(f"Critical Issues: {summary.get('critical_issues', 0)}")
    print(f"Warnings: {summary.get('warnings', 0)}")
    
    if summary.get("status") == "error":
        sys.exit(1)

if __name__ == "__main__":
    main()
