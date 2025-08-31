from __future__ import annotations
import tempfile
from client.student_manager import StudentManager

CSV_DATA = """id,name,age,grade
1,Alice,20,A
2,Bob,21,F
3,Charlie,19,A
4,Diana,21,D
"""

def write_temp_csv(data: str) -> str:
    """Helper to write a temporary CSV file and return its path."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w")
    tmp.write(data)
    tmp.close()
    return tmp.name

def test_load_students_and_count():
    path = write_temp_csv(CSV_DATA)
    mgr = StudentManager()
    count = mgr.load_from_file(path)
    assert count == 4

def test_sort_by_age():
    path = write_temp_csv(CSV_DATA)
    mgr = StudentManager()
    mgr.load_from_file(path)
    mgr.sort_by("age")
    recs = mgr.to_records()
    assert [r["name"] for r in recs] == ["Charlie", "Alice", "Bob", "Diana"]

def test_search_by_id():
    path = write_temp_csv(CSV_DATA)
    mgr = StudentManager()
    mgr.load_from_file(path)
    student = mgr.search_by_id(2)
    assert student is not None
    assert student.name == "Bob"

def test_search_by_name():
    path = write_temp_csv(CSV_DATA)
    mgr = StudentManager()
    mgr.load_from_file(path)
    results = mgr.search_by_name("li")
    names = {s.name for s in results}
    assert names == {"Alice", "Charlie"}