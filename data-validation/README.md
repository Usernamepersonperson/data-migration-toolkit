# Data Validation Suite

Tools for ensuring data consistency across multiple sheets and files during migration processes.

## Files

- `cross_sheet_validator.py` - Validates data consistency across multiple Excel/CSV files
- `duplicate_detector.py` - Identifies duplicate records across different data sources
- `data_type_validator.py` - Validates data types and formats
- `missing_data_checker.py` - Identifies missing or incomplete data

## Quick Start

```bash
python cross_sheet_validator.py --input-dir ./data --config validation_config.json
```

## Features

- Multi-file validation
- Configurable validation rules
- Detailed error reporting
- Excel and CSV support
- Batch processing capabilities
