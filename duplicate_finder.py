#!/usr/bin/env python3
"""
CSV Duplicate Finder

A Python script to read CSV files and identify duplicate data.
Provides various options for duplicate detection and analysis.
"""

import pandas as pd
import argparse
import sys
from pathlib import Path


def read_csv_file(file_path):
    """
    Read a CSV file into a pandas DataFrame.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        pandas.DataFrame: The loaded DataFrame
    """
    try:
        # Try different encodings in case of encoding issues
        encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                print(f"✓ Successfully loaded {file_path} with {encoding} encoding")
                return df
            except UnicodeDecodeError:
                continue
                
        # If all encodings fail, try with error handling
        df = pd.read_csv(file_path, encoding='utf-8', errors='ignore')
        print(f"⚠ Loaded {file_path} with error handling (some characters may be corrupted)")
        return df
        
    except FileNotFoundError:
        print(f"❌ Error: File '{file_path}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)


def analyze_duplicates(df, subset=None, keep='first'):
    """
    Analyze duplicate data in a DataFrame.
    
    Args:
        df (pandas.DataFrame): The DataFrame to analyze
        subset (list): Columns to consider for duplicate detection (None = all columns)
        keep (str): Which duplicates to mark ('first', 'last', False for all)
        
    Returns:
        dict: Analysis results
    """
    results = {}
    
    # Basic info
    results['total_rows'] = len(df)
    results['total_columns'] = len(df.columns)
    
    # Find duplicates
    if subset:
        duplicated_mask = df.duplicated(subset=subset, keep=keep)
        duplicate_groups = df.groupby(subset).size()
    else:
        duplicated_mask = df.duplicated(keep=keep)
        duplicate_groups = df.groupby(list(df.columns)).size()
    
    results['duplicate_rows'] = duplicated_mask.sum()
    results['unique_rows'] = len(df) - duplicated_mask.sum()
    results['duplicate_percentage'] = (results['duplicate_rows'] / results['total_rows']) * 100
    
    # Groups with duplicates
    duplicate_group_counts = duplicate_groups[duplicate_groups > 1]
    results['duplicate_groups'] = len(duplicate_group_counts)
    results['max_duplicates_in_group'] = duplicate_group_counts.max() if len(duplicate_group_counts) > 0 else 0
    
    return results, duplicated_mask, duplicate_groups


def print_analysis_summary(results, columns_analyzed=None):
    """Print a summary of the duplicate analysis."""
    print("\n" + "="*60)
    print("DUPLICATE ANALYSIS SUMMARY")
    print("="*60)
    
    if columns_analyzed:
        print(f"Columns analyzed: {', '.join(columns_analyzed)}")
    else:
        print("Columns analyzed: All columns")
    
    print(f"Total rows: {results['total_rows']:,}")
    print(f"Total columns: {results['total_columns']}")
    print(f"Unique rows: {results['unique_rows']:,}")
    print(f"Duplicate rows: {results['duplicate_rows']:,}")
    print(f"Duplicate percentage: {results['duplicate_percentage']:.2f}%")
    print(f"Number of duplicate groups: {results['duplicate_groups']:,}")
    print(f"Largest duplicate group size: {results['max_duplicates_in_group']:,}")


def show_duplicate_examples(df, duplicated_mask, limit=5):
    """Show examples of duplicate rows."""
    if duplicated_mask.sum() == 0:
        print("\n✓ No duplicates found!")
        return
    
    print(f"\n📋 SAMPLE DUPLICATE ROWS (showing up to {limit}):")
    print("-" * 60)
    
    duplicate_rows = df[duplicated_mask].head(limit)
    for idx, row in duplicate_rows.iterrows():
        print(f"\nRow {idx}:")
        for col in df.columns:
            value = str(row[col])[:50] + "..." if len(str(row[col])) > 50 else str(row[col])
            print(f"  {col}: {value}")


def save_duplicates(df, duplicated_mask, output_file):
    """Save duplicate rows to a new CSV file."""
    if duplicated_mask.sum() == 0:
        print("No duplicates to save.")
        return
    
    duplicate_rows = df[duplicated_mask]
    duplicate_rows.to_csv(output_file, index=False)
    print(f"💾 Saved {len(duplicate_rows)} duplicate rows to '{output_file}'")


def main():
    parser = argparse.ArgumentParser(description='Find and analyze duplicate data in CSV files')
    parser.add_argument('file', help='CSV file to analyze')
    parser.add_argument('--columns', '-c', nargs='+', help='Specific columns to check for duplicates')
    parser.add_argument('--keep', choices=['first', 'last', 'none'], default='first',
                       help='Which duplicates to keep (default: first)')
    parser.add_argument('--save-duplicates', '-s', help='Save duplicate rows to this file')
    parser.add_argument('--show-examples', '-e', type=int, default=5,
                       help='Number of example duplicate rows to show (default: 5)')
    parser.add_argument('--no-examples', action='store_true',
                       help='Don\'t show example duplicate rows')

    parser.add_argument('--prune', action='store_true',
                       help='Create a pruned version of the CSV with duplicates removed')
    
    args = parser.parse_args()
    
    # Validate file exists
    if not Path(args.file).exists():
        print(f"❌ Error: File '{args.file}' does not exist.")
        sys.exit(1)
    
    print(f"🔍 Analyzing duplicates in: {args.file}")
    
    # Read the CSV file
    df = read_csv_file(args.file)
    
    # Show basic info about the dataset
    print(f"\n📊 Dataset Info:")
    print(f"  Shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")
    
    # Validate columns if specified
    if args.columns:
        missing_cols = [col for col in args.columns if col not in df.columns]
        if missing_cols:
            print(f"❌ Error: Columns not found: {missing_cols}")
            print(f"Available columns: {list(df.columns)}")
            sys.exit(1)
    
    # Analyze duplicates
    keep_param = False if args.keep == 'none' else args.keep

    # Set default subset if no columns specified
    subset = args.columns
    if not subset:
        if 'code' in df.columns:
            subset = ['code']
        else:
            subset = None

    results, duplicated_mask, duplicate_groups = analyze_duplicates(df, subset, keep_param)
    
    # Print summary
    print_analysis_summary(results, subset)
    
    # Show examples if requested
    if not args.no_examples and results['duplicate_rows'] > 0:
        show_duplicate_examples(df, duplicated_mask, args.show_examples)
    
    # Save duplicates if requested
    if args.save_duplicates:
        save_duplicates(df, duplicated_mask, args.save_duplicates)

    # Create pruned version if requested and duplicates exist
    if args.prune and results['duplicate_rows'] > 0:
        pruned_df = df.drop_duplicates(subset=subset, keep=keep_param)
        input_path = Path(args.file)
        output_path = input_path.with_stem(input_path.stem + '_pruned')
        
        if output_path.exists():
            response = input(f"File '{output_path}' already exists. Overwrite? (y/n): ").strip().lower()
            if response != 'y':
                print(f"Skipping prune file creation.")
                print("\n" + "="*60)
                return
        
        pruned_df.to_csv(output_path, index=False)
        print(f"✂️ Created pruned CSV with {len(pruned_df)} rows at '{output_path}'")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()