from pathlib import Path

# ----------------------------
# Project paths
# ----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"

REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"

NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
SRC_DIR = PROJECT_ROOT / "src"

# Ensure core directories exist
for path in [
    DATA_DIR,
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    EXTERNAL_DATA_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
    TABLES_DIR,
]:
    path.mkdir(parents=True, exist_ok=True)

# ----------------------------
# Market / project defaults
# ----------------------------
TRADING_DAYS_PER_YEAR = 252

DEFAULT_TICKER = "0050.TW"
DEFAULT_START = "2008-01-01"
ADJUSTED_START = "2014-01-01"
# DEFAULT_END = None
DEFAULT_END = "2026-03-31"

USE_YFINANCE_CACHE = True
CACHE_AS_CSV = True
DEFAULT_REFRESH = False


DEFAULT_PRICE_COL = "close"

DRAWDOWN_THRESHOLDS = [-0.05, -0.10, -0.15, -0.20]
FORWARD_HORIZONS = [5, 20, 60, 120, 252]

MIN_EVENT_GAP_DAYS = 20

# ----------------------------
# File naming / cache settings
# ----------------------------
USE_YFINANCE_CACHE = True
CACHE_AS_CSV = True
