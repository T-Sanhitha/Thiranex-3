# Data Validation Report
**Generated on**: 2026-07-07 21:10:30
**Total Records Checked**: 479
**Integrity Issues Identified**: 0

## Column Checks Summary

| Column Name | Metric / Status | Status |
| --- | --- | --- |
| ID | unique: True, duplicate_count: 0 | **PASS** |
| Year_Birth | invalid_range_count: 0 | **PASS** |
| Income | negative_count: 0, null_count: 0 | **PASS** |
| Dt_Customer | future_dates_count: 0 | **PASS** |
| Education | cardinality: 5, null_count: 0 | **PASS** |
| Marital_Status | cardinality: 8, null_count: 0 | **PASS** |

## Warnings & Integrity Logs

*No issues or warnings found. Dataset integrity is excellent!*