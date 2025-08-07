"""
Text Resource Parent Detection Algorithm

This module implements the core logic for identifying parent-child relationships
between TextResourceId records based on their dot-separated structure.
"""

import pandas as pd
import logging
from typing import Set, List, Dict, Optional, Tuple
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextResourceParentDetector:
    """
    Main class for detecting parent-child relationships in TextResource records.
    
    The algorithm works by:
    1. Identifying core segments that serve as potential parents
    2. Grouping records by their longest matching suffix
    3. Selecting the actual parent within each group
    """
    
    def __init__(self):
        self.core_candidates: Set[str] = set()
        self.groups: Dict[str, List[str]] = defaultdict(list)
        self.parent_assignments: Dict[str, str] = {}
        
    def generate_core_segments(self, df: pd.DataFrame) -> Set[str]:
        """
        Identify core segments that serve as potential parents.
        
        Args:
            df: DataFrame with 'TextResourceId' column
            
        Returns:
            Set of core segment candidates
        """
        logger.info("Generating core segments...")
        all_ids = set(df['TextResourceId'].dropna())
        self.core_candidates = set()
        
        for text_id in all_ids:
            segments = text_id.split('.')
            # Check all possible suffixes
            for i in range(1, len(segments)):
                candidate = '.'.join(segments[i:])
                if candidate in all_ids:
                    self.core_candidates.add(candidate)
        
        logger.info(f"Found {len(self.core_candidates)} core candidates")
        return self.core_candidates
    
    def _find_longest_suffix_match(self, text_id: str) -> Optional[str]:
        """
        Find the longest suffix match from core candidates.
        
        Args:
            text_id: The TextResourceId to match
            
        Returns:
            The longest matching core candidate, or None if no match
        """
        segments = text_id.split('.')
        best_match = None
        best_length = 0
        
        for i in range(1, len(segments)):
            suffix = '.'.join(segments[i:])
            if suffix in self.core_candidates and len(suffix) > best_length:
                best_match = suffix
                best_length = len(suffix)
        
        return best_match
    
    def assign_groups(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """
        Assign each record to a group based on longest suffix match.
        
        Args:
            df: DataFrame with 'TextResourceId' column
            
        Returns:
            Dictionary mapping core segments to their member TextResourceIds
        """
        logger.info("Assigning records to groups...")
        self.groups = defaultdict(list)
        
        for _, row in df.iterrows():
            text_id = row['TextResourceId']
            if pd.isna(text_id):
                continue
                
            best_match = self._find_longest_suffix_match(text_id)
            
            if best_match:
                self.groups[best_match].append(text_id)
            else:
                # If no suffix match, treat as standalone
                self.groups[text_id].append(text_id)
        
        logger.info(f"Created {len(self.groups)} groups")
        return dict(self.groups)
    
    def _select_parent(self, members: List[str], df: pd.DataFrame) -> str:
        """
        Select the parent from a group of members.
        
        Selection criteria (in order):
        1. Fewest number of dots
        2. Exact core match
        3. Alphabetical order
        4. Earliest DateCreated
        
        Args:
            members: List of TextResourceIds in the group
            df: Original DataFrame with DateCreated column
            
        Returns:
            The selected parent TextResourceId
        """
        if len(members) == 1:
            return members[0]
        
        # Get member data
        member_data = df[df['TextResourceId'].isin(members)].copy()
        
        # Calculate dot counts
        member_data['dot_count'] = member_data['TextResourceId'].str.count('.')
        
        # Find minimum dot count
        min_dots = member_data['dot_count'].min()
        candidates = member_data[member_data['dot_count'] == min_dots]
        
        if len(candidates) == 1:
            return candidates.iloc[0]['TextResourceId']
        
        # If tie, prefer exact core match
        core_segments = set(self.core_candidates)
        exact_matches = candidates[candidates['TextResourceId'].isin(core_segments)]
        
        if len(exact_matches) == 1:
            return exact_matches.iloc[0]['TextResourceId']
        elif len(exact_matches) > 1:
            candidates = exact_matches
        
        # If still tie, sort alphabetically and take first
        candidates = candidates.sort_values('TextResourceId')
        return candidates.iloc[0]['TextResourceId']
    
    def identify_parents(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Identify parents for all records and create result DataFrame.
        
        Args:
            df: Original DataFrame with TextResourceId and DateCreated columns
            
        Returns:
            DataFrame with parent assignments
        """
        logger.info("Identifying parents for all groups...")
        results = []
        
        for core, members in self.groups.items():
            parent = self._select_parent(members, df)
            self.parent_assignments[core] = parent
            
            for member in members:
                is_parent = member == parent
                results.append({
                    'TextResourceId': member,
                    'IsParent': is_parent,
                    'ParentTextResourceId': None if is_parent else parent,
                    'CoreSegment': core,
                    'GroupSize': len(members)
                })
        
        result_df = pd.DataFrame(results)
        logger.info(f"Processed {len(result_df)} records")
        return result_df
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Complete pipeline: generate cores, assign groups, identify parents.
        
        Args:
            df: DataFrame with TextResourceId and DateCreated columns
            
        Returns:
            DataFrame with complete parent assignments
        """
        logger.info("Starting complete parent detection pipeline...")
        
        # Ensure required columns exist
        required_cols = ['TextResourceId', 'DateCreated']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        # Check for empty DataFrame
        if df.empty:
            raise ValueError("DataFrame is empty")
        
        # Run pipeline
        self.generate_core_segments(df)
        self.assign_groups(df)
        result_df = self.identify_parents(df)
        
        # Merge with original data
        final_df = df.merge(result_df, on='TextResourceId', how='left')
        
        logger.info("Pipeline completed successfully")
        return final_df
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about the parent detection results.
        
        Returns:
            Dictionary with various statistics
        """
        stats = {
            'total_groups': len(self.groups),
            'total_core_candidates': len(self.core_candidates),
            'group_sizes': [len(members) for members in self.groups.values()],
            'max_group_size': max(len(members) for members in self.groups.values()) if self.groups else 0,
            'avg_group_size': sum(len(members) for members in self.groups.values()) / len(self.groups) if self.groups else 0
        }
        
        return stats
