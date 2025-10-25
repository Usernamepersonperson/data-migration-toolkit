# Audit Preparation Tools

Utilities for preparing audit documentation and ensuring compliance during data migrations.

## Files

- `audit_documenter.py` - Generates audit documentation and reports
- `compliance_checker.py` - Validates compliance with regulatory requirements
- `data_lineage_tracker.py` - Tracks data lineage and transformations
- `report_generator.py` - Generates formatted reports for audits

## Quick Start

```bash
python audit_documenter.py --input-dir ./migration_data --output audit_docs/
python compliance_checker.py --data contracts.csv --type fcpa --output compliance_report.json
```

## Features

- Automated audit documentation generation
- Compliance validation (FCPA, etc.)
- Data lineage tracking
- Report formatting and export
- Regulatory requirement checking
