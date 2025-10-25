#!/usr/bin/env python3
"""
Account Number Matcher

Validates account number formats and finds matches between different data sources.
Perfect for ensuring account numbers are consistent and properly formatted
during system migrations.

Usage:
    python account_matcher.py --source accounts.csv --target customers.xlsx
    python account_matcher.py --source accounts.csv --target customers.xlsx --format "CUST-{id:06d}"
"""

import pandas as pd
import argparse
import logging
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('account_matching.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AccountMatcher:
    def __init__(self):
        self.validation_rules = {
            'numeric': r'^\d+$',
            'alphanumeric': r'^[A-Za-z0-9]+$',
            'with_dashes': r'^[A-Za-z0-9\-]+$',
            'with_underscores': r'^[A-Za-z0-9_]+$',
            'customer_format': r'^CUST-\d{6}$',
            'account_format': r'^ACC-\d{8}$'
        }
        self.matching_results = {}
        self.errors = []
    
    def validate_account_format(self, account_number: str, format_type: str = 'alphanumeric') -> bool:
        """
        Validate account number format.
        
        Args:
            account_number: Account number to validate
            format_type: Type of format to validate against
            
        Returns:
            True if format is valid, False otherwise
        """
        if pd.isna(account_number) or not isinstance(account_number, str):
            return False
        
        pattern = self.validation_rules.get(format_type, self.validation_rules['alphanumeric'])
        return bool(re.match(pattern, account_number.strip()))
    
    def find_matches(self, source_file: str, target_file: str, 
                    source_column: str = 'account_id', 
                    target_column: str = 'account_number',
                    output_file: str = None) -> Dict:
        """
        Find matches between account numbers in source and target files.
        
        Args:
            source_file: Path to source file
            target_file: Path to target file
            source_column: Column name in source file containing account numbers
            target_column: Column name in target file containing account numbers
            output_file: Optional output file for results
            
        Returns:
            Dictionary containing matching results
        """
        logger.info(f"Starting account matching between {source_file} and {target_file}")
        
        try:
            # Load files
            source_df = self._load_file(source_file)
            target_df = self._load_file(target_file)
            
            logger.info(f"Loaded {len(source_df)} records from source, {len(target_df)} from target")
            
            # Validate columns exist
            if source_column not in source_df.columns:
                raise ValueError(f"Column '{source_column}' not found in source file")
            if target_column not in target_df.columns:
                raise ValueError(f"Column '{target_column}' not found in target file")
            
            # Clean account numbers
            source_df[source_column] = source_df[source_column].astype(str).str.strip()
            target_df[target_column] = target_df[target_column].astype(str).str.strip()
            
            # Find matches
            results = {
                'source_file': source_file,
                'target_file': target_file,
                'source_column': source_column,
                'target_column': target_column,
                'matches': self._find_exact_matches(source_df, target_df, source_column, target_column),
                'partial_matches': self._find_partial_matches(source_df, target_df, source_column, target_column),
                'unmatched_source': self._find_unmatched(source_df, target_df, source_column, target_column),
                'unmatched_target': self._find_unmatched(target_df, source_df, target_column, source_column),
                'format_validation': self._validate_formats(source_df, target_df, source_column, target_column)
            }
            
            # Generate summary
            results['summary'] = self._generate_matching_summary(results)
            
            # Save results if output file specified
            if output_file:
                self._save_results(results, output_file)
            
            logger.info("Account matching completed successfully")
            return results
            
        except Exception as e:
            error_msg = f"Error during account matching: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return {"error": error_msg}
    
    def _load_file(self, file_path: str) -> pd.DataFrame:
        """Load file based on extension."""
        path = Path(file_path)
        
        if path.suffix.lower() == '.csv':
            return pd.read_csv(file_path)
        elif path.suffix.lower() in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
    
    def _find_exact_matches(self, source_df: pd.DataFrame, target_df: pd.DataFrame,
                           source_col: str, target_col: str) -> List[Dict]:
        """Find exact matches between account numbers."""
        source_accounts = set(source_df[source_col].dropna())
        target_accounts = set(target_df[target_col].dropna())
        
        exact_matches = list(source_accounts.intersection(target_accounts))
        
        matches = []
        for account in exact_matches:
            source_rows = source_df[source_df[source_col] == account]
            target_rows = target_df[target_df[target_col] == account]
            
            matches.append({
                'account_number': account,
                'source_count': len(source_rows),
                'target_count': len(target_rows),
                'source_indices': source_rows.index.tolist(),
                'target_indices': target_rows.index.tolist()
            })
        
        return matches
    
    def _find_partial_matches(self, source_df: pd.DataFrame, target_df: pd.DataFrame,
                             source_col: str, target_col: str) -> List[Dict]:
        """Find partial matches using fuzzy matching."""
        partial_matches = []
        
        # Simple partial matching - look for accounts that contain each other
        for _, source_row in source_df.iterrows():
            source_account = str(source_row[source_col])
            if pd.isna(source_account):
                continue
            
            for _, target_row in target_df.iterrows():
                target_account = str(target_row[target_col])
                if pd.isna(target_account):
                    continue
                
                # Check if one contains the other (excluding exact matches)
                if (source_account != target_account and 
                    (source_account in target_account or target_account in source_account)):
                    
                    partial_matches.append({
                        'source_account': source_account,
                        'target_account': target_account,
                        'source_index': source_row.name,
                        'target_index': target_row.name,
                        'similarity': self._calculate_similarity(source_account, target_account)
                    })
        
        # Sort by similarity and remove duplicates
        partial_matches = sorted(partial_matches, key=lambda x: x['similarity'], reverse=True)
        
        # Remove duplicates
        seen = set()
        unique_matches = []
        for match in partial_matches:
            key = (match['source_account'], match['target_account'])
            if key not in seen:
                seen.add(key)
                unique_matches.append(match)
        
        return unique_matches[:50]  # Limit to top 50 partial matches
    
    def _find_unmatched(self, df1: pd.DataFrame, df2: pd.DataFrame,
                       col1: str, col2: str) -> List[str]:
        """Find accounts in df1 that don't exist in df2."""
        accounts1 = set(df1[col1].dropna().astype(str))
        accounts2 = set(df2[col2].dropna().astype(str))
        
        return list(accounts1 - accounts2)
    
    def _validate_formats(self, source_df: pd.DataFrame, target_df: pd.DataFrame,
                         source_col: str, target_col: str) -> Dict:
        """Validate account number formats."""
        source_invalid = []
        target_invalid = []
        
        # Check source file
        for idx, account in source_df[source_col].items():
            if not self.validate_account_format(str(account)):
                source_invalid.append({'index': idx, 'account': account})
        
        # Check target file
        for idx, account in target_df[target_col].items():
            if not self.validate_account_format(str(account)):
                target_invalid.append({'index': idx, 'account': account})
        
        return {
            'source_invalid_format': source_invalid,
            'target_invalid_format': target_invalid,
            'source_valid_count': len(source_df) - len(source_invalid),
            'target_valid_count': len(target_df) - len(target_invalid)
        }
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Calculate simple similarity between two strings."""
        if not str1 or not str2:
            return 0.0
        
        # Simple Jaccard similarity
        set1 = set(str1.lower())
        set2 = set(str2.lower())
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def _generate_matching_summary(self, results: Dict) -> Dict:
        """Generate summary of matching results."""
        summary = {
            'total_exact_matches': len(results.get('matches', [])),
            'total_partial_matches': len(results.get('partial_matches', [])),
            'unmatched_source_count': len(results.get('unmatched_source', [])),
            'unmatched_target_count': len(results.get('unmatched_target', [])),
            'format_issues': {
                'source_invalid': len(results.get('format_validation', {}).get('source_invalid_format', [])),
                'target_invalid': len(results.get('format_validation', {}).get('target_invalid_format', []))
            }
        }
        
        # Calculate match percentage
        total_source = summary['total_exact_matches'] + summary['unmatched_source_count']
        if total_source > 0:
            summary['match_percentage'] = (summary['total_exact_matches'] / total_source) * 100
        else:
            summary['match_percentage'] = 0
        
        return summary
    
    def _save_results(self, results: Dict, output_file: str):
        """Save results to JSON file."""
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved to {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Account Number Matcher")
    parser.add_argument("--source", required=True, help="Source file path")
    parser.add_argument("--target", required=True, help="Target file path")
    parser.add_argument("--source-column", default="account_id", help="Source column name")
    parser.add_argument("--target-column", default="account_number", help="Target column name")
    parser.add_argument("--output", help="Output file for results")
    parser.add_argument("--format", help="Account number format to validate against")
    
    args = parser.parse_args()
    
    # Validate files exist
    if not Path(args.source).exists():
        logger.error(f"Source file not found: {args.source}")
        sys.exit(1)
    
    if not Path(args.target).exists():
        logger.error(f"Target file not found: {args.target}")
        sys.exit(1)
    
    # Run matching
    matcher = AccountMatcher()
    results = matcher.find_matches(
        args.source, 
        args.target, 
        args.source_column, 
        args.target_column,
        args.output
    )
    
    if "error" in results:
        logger.error(f"Matching failed: {results['error']}")
        sys.exit(1)
    
    # Print summary
    summary = results.get("summary", {})
    print(f"\nAccount Matching Summary:")
    print(f"Exact Matches: {summary.get('total_exact_matches', 0)}")
    print(f"Partial Matches: {summary.get('total_partial_matches', 0)}")
    print(f"Unmatched Source: {summary.get('unmatched_source_count', 0)}")
    print(f"Unmatched Target: {summary.get('unmatched_target_count', 0)}")
    print(f"Match Percentage: {summary.get('match_percentage', 0):.1f}%")
    
    format_issues = summary.get('format_issues', {})
    if format_issues.get('source_invalid', 0) > 0 or format_issues.get('target_invalid', 0) > 0:
        print(f"Format Issues - Source: {format_issues.get('source_invalid', 0)}, Target: {format_issues.get('target_invalid', 0)}")

if __name__ == "__main__":
    main()
