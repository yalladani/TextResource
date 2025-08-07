"""
Test suite for Text Resource Parent Detection Algorithm
"""

import pytest
import pandas as pd
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parent_detector import TextResourceParentDetector
from src.data_loader import create_sample_data


class TestTextResourceParentDetector:
    """Test cases for the TextResourceParentDetector class."""
    
    def setup_method(self):
        """Set up test data before each test."""
        self.detector = TextResourceParentDetector()
        self.sample_df = create_sample_data()
    
    def test_generate_core_segments(self):
        """Test core segment generation."""
        core_segments = self.detector.generate_core_segments(self.sample_df)
        
        # Check that expected core segments are found
        expected_cores = {'checkout.Pay', 'checkout.Cancel', 'product.AddToCart'}
        assert expected_cores.issubset(core_segments)
        
        # Check that all core segments exist in the original data
        all_ids = set(self.sample_df['TextResourceId'])
        for core in core_segments:
            assert core in all_ids
    
    def test_find_longest_suffix_match(self):
        """Test longest suffix matching."""
        self.detector.generate_core_segments(self.sample_df)
        
        # Test cases
        test_cases = [
            ('Harrods.checkout.Pay', 'checkout.Pay'),
            ('Selfridges.checkout.Pay', 'checkout.Pay'),
            ('Harrods.product.AddToCart', 'product.AddToCart'),
            ('checkout.Pay', None),  # Should not match itself
        ]
        
        for text_id, expected_match in test_cases:
            result = self.detector._find_longest_suffix_match(text_id)
            assert result == expected_match
    
    def test_assign_groups(self):
        """Test group assignment."""
        self.detector.generate_core_segments(self.sample_df)
        groups = self.detector.assign_groups(self.sample_df)
        
        # Check that groups are created
        assert len(groups) > 0
        
        # Check specific expected groups
        assert 'checkout.Pay' in groups
        assert 'checkout.Cancel' in groups
        assert 'product.AddToCart' in groups
        
        # Check group members
        pay_group = groups['checkout.Pay']
        assert 'checkout.Pay' in pay_group
        assert 'Harrods.checkout.Pay' in pay_group
        assert 'Selfridges.checkout.Pay' in pay_group
    
    def test_select_parent(self):
        """Test parent selection logic."""
        self.detector.generate_core_segments(self.sample_df)
        
        # Test single member group
        single_member = ['checkout.Pay']
        parent = self.detector._select_parent(single_member, self.sample_df)
        assert parent == 'checkout.Pay'
        
        # Test group with multiple members
        multiple_members = ['checkout.Pay', 'Harrods.checkout.Pay', 'Selfridges.checkout.Pay']
        parent = self.detector._select_parent(multiple_members, self.sample_df)
        # Should select the one with fewest dots (checkout.Pay)
        assert parent == 'checkout.Pay'
    
    def test_identify_parents(self):
        """Test complete parent identification."""
        self.detector.generate_core_segments(self.sample_df)
        self.detector.assign_groups(self.sample_df)
        result_df = self.detector.identify_parents(self.sample_df)
        
        # Check that all records are processed
        assert len(result_df) == len(self.sample_df)
        
        # Check required columns exist
        required_cols = ['TextResourceId', 'IsParent', 'ParentTextResourceId', 'CoreSegment', 'GroupSize']
        for col in required_cols:
            assert col in result_df.columns
        
        # Check that parents have ParentTextResourceId as None
        parents = result_df[result_df['IsParent']]
        assert all(parents['ParentTextResourceId'].isna())
        
        # Check that children have ParentTextResourceId set
        children = result_df[~result_df['IsParent']]
        assert all(~children['ParentTextResourceId'].isna())
    
    def test_process_data_complete_pipeline(self):
        """Test the complete data processing pipeline."""
        result_df = self.detector.process_data(self.sample_df)
        
        # Check that all original data is preserved
        assert len(result_df) == len(self.sample_df)
        
        # Check that parent assignments are correct
        pay_group = result_df[result_df['CoreSegment'] == 'checkout.Pay']
        pay_parent = pay_group[pay_group['IsParent']]['TextResourceId'].iloc[0]
        assert pay_parent == 'checkout.Pay'
        
        # Check that children point to correct parent
        pay_children = pay_group[~pay_group['IsParent']]
        assert all(pay_children['ParentTextResourceId'] == 'checkout.Pay')
    
    def test_get_statistics(self):
        """Test statistics generation."""
        self.detector.process_data(self.sample_df)
        stats = self.detector.get_statistics()
        
        # Check that all expected statistics are present
        expected_keys = ['total_groups', 'total_core_candidates', 'group_sizes', 
                        'max_group_size', 'avg_group_size']
        for key in expected_keys:
            assert key in stats
        
        # Check that statistics are reasonable
        assert stats['total_groups'] > 0
        assert stats['total_core_candidates'] > 0
        assert stats['max_group_size'] > 0
        assert stats['avg_group_size'] > 0
    
    def test_edge_cases(self):
        """Test edge cases and error conditions."""
        # Test with empty DataFrame
        empty_df = pd.DataFrame(columns=['TextResourceId', 'DateCreated'])
        detector = TextResourceParentDetector()
        
        with pytest.raises(ValueError):
            detector.process_data(empty_df)
        
        # Test with missing required columns
        invalid_df = pd.DataFrame({'TextResourceId': ['test']})
        
        with pytest.raises(ValueError):
            detector.process_data(invalid_df)
    
    def test_performance_with_large_dataset(self):
        """Test performance with larger dataset."""
        # Create larger test dataset
        large_data = []
        for i in range(100):
            large_data.append({
                'TextResourceId': f'resource{i}.section{i%10}.item{i%100}',
                'DateCreated': datetime(2023, 1, 1),
                'TextResourceValue': f'Value {i}',
                'IsDeleted': False
            })
            
            # Add brand-specific versions
            if i % 3 == 0:
                large_data.append({
                    'TextResourceId': f'Brand{i%5}.resource{i}.section{i%10}.item{i%100}',
                    'DateCreated': datetime(2023, 1, 1),
                    'TextResourceValue': f'Brand Value {i}',
                    'IsDeleted': False
                })
        
        large_df = pd.DataFrame(large_data)
        detector = TextResourceParentDetector()
        
        # Should complete without errors
        result_df = detector.process_data(large_df)
        assert len(result_df) == len(large_df)
        
        # Check that groups are created
        stats = detector.get_statistics()
        assert stats['total_groups'] > 0


if __name__ == "__main__":
    pytest.main([__file__])
