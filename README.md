# TextResource Parent Detection Project

This project aims to identify and label **parent-child relationships** between `TextResourceId` records in a large-scale text resource table (~45K entries), based on the structure of the IDs (dot-separated segments), not on the values themselves.

---

## Objective

To algorithmically detect the **parent TextResourceId** for each entry in the `TextResources` table, by analyzing the dot-separated structure of IDs. The result will:

* Enable clustering of overrides and brand-specific entries.
* Support text maintenance, grouping, and simplification.
* Add clarity to which record is considered the canonical (generic) version of a given text.

---

## Core Logic Summary

1. **Split all `TextResourceId` values** into dot-separated segments (e.g. `Harrods.checkout.Pay` → `[Harrods, checkout, Pay]`).
2. **Identify core segments (candidate parents):**

   * These are real `TextResourceId`s that serve as suffixes for longer entries.
   * E.g., if `checkout.Pay` and `Harrods.checkout.Pay` exist, then `checkout.Pay` is a likely parent.
3. **Assign each record to a core segment group:**

   * Find the longest suffix match from the candidate list.
   * Group all matching records under this core.
4. **Determine the actual parent inside each group:**

   * Fewest number of `.`
   * If tie: exact core match > alphabetical order > earliest DateCreated
5. **Enrich the data with:**

   * `IsParent` boolean
   * `ParentTextResourceId` (null for parent rows)

---

## Project Structure

```
text_resources/
├── data/                          # Input data from DB or CSV
│   └── text_resources.csv
│
├── src/                           # Main logic
│   ├── __init__.py
│   ├── parent_detector.py         # Core algorithm
│   └── data_loader.py            # Data loading utilities
│
├── notebooks/                     # Analysis and exploration
│   └── analysis.py               # Analysis script
│
├── tests/                        # Test suite
│   ├── __init__.py
│   └── test_parent_detector.py   # Comprehensive tests
│
├── output/                       # Results and exports
│
├── requirements.txt              # Dependencies
├── run_analysis.py              # Main execution script
└── README.md                    # This file
```

---

## Installation & Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify installation:**
   ```bash
   python run_analysis.py --test
   ```

---

## Usage

### Quick Start with Sample Data

```bash
# Run with sample data
python run_analysis.py --sample --stats --validate
```

### Using CSV File

```bash
# Run with CSV file
python run_analysis.py --csv data/text_resources.csv --output results.csv
```

### Using Database Connection

```bash
# Run with database connection
python run_analysis.py --db "postgresql://user:pass@localhost/db" --output results.csv
```

### Command Line Options

- `--sample`: Use sample data for testing
- `--csv <path>`: Load data from CSV file
- `--db <connection_string>`: Load data from database
- `--output <path>`: Specify output file (default: output/results.csv)
- `--stats`: Print detailed statistics
- `--validate`: Run validation checks
- `--test`: Run test suite

---

## API Usage

### Basic Usage

```python
from src.parent_detector import TextResourceParentDetector
from src.data_loader import load_text_resources

# Load data
df = load_text_resources(use_sample=True)

# Run algorithm
detector = TextResourceParentDetector()
result_df = detector.process_data(df)

# Get statistics
stats = detector.get_statistics()
print(stats)
```

### Advanced Usage

```python
# Step-by-step processing
detector = TextResourceParentDetector()

# Generate core segments
core_candidates = detector.generate_core_segments(df)

# Assign groups
groups = detector.assign_groups(df)

# Identify parents
result_df = detector.identify_parents(df)
```

---

## Output Format

The algorithm produces a DataFrame with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `TextResourceId` | string | Original text resource ID |
| `IsParent` | boolean | Whether this record is a parent |
| `ParentTextResourceId` | string | Parent ID (null for parents) |
| `CoreSegment` | string | Core segment this record belongs to |
| `GroupSize` | integer | Number of records in the group |

### Example Output

```
TextResourceId              IsParent  ParentTextResourceId  CoreSegment  GroupSize
checkout.Pay                True      None                  checkout.Pay  3
Harrods.checkout.Pay        False     checkout.Pay         checkout.Pay  3
Selfridges.checkout.Pay     False     checkout.Pay         checkout.Pay  3
checkout.Cancel             True      None                  checkout.Cancel 2
Harrods.checkout.Cancel     False     checkout.Cancel      checkout.Cancel 2
```

---

## Algorithm Details

### Core Segment Detection

The algorithm identifies core segments by finding all possible suffixes of existing TextResourceIds:

```python
# For each TextResourceId: "Harrods.checkout.Pay"
segments = ["Harrods", "checkout", "Pay"]
# Check suffixes: "checkout.Pay", "Pay"
# If "checkout.Pay" exists in the dataset, it's a core candidate
```

### Parent Selection Criteria

1. **Fewest dots**: Prefer shorter IDs
2. **Exact core match**: Prefer IDs that exactly match a core segment
3. **Alphabetical order**: Break ties alphabetically
4. **DateCreated**: Use earliest creation date as final tiebreaker

### Group Assignment

Each record is assigned to the group with the longest matching suffix:

```python
# "Harrods.checkout.Pay" matches "checkout.Pay" (longer than "Pay")
# So it goes into the "checkout.Pay" group
```

---

## Testing

### Run All Tests

```bash
python run_analysis.py --test
```

### Run Specific Tests

```bash
pytest tests/test_parent_detector.py -v
```

### Test Coverage

The test suite covers:
- Core segment generation
- Group assignment
- Parent selection logic
- Complete pipeline
- Edge cases and error conditions
- Performance with large datasets

---

## Performance

### Benchmarks

- **Small dataset (8 records)**: ~0.01 seconds
- **Medium dataset (1,000 records)**: ~0.1 seconds
- **Large dataset (45K records)**: ~5-10 seconds (estimated)

### Optimization Features

- Efficient suffix matching using sets
- Minimal memory usage with generators
- Optimized group assignment algorithm

---

## Status

- [x] Core algorithm implementation
- [x] Data loading utilities
- [x] Test suite
- [x] Command-line interface
- [x] Sample data generation
- [x] User documentation
- [x] Quick start guide
- [ ] Load real data (45K rows)
- [ ] Run end-to-end logic on production data
- [ ] Validate 5–10 random groupings manually
- [ ] Decide whether to save results back to DB or export to file

## 📚 Documentation

- **📖 [User Guide](USER_GUIDE.md)** - Complete and detailed user guide
- **⚡ [Quick Start](QUICK_START.md)** - Quick start guide
- **📋 [Cursor Rules](.cursorrules)** - Development rules for the project

---

## Future Improvements

* Add support for visualizing group sizes
* Generate summary statistics: #groups, max overrides, etc.
* Automate integration with internal tools (e.g., CH editor)
* Add support for incremental updates
* Implement caching for large datasets
* Add support for custom parent selection rules

---

## Notes

* This logic works purely on ID structure. No reliance on text value.
* Can be extended to flag conflicts (e.g. two parents for the same core).
* Might be reused for other text systems or configurations (e.g. feature flags, translations).
* The algorithm is deterministic and produces consistent results.
