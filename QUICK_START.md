# ⚡ Quick Start Guide - Text Resource Parent Detection

## 🚀 Get Started in 5 Minutes

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Quick Test
```bash
python run_analysis.py --sample --stats
```

### 3. Run on Real Data
```bash
python run_analysis.py --csv your_data.csv --output results.csv
```

---

## 📋 Minimum Requirements

CSV file with columns:
- `TextResourceId` (required)
- `DateCreated` (required)

### Example Input File
```csv
TextResourceId,DateCreated,TextResourceValue
checkout.Pay,2023-01-01,Pay
Harrods.checkout.Pay,2023-01-02,Pay (Harrods)
Selfridges.checkout.Pay,2023-01-03,Pay (Selfridges)
```

---

## 🎯 Expected Output

```csv
TextResourceId,IsParent,ParentTextResourceId,CoreSegment,GroupSize
checkout.Pay,True,,checkout.Pay,3
Harrods.checkout.Pay,False,checkout.Pay,checkout.Pay,3
Selfridges.checkout.Pay,False,checkout.Pay,checkout.Pay,3
```

---

## 🔧 Useful Commands

### Test with Sample Data
```bash
python run_analysis.py --sample --stats --validate
```

### Process CSV File
```bash
python run_analysis.py --csv data.csv --output results.csv
```

### Connect to Database
```bash
python run_analysis.py --db "postgresql://user:pass@localhost/db"
```

### Run Tests
```bash
python run_analysis.py --test
```

---

## 🚨 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Missing required columns" | Ensure you have `TextResourceId` and `DateCreated` |
| "ModuleNotFoundError" | Run `pip install -r requirements.txt` |
| Slow performance | Check input file size |

---

## 📞 Additional Help

- 📖 **Full Guide**: `USER_GUIDE.md`
- 🧪 **Tests**: `python run_analysis.py --test`
- 📊 **Analysis**: `python notebooks/analysis.py`

**The project is ready to use!** 🎯
