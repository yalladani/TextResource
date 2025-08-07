# 📖 User Guide - Text Resource Parent Detection

## 🎯 Project Purpose

This project automatically identifies parent-child relationships between `TextResourceId` records in a large text resource table (~45K records), based on the ID structure (dot-separated segments).

### Why is this important?
- **Text Organization**: Identifying canonical (generic) versions and brand-specific overrides
- **Maintenance**: Understanding text structure and relationships
- **Management**: Identifying which texts are "parents" and which are "children" (updates)

---

## 🚀 Installation and Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Verify Installation
```bash
python run_analysis.py --test
```

### 3. Quick Test Run
```bash
python run_analysis.py --sample --stats
```

---

## 📊 How the Algorithm Works

### Step 1: Core Segment Detection
The algorithm finds `TextResourceId` that appear as suffixes of others:
```
Harrods.checkout.Pay  →  checkout.Pay (parent)
Selfridges.checkout.Pay  →  checkout.Pay (parent)
checkout.Pay  →  checkout.Pay (parent itself)
```

### Step 2: Group Creation
Each record is linked to its longest matching suffix:
```
Group 1: checkout.Pay
├── checkout.Pay (parent)
├── Harrods.checkout.Pay (child)
└── Selfridges.checkout.Pay (child)
```

### Step 3: Parent Selection
In each group, the parent is selected based on:
1. **Fewest dots** (shorter)
2. **Exact core match**
3. **Alphabetical order**
4. **Earliest DateCreated**

---

## 🛠️ Using the Project

### Option 1: Sample Data (for testing)
```bash
python run_analysis.py --sample --stats --validate
```

### Option 2: CSV File
```bash
python run_analysis.py --csv data/text_resources.csv --output results.csv
```

### Option 3: Database
```bash
python run_analysis.py --db "postgresql://user:pass@localhost/db" --output results.csv
```

### Option 4: With Detailed Statistics
```bash
python run_analysis.py --csv data.csv --stats --validate
```

---

## 📋 Input Data Format

### Minimum Requirements
CSV file or database table with columns:
- `TextResourceId` (required)
- `DateCreated` (required)

### Optional Columns
- `TextResourceValue` - text value
- `IsDeleted` - whether deleted

### Example CSV File
```csv
TextResourceId,DateCreated,TextResourceValue,IsDeleted
checkout.Pay,2023-01-01,Pay,False
Harrods.checkout.Pay,2023-01-02,Pay (Harrods),False
Selfridges.checkout.Pay,2023-01-03,Pay (Selfridges),False
```

---

## 📈 Output Format

### Output Columns
- `TextResourceId` - original identifier
- `IsParent` - whether this is a parent (True/False)
- `ParentTextResourceId` - parent identifier (null for parents)
- `CoreSegment` - core segment of the group
- `GroupSize` - group size

### Example Output
```csv
TextResourceId,IsParent,ParentTextResourceId,CoreSegment,GroupSize
checkout.Pay,True,,checkout.Pay,3
Harrods.checkout.Pay,False,checkout.Pay,checkout.Pay,3
Selfridges.checkout.Pay,False,checkout.Pay,checkout.Pay,3
```

---

## 📊 Statistics and Analysis

### Available Statistics
- `total_groups` - number of groups
- `total_core_candidates` - number of core segments
- `max_group_size` - largest group size
- `avg_group_size` - average group size

### Running with Statistics
```bash
python run_analysis.py --csv data.csv --stats
```

---

## 🔍 Validation

### Automatic Validation
```bash
python run_analysis.py --csv data.csv --validate
```

### What is Checked?
- ✅ All records processed
- ✅ All required columns present
- ✅ Parents and children assigned correctly
- ✅ Groups consistent
- ✅ Valid links

---

## 🧪 Testing and Debugging

### Running All Tests
```bash
python run_analysis.py --test
```

### Available Tests
- ✅ Core segment detection
- ✅ Group assignment
- ✅ Parent selection
- ✅ Complete processing
- ✅ Edge cases
- ✅ Performance

### Debugging
```bash
# With detailed logs
python run_analysis.py --sample --stats 2>&1 | tee debug.log
```

---

## 📁 File Structure

```
text_resources/
├── src/                    # Source code
│   ├── parent_detector.py  # Main algorithm
│   └── data_loader.py     # Data loading
├── tests/                  # Tests
├── notebooks/              # Analysis
├── output/                 # Results
├── data/                   # Input data
├── run_analysis.py         # Execution script
└── requirements.txt        # Dependencies
```

---

## ⚡ Performance

### Performance Metrics
- **Small data** (8 records): ~0.01 seconds
- **Medium data** (1,000 records): ~0.1 seconds
- **Large data** (45K records): ~5-10 seconds

### Optimizations
- Using sets for fast lookup
- Efficient memory processing
- Optimized O(n²) algorithm

---

## 🚨 Troubleshooting

### Problem: "Missing required columns"
**Solution**: Ensure input file contains `TextResourceId` and `DateCreated`

### Problem: "DataFrame is empty"
**Solution**: Check that input file is not empty

### Problem: "ModuleNotFoundError"
**Solution**: Install dependencies: `pip install -r requirements.txt`

### Problem: Slow performance
**Solution**: 
- Check input file size
- Use small data for testing
- Check available memory

---

## 🔧 Advanced Customization

### Changing Input Format
Edit `src/data_loader.py` to match your columns

### Changing Parent Selection Logic
Edit `src/parent_detector.py` in the `_select_parent` method

### Adding Visualizations
Use `notebooks/analysis.py` for advanced analysis

---

## 📞 Support and Help

### Detailed Logs
```bash
python run_analysis.py --sample --stats 2>&1 | tee full_log.txt
```

### Complete Validation
```bash
python run_analysis.py --sample --validate --stats
```

### Advanced Analysis
```bash
python notebooks/analysis.py
```

---

## 📝 Usage Examples

### Example 1: Quick Test
```bash
# Run with sample data
python run_analysis.py --sample --stats
```

### Example 2: Process Real File
```bash
# Process CSV file with statistics
python run_analysis.py --csv my_data.csv --stats --validate
```

### Example 3: Database Connection
```bash
# Connect to PostgreSQL
python run_analysis.py --db "postgresql://user:pass@localhost/db" --output results.csv
```

### Example 4: Full Tests
```bash
# Run all tests
python run_analysis.py --test
```

---

## 🎯 Summary

This project provides:
- ✅ **Automatic detection** of parent-child relationships
- ✅ **Excellent performance** for large datasets
- ✅ **Comprehensive testing** for quality
- ✅ **Complete documentation** and easy usage
- ✅ **Flexibility** in input formats

**The project is ready for use with real data!** 🚀
