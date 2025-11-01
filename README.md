# CSV Duplicate Finder

## Overview

This Python script analyzes CSV files for duplicate rows based on specified columns (or defaults to a 'code' column if present). It provides a summary of duplicates, optional examples, and can save duplicates or create a pruned version of the CSV with duplicates removed.

Key features:
- Detects duplicates across all columns or specific subsets.
- Defaults to checking the 'code' column for product-style CSVs.
- Optional pruning to remove duplicates and save a cleaned file.
- Handles encoding issues when reading CSVs.
- Command-line interface with various options.

## Requirements

- Python 3.x
- pandas library (install via `pip install pandas`)

## Usage

Run the script from the command line:

```
python duplicate_finder.py <csv_file> [options]
```

- `<csv_file>`: Path to the CSV file to analyze (required).

## Command-Line Options

- `--columns` or `-c` (list of strings): Specific columns to check for duplicates (e.g., `--columns code name`). If not provided and a 'code' column exists, defaults to 'code'; otherwise, checks all columns.
- `--keep` (first|last|none, default: first): Determines which duplicates to mark/keep:
  - `first`: Keeps the first occurrence.
  - `last`: Keeps the last occurrence.
  - `none`: Marks all as duplicates (removes all in pruning).
- `--save-duplicates` or `-s` (string): Save duplicate rows to the specified file (e.g., `--save-duplicates duplicates.csv`).
- `--show-examples` or `-e` (int, default: 5): Number of sample duplicate rows to display.
- `--no-examples`: Don't show any sample duplicate rows.
- `--prune`: Create a pruned version of the CSV with duplicates removed (saved as `<original>_pruned.csv`). Prompts for overwrite if the file exists.

## Examples

1. Basic analysis (defaults to 'code' column if present):
   ```
   python duplicate_finder.py ps_products_20250804_223012.csv
   ```

2. Analyze duplicates based on specific columns:
   ```
   python duplicate_finder.py yourfile.csv --columns code price
   ```

3. Prune duplicates and keep the last occurrence:
   ```
   python duplicate_finder.py yourfile.csv --prune --keep last
   ```

4. Save duplicates to a file without showing examples:
   ```
   python duplicate_finder.py yourfile.csv --save-duplicates dups.csv --no-examples
   ```

## Output

- Prints dataset info, duplicate summary, and optional examples.
- If `--prune` is used and duplicates exist, creates `<filename>_pruned.csv`.
- If the pruned file exists, prompts for overwrite confirmation.

## Notes

- The script attempts multiple encodings to handle various CSV formats.
- Pruning respects the `--keep` and column subset options.
- For large CSVs, the script is efficient but may take time on very big files.

If you encounter issues or need enhancements, feel free to modify the script or reach out!

## License

This project is open-source and available under the MIT License (or specify your own).
