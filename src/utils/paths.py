"""
table and figure path utilities
"""

from pathlib import Path
from config.settings import FIGURES_DIR, TABLES_DIR


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_figure_dir(subfolder: str) -> Path:
    return ensure_dir(FIGURES_DIR / subfolder)


def get_table_dir(subfolder: str) -> Path:
    return ensure_dir(TABLES_DIR / subfolder)


def get_figure_path(subfolder: str, filename: str) -> Path:
    return get_figure_dir(subfolder) / filename


def get_table_path(subfolder: str, filename: str) -> Path:
    return get_table_dir(subfolder) / filename
