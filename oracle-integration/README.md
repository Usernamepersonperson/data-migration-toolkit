# Oracle Integration Tools

Utilities for working with Oracle Cloud Applications and ERP systems during migrations.

## Files

- `oracle_connector.py` - Connects to Oracle Cloud Applications
- `data_loader.py` - Loads data into Oracle systems
- `oracle_validator.py` - Validates data against Oracle schemas
- `migration_helper.py` - Assists with Oracle-specific migration tasks

## Quick Start

```bash
python oracle_connector.py --config oracle_config.json --test-connection
python data_loader.py --input data.csv --target-table customers --config oracle_config.json
```

## Features

- Oracle Cloud Applications integration
- Data validation against Oracle schemas
- Bulk data loading capabilities
- Connection testing and validation
- Migration-specific utilities
