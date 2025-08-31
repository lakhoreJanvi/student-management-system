from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import List, Optional
import pandas as pd

logger = logging.getLogger(__name__)

@dataclass
class Student:
    id: int
    name: str
    age: int
    grade: str

    @staticmethod
    def from_series(s: pd.Series) -> "Student":
        return Student(
            id=int(s["id"]),
            name=str(s["name"]),
            age=int(s["age"]),
            grade=str(s["grade"]).strip(),
        )
    
class StudentManager:
    """Manages student records: load, list, search, sort."""

    def __init__(self) -> None:
        self._df: Optional[pd.DataFrame] = None

    # ---------- Load ----------
    def load_from_file(self, path: str) -> int:
        """Load CSV into memory. Returns record count."""
        df = pd.read_csv(path)
        required = {"id", "name", "age", "grade"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        # Normalize types
        df = df.astype({"id": "int64", "name": "string", "age": "int64", "grade": "string"})
        self._df = df
        logger.info("Loaded %d records from %s", len(df), path)
        return len(df)
    
    # ---------- Views ----------
    def list_students(self) -> List[Student]:
        self._ensure_loaded()
        assert self._df is not None
        return [Student.from_series(row) for _, row in self._df.iterrows()]

    # ---------- Search ----------
    def search_by_id(self, sid: int) -> Optional[Student]:
        self._ensure_loaded()
        assert self._df is not None
        match = self._df.loc[self._df["id"] == int(sid)]
        if match.empty:
            return None
        return Student.from_series(match.iloc[0])
    
    def search_by_name(self, name: str) -> List[Student]:
        self._ensure_loaded()
        assert self._df is not None
        mask = self._df["name"].str.contains(str(name), case=False, na=False)
        return [Student.from_series(row) for _, row in self._df[mask].iterrows()]

    # ---------- Sort ----------
    def sort_by(self, column: str, ascending: bool = True) -> int:
        self._ensure_loaded()
        assert self._df is not None
        if column not in self._df.columns:
            raise ValueError(f"Unknown column: {column}")
        self._df = self._df.sort_values(by=column, ascending=ascending, kind="stable").reset_index(drop=True)
        return len(self._df)
    
    # ---------- Export ----------
    def to_records(self) -> List[dict]:
        self._ensure_loaded()
        assert self._df is not None
        return self._df.to_dict(orient="records")

    def _ensure_loaded(self) -> None:
        if self._df is None:
            raise RuntimeError("No data loaded. Call load_from_file() first.")