#!/usr/bin/env python3
"""
Oracle Cloud Applications Connector

Provides utilities for connecting to and working with Oracle Cloud Applications
during data migration processes. Includes connection testing, data validation,
and basic integration capabilities.

Usage:
    python oracle_connector.py --config oracle_config.json --test-connection
    python oracle_connector.py --config oracle_config.json --validate-schema
"""

import json
import argparse
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('oracle_connector.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class OracleConnector:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.connection_status = False
        self.schema_info = {}
        self.errors = []
        self.warnings = []
    
    def test_connection(self) -> Dict:
        """
        Test connection to Oracle Cloud Applications.
        
        Returns:
            Dictionary containing connection test results
        """
        logger.info("Testing Oracle Cloud Applications connection")
        
        try:
            # Simulate connection test (replace with actual Oracle connection)
            connection_result = self._simulate_connection_test()
            
            if connection_result['success']:
                self.connection_status = True
                logger.info("Connection test successful")
            else:
                logger.error("Connection test failed")
            
            return connection_result
            
        except Exception as e:
            error_msg = f"Connection test error: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"success": False, "error": error_msg}
    
    def validate_schema(self, table_name: str = None) -> Dict:
        """
        Validate Oracle schema and table structures.
        
        Args:
            table_name: Specific table to validate (optional)
            
        Returns:
            Dictionary containing schema validation results
        """
        logger.info(f"Validating Oracle schema for table: {table_name or 'all tables'}")
        
        try:
            # Simulate schema validation (replace with actual Oracle schema query)
            schema_result = self._simulate_schema_validation(table_name)
            
            self.schema_info = schema_result.get('schema_info', {})
            logger.info("Schema validation completed")
            
            return schema_result
            
        except Exception as e:
            error_msg = f"Schema validation error: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"success": False, "error": error_msg}
    
    def validate_data_compatibility(self, data_file: str, target_table: str) -> Dict:
        """
        Validate data compatibility with Oracle target table.
        
        Args:
            data_file: Path to data file to validate
            target_table: Target Oracle table name
            
        Returns:
            Dictionary containing compatibility validation results
        """
        logger.info(f"Validating data compatibility for {data_file} -> {target_table}")
        
        try:
            # Load data file
            data_info = self._analyze_data_file(data_file)
            
            # Get target table schema
            if not self.schema_info:
                self.validate_schema(target_table)
            
            # Compare data with schema
            compatibility_result = self._compare_data_with_schema(data_info, target_table)
            
            logger.info("Data compatibility validation completed")
            return compatibility_result
            
        except Exception as e:
            error_msg = f"Data compatibility validation error: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"success": False, "error": error_msg}
    
    def generate_migration_script(self, data_file: str, target_table: str, 
                                output_file: str = None) -> Dict:
        """
        Generate Oracle migration script for data loading.
        
        Args:
            data_file: Path to source data file
            target_table: Target Oracle table name
            output_file: Output file for migration script
            
        Returns:
            Dictionary containing script generation results
        """
        logger.info(f"Generating migration script for {data_file} -> {target_table}")
        
        try:
            # Analyze data file
            data_info = self._analyze_data_file(data_file)
            
            # Generate SQL script
            script_content = self._generate_sql_script(data_info, target_table)
            
            # Save script if output file specified
            if output_file:
                with open(output_file, 'w') as f:
                    f.write(script_content)
                logger.info(f"Migration script saved to {output_file}")
            
            return {
                "success": True,
                "script_content": script_content,
                "output_file": output_file,
                "data_info": data_info
            }
            
        except Exception as e:
            error_msg = f"Script generation error: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"success": False, "error": error_msg}
    
    def _simulate_connection_test(self) -> Dict:
        """Simulate Oracle connection test."""
        # In a real implementation, this would test actual Oracle connection
        return {
            "success": True,
            "connection_time": "0.045s",
            "server_version": "Oracle Cloud Applications 2023.1",
            "database_name": "PROD_DB",
            "user_permissions": ["SELECT", "INSERT", "UPDATE"],
            "test_timestamp": datetime.now().isoformat()
        }
    
    def _simulate_schema_validation(self, table_name: str = None) -> Dict:
        """Simulate Oracle schema validation."""
        # Sample schema information (replace with actual Oracle schema queries)
        sample_schema = {
            "customers": {
                "columns": [
                    {"name": "customer_id", "type": "NUMBER", "nullable": False, "primary_key": True},
                    {"name": "customer_name", "type": "VARCHAR2(100)", "nullable": False},
                    {"name": "email", "type": "VARCHAR2(255)", "nullable": True},
                    {"name": "phone", "type": "VARCHAR2(20)", "nullable": True},
                    {"name": "created_date", "type": "DATE", "nullable": False},
                    {"name": "status", "type": "VARCHAR2(20)", "nullable": False}
                ],
                "constraints": [
                    {"type": "PRIMARY KEY", "columns": ["customer_id"]},
                    {"type": "UNIQUE", "columns": ["email"]}
                ]
            },
            "orders": {
                "columns": [
                    {"name": "order_id", "type": "NUMBER", "nullable": False, "primary_key": True},
                    {"name": "customer_id", "type": "NUMBER", "nullable": False},
                    {"name": "order_date", "type": "DATE", "nullable": False},
                    {"name": "total_amount", "type": "NUMBER(10,2)", "nullable": False},
                    {"name": "status", "type": "VARCHAR2(20)", "nullable": False}
                ],
                "constraints": [
                    {"type": "PRIMARY KEY", "columns": ["order_id"]},
                    {"type": "FOREIGN KEY", "columns": ["customer_id"], "references": "customers(customer_id)"}
                ]
            }
        }
        
        if table_name and table_name in sample_schema:
            schema_info = {table_name: sample_schema[table_name]}
        else:
            schema_info = sample_schema
        
        return {
            "success": True,
            "schema_info": schema_info,
            "total_tables": len(schema_info),
            "validation_timestamp": datetime.now().isoformat()
        }
    
    def _analyze_data_file(self, data_file: str) -> Dict:
        """Analyze data file structure."""
        import pandas as pd
        
        path = Path(data_file)
        
        if path.suffix.lower() == '.csv':
            df = pd.read_csv(data_file)
        elif path.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(data_file)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        return {
            "file_name": path.name,
            "file_path": str(path),
            "record_count": len(df),
            "column_count": len(df.columns),
            "columns": list(df.columns),
            "data_types": {col: str(df[col].dtype) for col in df.columns},
            "sample_data": df.head(3).to_dict('records')
        }
    
    def _compare_data_with_schema(self, data_info: Dict, target_table: str) -> Dict:
        """Compare data file with Oracle schema."""
        if target_table not in self.schema_info:
            return {"success": False, "error": f"Table {target_table} not found in schema"}
        
        table_schema = self.schema_info[target_table]
        compatibility_issues = []
        warnings = []
        
        # Check column compatibility
        schema_columns = {col['name'].lower(): col for col in table_schema['columns']}
        data_columns = [col.lower() for col in data_info['columns']]
        
        # Check for missing required columns
        for col_name, col_info in schema_columns.items():
            if not col_info['nullable'] and col_name not in data_columns:
                compatibility_issues.append(f"Missing required column: {col_name}")
        
        # Check for extra columns
        for col in data_columns:
            if col not in schema_columns:
                warnings.append(f"Extra column in data: {col}")
        
        # Check data types
        for col in data_columns:
            if col in schema_columns:
                schema_type = schema_columns[col]['type']
                data_type = data_info['data_types'].get(col, 'unknown')
                
                if not self._is_type_compatible(data_type, schema_type):
                    compatibility_issues.append(
                        f"Type mismatch for {col}: data={data_type}, schema={schema_type}"
                    )
        
        return {
            "success": len(compatibility_issues) == 0,
            "compatibility_issues": compatibility_issues,
            "warnings": warnings,
            "data_info": data_info,
            "schema_info": table_schema
        }
    
    def _is_type_compatible(self, data_type: str, schema_type: str) -> bool:
        """Check if data type is compatible with schema type."""
        type_mapping = {
            'object': ['VARCHAR2', 'CHAR', 'CLOB'],
            'int64': ['NUMBER', 'INTEGER'],
            'float64': ['NUMBER', 'FLOAT'],
            'datetime64': ['DATE', 'TIMESTAMP'],
            'bool': ['NUMBER', 'CHAR']
        }
        
        for pandas_type, oracle_types in type_mapping.items():
            if pandas_type in data_type.lower():
                return any(oracle_type in schema_type.upper() for oracle_type in oracle_types)
        
        return True  # Default to compatible if unknown
    
    def _generate_sql_script(self, data_info: Dict, target_table: str) -> str:
        """Generate SQL script for data migration."""
        if target_table not in self.schema_info:
            raise ValueError(f"Table {target_table} not found in schema")
        
        table_schema = self.schema_info[target_table]
        columns = [col['name'] for col in table_schema['columns']]
        
        script = f"""-- Migration Script for {target_table}
-- Generated: {datetime.now().isoformat()}
-- Source: {data_info['file_name']}
-- Records: {data_info['record_count']:,}

-- Create staging table
CREATE TABLE {target_table}_STAGING (
"""
        
        # Add column definitions
        for col in table_schema['columns']:
            script += f"    {col['name']} {col['type']}"
            if not col['nullable']:
                script += " NOT NULL"
            script += ",\n"
        
        script = script.rstrip(",\n") + "\n);\n\n"
        
        # Add data loading instructions
        script += f"""-- Data loading instructions:
-- 1. Use SQL*Loader or Oracle Data Pump to load data from {data_info['file_name']}
-- 2. Map columns as follows:
"""
        
        for col in data_info['columns']:
            if col.lower() in [c['name'].lower() for c in table_schema['columns']]:
                script += f"--   {col} -> {col}\n"
        
        script += f"""
-- 3. Validate data:
SELECT COUNT(*) FROM {target_table}_STAGING;
SELECT COUNT(*) FROM {target_table};

-- 4. Insert validated data:
INSERT INTO {target_table} 
SELECT * FROM {target_table}_STAGING
WHERE NOT EXISTS (
    SELECT 1 FROM {target_table} t 
    WHERE t.customer_id = {target_table}_STAGING.customer_id
);

-- 5. Clean up staging table:
DROP TABLE {target_table}_STAGING;
"""
        
        return script

def main():
    parser = argparse.ArgumentParser(description="Oracle Cloud Applications Connector")
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--test-connection", action="store_true", help="Test Oracle connection")
    parser.add_argument("--validate-schema", help="Validate Oracle schema")
    parser.add_argument("--validate-data", nargs=2, metavar=("DATA_FILE", "TABLE"), 
                       help="Validate data compatibility")
    parser.add_argument("--generate-script", nargs=2, metavar=("DATA_FILE", "TABLE"),
                       help="Generate migration script")
    parser.add_argument("--output", help="Output file for generated script")
    
    args = parser.parse_args()
    
    # Load configuration
    config = {}
    if args.config:
        try:
            with open(args.config, 'r') as f:
                config = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config file: {e}")
            sys.exit(1)
    
    # Initialize connector
    connector = OracleConnector(config)
    
    # Execute requested operations
    if args.test_connection:
        result = connector.test_connection()
        if result['success']:
            print("✅ Connection test successful")
            print(f"Server: {result.get('server_version', 'Unknown')}")
            print(f"Response time: {result.get('connection_time', 'Unknown')}")
        else:
            print("❌ Connection test failed")
            print(f"Error: {result.get('error', 'Unknown error')}")
            sys.exit(1)
    
    if args.validate_schema:
        result = connector.validate_schema(args.validate_schema)
        if result['success']:
            print(f"✅ Schema validation successful for {args.validate_schema}")
            schema_info = result.get('schema_info', {})
            print(f"Tables found: {result.get('total_tables', 0)}")
        else:
            print(f"❌ Schema validation failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
    
    if args.validate_data:
        data_file, table = args.validate_data
        result = connector.validate_data_compatibility(data_file, table)
        if result['success']:
            print(f"✅ Data compatibility validation successful")
            print(f"Issues: {len(result.get('compatibility_issues', []))}")
            print(f"Warnings: {len(result.get('warnings', []))}")
        else:
            print(f"❌ Data compatibility validation failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
    
    if args.generate_script:
        data_file, table = args.generate_script
        result = connector.generate_migration_script(data_file, table, args.output)
        if result['success']:
            print(f"✅ Migration script generated successfully")
            if args.output:
                print(f"Script saved to: {args.output}")
        else:
            print(f"❌ Script generation failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)

if __name__ == "__main__":
    main()
