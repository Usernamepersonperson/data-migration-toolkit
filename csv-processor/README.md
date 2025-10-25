# CSV Processing Tools

Utilities for cleaning, processing, and standardizing CSV data during migrations.

## Files

- `csv_cleaner.py` - Cleans and standardizes CSV data
- `csv_validator.py` - Validates CSV structure and content
- `csv_converter.py` - Converts between different CSV formats
- `bulk_processor.py` - Processes multiple CSV files in batch

## Quick Start

```bash
python csv_cleaner.py --input data.csv --output cleaned_data.csv --config cleaning_config.json
python bulk_processor.py --input-dir ./raw_data --output-dir ./processed_data
```

## Features

- Data cleaning and standardization
- Format validation
- Batch processing capabilities
- Error reporting and logging
- Configurable cleaning rules
