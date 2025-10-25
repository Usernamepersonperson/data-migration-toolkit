# Example Configuration Files

This directory contains example configuration files for the migration toolkit.

## Files

- `validation_config.json` - Example configuration for data validation
- `oracle_config.json` - Example Oracle connection configuration
- `cleaning_config.json` - Example data cleaning configuration
- `audit_config.json` - Example audit configuration

## Usage

Copy these files and modify them according to your specific requirements:

```bash
cp examples/validation_config.json ./my_validation_config.json
# Edit my_validation_config.json with your settings
python cross_sheet_validator.py --config my_validation_config.json
```
