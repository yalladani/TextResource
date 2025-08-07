"""
Text Resource Parent Detection Analysis Script

This script demonstrates and tests the parent detection algorithm.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import time
from src.parent_detector import TextResourceParentDetector
from src.data_loader import load_text_resources

# Set up plotting
plt.style.use('default')
sns.set_palette("husl")


def main():
    print("Text Resource Parent Detection Analysis")
    print("=" * 50)
    
    # 1. Load Sample Data
    print("\n1. Loading sample data...")
    df = load_text_resources(use_sample=True)
    print(f"Loaded {len(df)} records")
    print(df.head())
    
    # 2. Run Parent Detection Algorithm
    print("\n2. Running parent detection algorithm...")
    detector = TextResourceParentDetector()
    result_df = detector.process_data(df)
    
    print("Results:")
    print(result_df[['TextResourceId', 'IsParent', 'ParentTextResourceId', 'CoreSegment', 'GroupSize']].head(10))
    
    # 3. Analyze Results
    print("\n3. Analyzing results...")
    stats = detector.get_statistics()
    print("Algorithm Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\nGroups:")
    for core, members in detector.groups.items():
        print(f"\nCore: {core}")
        print(f"Members: {members}")
        print(f"Parent: {detector.parent_assignments[core]}")
    
    # 4. Validate Results
    print("\n4. Validating results...")
    print("Manual Validation:")
    print("=" * 50)
    
    test_cases = [
        ('checkout.Pay', ['checkout.Pay', 'Harrods.checkout.Pay', 'Selfridges.checkout.Pay']),
        ('checkout.Cancel', ['checkout.Cancel', 'Harrods.checkout.Cancel']),
        ('product.AddToCart', ['product.AddToCart', 'Harrods.product.AddToCart', 'Selfridges.product.AddToCart'])
    ]
    
    for expected_parent, expected_members in test_cases:
        print(f"\nTesting group with parent: {expected_parent}")
        
        # Find the group
        group_data = result_df[result_df['TextResourceId'].isin(expected_members)]
        
        if len(group_data) > 0:
            actual_parent = group_data[group_data['IsParent']]['TextResourceId'].iloc[0]
            print(f"  Expected parent: {expected_parent}")
            print(f"  Actual parent: {actual_parent}")
            print(f"  ✓ Correct" if actual_parent == expected_parent else f"  ✗ Incorrect")
            
            print(f"  Members: {list(group_data['TextResourceId'])}")
        else:
            print(f"  ✗ Group not found")
    
    print("\n" + "=" * 50)
    
    # 5. Performance Analysis
    print("\n5. Performance analysis...")
    print("Performance Test:")
    print("=" * 30)
    
    # Create larger sample dataset
    large_data = []
    for i in range(1000):
        large_data.append({
            'TextResourceId': f'resource{i}.section{i%10}.item{i%100}',
            'DateCreated': pd.Timestamp('2023-01-01') + pd.Timedelta(days=i),
            'TextResourceValue': f'Value {i}',
            'IsDeleted': False
        })
        
        # Add some brand-specific versions
        if i % 3 == 0:
            large_data.append({
                'TextResourceId': f'Brand{i%5}.resource{i}.section{i%10}.item{i%100}',
                'DateCreated': pd.Timestamp('2023-01-01') + pd.Timedelta(days=i),
                'TextResourceValue': f'Brand Value {i}',
                'IsDeleted': False
            })
    
    large_df = pd.DataFrame(large_data)
    print(f"Created large dataset with {len(large_df)} records")
    
    # Test performance
    start_time = time.time()
    large_detector = TextResourceParentDetector()
    large_result = large_detector.process_data(large_df)
    end_time = time.time()
    
    print(f"Processing time: {end_time - start_time:.2f} seconds")
    print(f"Records per second: {len(large_df) / (end_time - start_time):.0f}")
    
    # Show statistics
    large_stats = large_detector.get_statistics()
    print(f"\nLarge dataset statistics:")
    for key, value in large_stats.items():
        print(f"  {key}: {value}")
    
    # 6. Create visualizations
    print("\n6. Creating visualizations...")
    create_visualizations(result_df)
    
    print("\nAnalysis completed successfully!")


def create_visualizations(result_df):
    """Create and save visualizations of the results."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Group size distribution
    group_sizes = result_df['GroupSize'].value_counts().sort_index()
    axes[0, 0].bar(group_sizes.index, group_sizes.values)
    axes[0, 0].set_title('Group Size Distribution')
    axes[0, 0].set_xlabel('Group Size')
    axes[0, 0].set_ylabel('Number of Groups')
    
    # 2. Parent vs Child distribution
    parent_child_counts = result_df['IsParent'].value_counts()
    axes[0, 1].pie(parent_child_counts.values, labels=['Children', 'Parents'], autopct='%1.1f%%')
    axes[0, 1].set_title('Parent vs Child Distribution')
    
    # 3. Core segments
    core_counts = result_df['CoreSegment'].value_counts()
    axes[1, 0].bar(range(len(core_counts)), core_counts.values)
    axes[1, 0].set_title('Records per Core Segment')
    axes[1, 0].set_xlabel('Core Segment Index')
    axes[1, 0].set_ylabel('Number of Records')
    
    # 4. Dot count distribution
    dot_counts = result_df['TextResourceId'].str.count('.')
    axes[1, 1].hist(dot_counts, bins=range(dot_counts.max() + 2), alpha=0.7)
    axes[1, 1].set_title('Dot Count Distribution')
    axes[1, 1].set_xlabel('Number of Dots')
    axes[1, 1].set_ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig('output/analysis_results.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("Visualizations saved to output/analysis_results.png")


if __name__ == "__main__":
    main()
