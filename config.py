from pathlib import Path
ROOT = Path(__file__).resolve().parent
RAW_DATA = ROOT / "data" / "raw"
PROCESSED_DATA = ROOT / "data" / "processed"
DATABASE = ROOT / "database" / "retail.sqlite"
RANDOM_STATE = 42
