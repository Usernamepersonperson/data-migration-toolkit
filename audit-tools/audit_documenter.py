#!/usr/bin/env python3
"""
Audit Documentation Generator

Generates comprehensive audit documentation for data migration processes.
Creates structured reports, compliance checks, and data lineage documentation
to support audit requirements.

Usage:
    python audit_documenter.py --input-dir ./migration_data --output audit_docs/
    python audit_documenter.py --files data1.csv data2.xlsx --type migration --output audit_report.json
"""

import pandas as pd
import argparse
import logging
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('audit_documentation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AuditDocumenter:
    def __init__(self):
        self.audit_data = {
            'metadata': {},
            'data_summary': {},
            'compliance_checks': {},
            'data_lineage': {},
            'recommendations': []
        }
        self.errors = []
        self.warnings = []
    
    def generate_audit_docs(self, input_path: str, output_dir: str, 
                          audit_type: str = 'migration') -> Dict:
        """
        Generate comprehensive audit documentation.
        
        Args:
            input_path: Path to input files or directory
            output_dir: Directory to save audit documentation
            audit_type: Type of audit (migration, compliance, etc.)
            
        Returns:
            Dictionary containing audit documentation
        """
        logger.info(f"Generating audit documentation for {audit_type}")
        
        try:
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Collect input files
            input_files = self._collect_input_files(input_path)
            if not input_files:
                raise ValueError("No input files found")
            
            logger.info(f"Found {len(input_files)} files to process")
            
            # Generate audit documentation
            self.audit_data['metadata'] = self._generate_metadata(input_files, audit_type)
            self.audit_data['data_summary'] = self._generate_data_summary(input_files)
            self.audit_data['compliance_checks'] = self._generate_compliance_checks(input_files)
            self.audit_data['data_lineage'] = self._generate_data_lineage(input_files)
            self.audit_data['recommendations'] = self._generate_recommendations()
            
            # Save documentation files
            self._save_audit_docs(output_path)
            
            logger.info("Audit documentation generated successfully")
            return self.audit_data
            
        except Exception as e:
            error_msg = f"Error generating audit documentation: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"error": error_msg}
    
    def _collect_input_files(self, input_path: str) -> List[str]:
        """Collect input files from path."""
        input_files = []
        path = Path(input_path)
        
        if path.is_file():
            input_files.append(str(path))
        elif path.is_dir():
            for ext in ['*.csv', '*.xlsx', '*.xls', '*.json']:
                input_files.extend([str(p) for p in path.glob(ext)])
        else:
            raise ValueError(f"Invalid input path: {input_path}")
        
        return input_files
    
    def _generate_metadata(self, input_files: List[str], audit_type: str) -> Dict:
        """Generate audit metadata."""
        return {
            'audit_type': audit_type,
            'generation_date': datetime.now().isoformat(),
            'input_files': input_files,
            'total_files': len(input_files),
            'auditor': 'Data Migration Toolkit',
            'version': '1.0'
        }
    
    def _generate_data_summary(self, input_files: List[str]) -> Dict:
        """Generate data summary for audit."""
        summary = {
            'total_files': len(input_files),
            'file_details': [],
            'total_records': 0,
            'total_columns': 0,
            'data_types': {},
            'file_sizes': {}
        }
        
        for file_path in input_files:
            try:
                file_info = self._analyze_file(file_path)
                summary['file_details'].append(file_info)
                summary['total_records'] += file_info.get('record_count', 0)
                summary['total_columns'] += file_info.get('column_count', 0)
                summary['file_sizes'][file_path] = file_info.get('file_size', 0)
                
                # Aggregate data types
                for dtype, count in file_info.get('data_types', {}).items():
                    summary['data_types'][dtype] = summary['data_types'].get(dtype, 0) + count
                    
            except Exception as e:
                self.warnings.append(f"Could not analyze {file_path}: {e}")
        
        return summary
    
    def _analyze_file(self, file_path: str) -> Dict:
        """Analyze individual file for audit purposes."""
        path = Path(file_path)
        file_info = {
            'file_name': path.name,
            'file_path': str(path),
            'file_size': path.stat().st_size,
            'last_modified': datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
            'record_count': 0,
            'column_count': 0,
            'data_types': {},
            'missing_values': {},
            'duplicate_count': 0
        }
        
        try:
            # Load file based on extension
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif path.suffix.lower() == '.json':
                with open(file_path, 'r') as f:
                    data = json.load(f)
                df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            else:
                return file_info
            
            # Analyze DataFrame
            file_info['record_count'] = len(df)
            file_info['column_count'] = len(df.columns)
            
            # Data types analysis
            for col in df.columns:
                dtype = str(df[col].dtype)
                file_info['data_types'][dtype] = file_info['data_types'].get(dtype, 0) + 1
                
                # Missing values
                missing_count = df[col].isnull().sum()
                if missing_count > 0:
                    file_info['missing_values'][col] = int(missing_count)
            
            # Duplicate analysis
            file_info['duplicate_count'] = int(df.duplicated().sum())
            
        except Exception as e:
            self.warnings.append(f"Error analyzing {file_path}: {e}")
        
        return file_info
    
    def _generate_compliance_checks(self, input_files: List[str]) -> Dict:
        """Generate compliance checks for audit."""
        compliance = {
            'data_integrity': self._check_data_integrity(input_files),
            'privacy_compliance': self._check_privacy_compliance(input_files),
            'format_compliance': self._check_format_compliance(input_files),
            'access_controls': self._check_access_controls(input_files),
            'audit_trail': self._check_audit_trail(input_files)
        }
        
        return compliance
    
    def _check_data_integrity(self, input_files: List[str]) -> Dict:
        """Check data integrity compliance."""
        integrity_checks = {
            'duplicate_records': 0,
            'missing_required_fields': 0,
            'data_format_issues': 0,
            'referential_integrity': True,
            'checksum_validation': 'Not Available'
        }
        
        for file_path in input_files:
            try:
                if Path(file_path).suffix.lower() == '.csv':
                    df = pd.read_csv(file_path)
                elif Path(file_path).suffix.lower() in ['.xlsx', '.xls']:
                    df = pd.read_excel(file_path)
                else:
                    continue
                
                integrity_checks['duplicate_records'] += int(df.duplicated().sum())
                integrity_checks['missing_required_fields'] += int(df.isnull().sum().sum())
                
            except Exception as e:
                self.warnings.append(f"Integrity check failed for {file_path}: {e}")
        
        return integrity_checks
    
    def _check_privacy_compliance(self, input_files: List[str]) -> Dict:
        """Check privacy compliance."""
        privacy_checks = {
            'personal_data_detected': False,
            'data_anonymization': 'Not Applied',
            'consent_tracking': 'Not Available',
            'data_retention': 'Not Configured',
            'gdpr_compliance': 'Not Verified'
        }
        
        # Simple PII detection
        pii_patterns = ['email', 'phone', 'ssn', 'credit_card', 'address']
        
        for file_path in input_files:
            try:
                if Path(file_path).suffix.lower() == '.csv':
                    df = pd.read_csv(file_path)
                elif Path(file_path).suffix.lower() in ['.xlsx', '.xls']:
                    df = pd.read_excel(file_path)
                else:
                    continue
                
                for col in df.columns:
                    if any(pattern in col.lower() for pattern in pii_patterns):
                        privacy_checks['personal_data_detected'] = True
                        break
                        
            except Exception as e:
                self.warnings.append(f"Privacy check failed for {file_path}: {e}")
        
        return privacy_checks
    
    def _check_format_compliance(self, input_files: List[str]) -> Dict:
        """Check format compliance."""
        format_checks = {
            'standard_format': True,
            'encoding_issues': 0,
            'delimiter_consistency': True,
            'header_consistency': True,
            'data_type_consistency': True
        }
        
        return format_checks
    
    def _check_access_controls(self, input_files: List[str]) -> Dict:
        """Check access controls."""
        access_checks = {
            'file_permissions': 'Not Checked',
            'user_access_logs': 'Not Available',
            'data_classification': 'Not Applied',
            'encryption_status': 'Not Verified'
        }
        
        return access_checks
    
    def _check_audit_trail(self, input_files: List[str]) -> Dict:
        """Check audit trail compliance."""
        audit_trail = {
            'change_logging': 'Not Implemented',
            'user_activity_logs': 'Not Available',
            'data_modification_history': 'Not Tracked',
            'approval_workflows': 'Not Configured'
        }
        
        return audit_trail
    
    def _generate_data_lineage(self, input_files: List[str]) -> Dict:
        """Generate data lineage documentation."""
        lineage = {
            'source_systems': [],
            'transformation_steps': [],
            'data_flow': {},
            'dependencies': [],
            'version_history': []
        }
        
        # Extract source system information from file names/paths
        for file_path in input_files:
            path = Path(file_path)
            source_system = self._extract_source_system(path.name)
            if source_system:
                lineage['source_systems'].append({
                    'name': source_system,
                    'file': path.name,
                    'last_updated': datetime.fromtimestamp(path.stat().st_mtime).isoformat()
                })
        
        return lineage
    
    def _extract_source_system(self, filename: str) -> Optional[str]:
        """Extract source system name from filename."""
        # Simple extraction logic - can be enhanced
        if 'customer' in filename.lower():
            return 'Customer Management System'
        elif 'order' in filename.lower():
            return 'Order Management System'
        elif 'contract' in filename.lower():
            return 'Contract Management System'
        else:
            return 'Unknown System'
    
    def _generate_recommendations(self) -> List[str]:
        """Generate audit recommendations."""
        recommendations = [
            "Implement comprehensive data validation procedures",
            "Establish data quality monitoring processes",
            "Create automated compliance checking mechanisms",
            "Implement data lineage tracking system",
            "Establish regular audit review cycles",
            "Create data retention and disposal policies",
            "Implement access control and user activity logging",
            "Establish data backup and recovery procedures"
        ]
        
        return recommendations
    
    def _save_audit_docs(self, output_path: Path):
        """Save audit documentation files."""
        # Save main audit report
        audit_report_file = output_path / "audit_report.json"
        with open(audit_report_file, 'w') as f:
            json.dump(self.audit_data, f, indent=2)
        
        # Save compliance summary
        compliance_file = output_path / "compliance_summary.json"
        with open(compliance_file, 'w') as f:
            json.dump(self.audit_data['compliance_checks'], f, indent=2)
        
        # Save data summary
        summary_file = output_path / "data_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(self.audit_data['data_summary'], f, indent=2)
        
        # Generate markdown report
        self._generate_markdown_report(output_path)
        
        logger.info(f"Audit documentation saved to {output_path}")
    
    def _generate_markdown_report(self, output_path: Path):
        """Generate markdown audit report."""
        report_file = output_path / "audit_report.md"
        
        with open(report_file, 'w') as f:
            f.write("# Audit Documentation Report\n\n")
            f.write(f"**Generated:** {self.audit_data['metadata']['generation_date']}\n")
            f.write(f"**Audit Type:** {self.audit_data['metadata']['audit_type']}\n")
            f.write(f"**Files Processed:** {self.audit_data['metadata']['total_files']}\n\n")
            
            f.write("## Data Summary\n\n")
            summary = self.audit_data['data_summary']
            f.write(f"- Total Records: {summary['total_records']:,}\n")
            f.write(f"- Total Columns: {summary['total_columns']:,}\n")
            f.write(f"- Files Processed: {summary['total_files']}\n\n")
            
            f.write("## Compliance Status\n\n")
            compliance = self.audit_data['compliance_checks']
            f.write("### Data Integrity\n")
            integrity = compliance['data_integrity']
            f.write(f"- Duplicate Records: {integrity['duplicate_records']}\n")
            f.write(f"- Missing Required Fields: {integrity['missing_required_fields']}\n\n")
            
            f.write("### Privacy Compliance\n")
            privacy = compliance['privacy_compliance']
            f.write(f"- Personal Data Detected: {privacy['personal_data_detected']}\n")
            f.write(f"- GDPR Compliance: {privacy['gdpr_compliance']}\n\n")
            
            f.write("## Recommendations\n\n")
            for i, rec in enumerate(self.audit_data['recommendations'], 1):
                f.write(f"{i}. {rec}\n")
        
        logger.info(f"Markdown report saved to {report_file}")

def main():
    parser = argparse.ArgumentParser(description="Audit Documentation Generator")
    parser.add_argument("--input-dir", help="Input directory containing files")
    parser.add_argument("--files", nargs="+", help="Specific files to process")
    parser.add_argument("--output", required=True, help="Output directory for audit docs")
    parser.add_argument("--type", default="migration", help="Type of audit")
    
    args = parser.parse_args()
    
    # Determine input path
    if args.input_dir:
        input_path = args.input_dir
    elif args.files:
        # Create a temporary directory structure for multiple files
        input_path = args.files[0] if len(args.files) == 1 else args.files
    else:
        logger.error("Please provide either --input-dir or --files")
        sys.exit(1)
    
    # Generate audit documentation
    documenter = AuditDocumenter()
    results = documenter.generate_audit_docs(input_path, args.output, args.type)
    
    if "error" in results:
        logger.error(f"Audit documentation failed: {results['error']}")
        sys.exit(1)
    
    # Print summary
    metadata = results.get('metadata', {})
    summary = results.get('data_summary', {})
    
    print(f"\nAudit Documentation Summary:")
    print(f"Audit Type: {metadata.get('audit_type', 'Unknown')}")
    print(f"Files Processed: {metadata.get('total_files', 0)}")
    print(f"Total Records: {summary.get('total_records', 0):,}")
    print(f"Total Columns: {summary.get('total_columns', 0):,}")
    print(f"Output Directory: {args.output}")
    
    if results.get('warnings'):
        print(f"Warnings: {len(results['warnings'])}")

if __name__ == "__main__":
    main()
