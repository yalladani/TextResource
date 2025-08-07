"""
Data Loader for Text Resource Parent Detection

This module handles loading text resource data from various sources
(CSV files, database connections, etc.)
"""

import pandas as pd
import logging
from typing import Optional, Union
from pathlib import Path
from datetime import datetime

# Optional SQLAlchemy import
try:
    import sqlalchemy as sa
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    sa = None

logger = logging.getLogger(__name__)


def load_from_csv(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load text resource data from CSV file.
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        DataFrame with text resource data
    """
    logger.info(f"Loading data from CSV: {file_path}")
    
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} records from CSV")
        return df
    except Exception as e:
        logger.error(f"Error loading CSV file: {e}")
        raise


def load_from_database(connection_string: str, query: Optional[str] = None) -> pd.DataFrame:
    """
    Load text resource data from database.
    
    Args:
        connection_string: Database connection string
        query: Optional custom SQL query
        
    Returns:
        DataFrame with text resource data
    """
    if not SQLALCHEMY_AVAILABLE:
        raise ImportError("SQLAlchemy is required for database connections. Install with: pip install sqlalchemy")
    
    logger.info("Loading data from database...")
    
    try:
        engine = sa.create_engine(connection_string)
        
        if query is None:
            query = """
            SELECT 
                TextResourceId,
                DateCreated,
                TextResourceValue,
                IsDeleted
            FROM TextResources
            WHERE IsDeleted = 0 OR IsDeleted IS NULL
            ORDER BY TextResourceId
            """
        
        df = pd.read_sql(query, engine)
        logger.info(f"Loaded {len(df)} records from database")
        return df
        
    except Exception as e:
        logger.error(f"Error loading from database: {e}")
        raise


def create_sample_data() -> pd.DataFrame:
    """
    Create sample data for testing and development.
    
    Returns:
        DataFrame with sample text resource data
    """
    sample_data = [
        {
            'TextResourceId': 'checkout.Pay',
            'DateCreated': datetime(2023, 1, 1),
            'TextResourceValue': 'Pay',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'Harrods.checkout.Pay',
            'DateCreated': datetime(2023, 1, 2),
            'TextResourceValue': 'Pay (Harrods)',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'Selfridges.checkout.Pay',
            'DateCreated': datetime(2023, 1, 3),
            'TextResourceValue': 'Pay (Selfridges)',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'checkout.Cancel',
            'DateCreated': datetime(2023, 1, 4),
            'TextResourceValue': 'Cancel',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'Harrods.checkout.Cancel',
            'DateCreated': datetime(2023, 1, 5),
            'TextResourceValue': 'Cancel (Harrods)',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'product.AddToCart',
            'DateCreated': datetime(2023, 1, 6),
            'TextResourceValue': 'Add to Cart',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'Harrods.product.AddToCart',
            'DateCreated': datetime(2023, 1, 7),
            'TextResourceValue': 'Add to Cart (Harrods)',
            'IsDeleted': False
        },
        {
            'TextResourceId': 'Selfridges.product.AddToCart',
            'DateCreated': datetime(2023, 1, 8),
            'TextResourceValue': 'Add to Cart (Selfridges)',
            'IsDeleted': False
        }
    ]
    
    df = pd.DataFrame(sample_data)
    logger.info(f"Created sample data with {len(df)} records")
    return df


def validate_data(df: pd.DataFrame) -> bool:
    """
    Validate that the DataFrame has required columns and data.
    
    Args:
        df: DataFrame to validate
        
    Returns:
        True if valid, raises ValueError if not
    """
    required_columns = ['TextResourceId', 'DateCreated']
    
    # Check required columns
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    # Check for empty DataFrame
    if df.empty:
        raise ValueError("DataFrame is empty")
    
    # Check for null TextResourceIds
    null_ids = df['TextResourceId'].isnull().sum()
    if null_ids > 0:
        logger.warning(f"Found {null_ids} records with null TextResourceId")
    
    # Check for duplicate TextResourceIds
    duplicates = df['TextResourceId'].duplicated().sum()
    if duplicates > 0:
        logger.warning(f"Found {duplicates} duplicate TextResourceIds")
    
    logger.info("Data validation passed")
    return True


def load_text_resources(source: Union[str, Path, None] = None, 
                       connection_string: Optional[str] = None,
                       use_sample: bool = False) -> pd.DataFrame:
    """
    Main function to load text resource data from various sources.
    
    Args:
        source: Path to CSV file
        connection_string: Database connection string
        use_sample: Whether to use sample data
        
    Returns:
        DataFrame with text resource data
    """
    if use_sample:
        df = create_sample_data()
    elif source:
        df = load_from_csv(source)
    elif connection_string:
        df = load_from_database(connection_string)
    else:
        raise ValueError("Must provide source, connection_string, or use_sample=True")
    
    # Validate the data
    validate_data(df)
    
    return df
