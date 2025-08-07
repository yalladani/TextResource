#!/usr/bin/env python3
"""
Main execution script for Text Resource Parent Detection

This script provides a command-line interface for running the parent detection
algorithm on text resource data.
"""

import argparse
import sys
import os
import pandas as pd
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from parent_detector import TextResourceParentDetector
from data_loader import load_text_resources


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Text Resource Parent Detection Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with sample data
  python run_analysis.py --sample

  # Run with CSV file
  python run_analysis.py --csv data/text_resources.csv

  # Run with database connection
  python run_analysis.py --db "postgresql://user:pass@localhost/db"

  # Run with custom output file
  python run_analysis.py --sample --output results.csv
        """
    )
    
    parser.add_argument('--sample', action='store_true',
                       help='Use sample data for testing')
    parser.add_argument('--csv', type=str,
                       help='Path to CSV file with text resource data')
    parser.add_argument('--db', type=str,
                       help='Database connection string')
    parser.add_argument('--output', type=str, default='output/results.csv',
                       help='Output file path (default: output/results.csv)')
    parser.add_argument('--stats', action='store_true',
                       help='Print detailed statistics')
    parser.add_argument('--validate', action='store_true',
                       help='Run validation checks')
    parser.add_argument('--test', action='store_true',
                       help='Run test suite')
    
    args = parser.parse_args()
    
    # Run tests if requested
    if args.test:
        run_tests()
        return
    
    # Validate arguments (only if not running tests)
    if not any([args.sample, args.csv, args.db]):
        parser.error("Must specify one of: --sample, --csv, or --db")
    
    # Load data
    print("Loading text resource data...")
    try:
        if args.sample:
            df = load_text_resources(use_sample=True)
        elif args.csv:
            df = load_text_resources(source=args.csv)
        elif args.db:
            df = load_text_resources(connection_string=args.db)
        else:
            raise ValueError("No data source specified")
        
        print(f"Loaded {len(df)} records")
        
    except Exception as e:
        print(f"Error loading data: {e}")
        sys.exit(1)
    
    # Run parent detection
    print("\nRunning parent detection algorithm...")
    try:
        detector = TextResourceParentDetector()
        result_df = detector.process_data(df)
        
        print(f"Processed {len(result_df)} records")
        
    except Exception as e:
        print(f"Error processing data: {e}")
        sys.exit(1)
    
    # Save results
    print(f"\nSaving results to {args.output}...")
    try:
        # Ensure output directory exists
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        result_df.to_csv(args.output, index=False)
        print(f"Results saved successfully")
        
    except Exception as e:
        print(f"Error saving results: {e}")
        sys.exit(1)
    
    # Print statistics
    if args.stats:
        print("\n" + "="*50)
        print("DETAILED STATISTICS")
        print("="*50)
        
        stats = detector.get_statistics()
        for key, value in stats.items():
            print(f"{key}: {value}")
        
        # Show sample results
        print(f"\nSample Results:")
        print(result_df[['TextResourceId', 'IsParent', 'ParentTextResourceId', 'CoreSegment']].head(10))
    
    # Run validation
    if args.validate:
        print("\n" + "="*50)
        print("VALIDATION CHECKS")
        print("="*50)
        run_validation(result_df, detector)
    
    print("\nAnalysis completed successfully!")


def run_tests():
    """Run the test suite."""
    print("Running test suite...")
    
    try:
        import pytest
        import subprocess
        
        # Run pytest
        result = subprocess.run([
            sys.executable, '-m', 'pytest', 'tests/', '-v'
        ], capture_output=True, text=True)
        
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        
        if result.returncode == 0:
            print("All tests passed!")
        else:
            print("Some tests failed!")
            sys.exit(1)
            
    except ImportError:
        print("pytest not installed. Install with: pip install pytest")
        sys.exit(1)
    except Exception as e:
        print(f"Error running tests: {e}")
        sys.exit(1)


def run_validation(result_df, detector):
    """Run validation checks on results."""
    print("Running validation checks...")
    
    # Check 1: All records processed
    total_records = len(result_df)
    print(f"✓ Total records processed: {total_records}")
    
    # Check 2: Required columns present
    required_cols = ['TextResourceId', 'IsParent', 'ParentTextResourceId', 'CoreSegment', 'GroupSize']
    missing_cols = [col for col in required_cols if col not in result_df.columns]
    if missing_cols:
        print(f"✗ Missing columns: {missing_cols}")
    else:
        print(f"✓ All required columns present")
    
    # Check 3: Parent assignments
    parents = result_df[result_df['IsParent']]
    children = result_df[~result_df['IsParent']]
    
    print(f"✓ Parents: {len(parents)}")
    print(f"✓ Children: {len(children)}")
    
    # Check 4: Parent references
    invalid_parents = children[children['ParentTextResourceId'].isna()]
    if len(invalid_parents) > 0:
        print(f"✗ Children with null parent: {len(invalid_parents)}")
    else:
        print(f"✓ All children have valid parent references")
    
    # Check 5: Group consistency
    groups = result_df.groupby('CoreSegment')
    print(f"✓ Total groups: {len(groups)}")
    
    for core, group in groups:
        group_parents = group[group['IsParent']]
        if len(group_parents) != 1:
            print(f"✗ Group '{core}' has {len(group_parents)} parents (should be 1)")
        else:
            parent_id = group_parents.iloc[0]['TextResourceId']
            children_in_group = group[~group['IsParent']]
            invalid_children = children_in_group[children_in_group['ParentTextResourceId'] != parent_id]
            if len(invalid_children) > 0:
                print(f"✗ Group '{core}' has children pointing to wrong parent")
            else:
                print(f"✓ Group '{core}' is consistent")
    
    print("Validation completed!")


if __name__ == "__main__":
    main()
