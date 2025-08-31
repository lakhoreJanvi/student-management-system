# Student Record Management System (Python)
A mini-system showcasing OOP, file handling, sorting/searching, WebSocket networking (client ↔ server), performance metrics, logging, and tests.

## Features
- Load students from CSV-like text (id,name,age,grade)
- List, search (id/name), sort by any column
- Send records over WebSocket (client → server)
- Server receives and saves to CSV
- Performance metrics printed & logged
- Optional memory usage via psutil
- Unit tests for core logic

## Tech Stack
- Python 3.10+
- pandas, websockets, psutil

## Project Structure
## Setup
```bash
# 1) Create & activate a venv
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate

# 2) Install deps
pip install -r requirements.txt

Run
Start the WebSocket server
python server/server.py --host 0.0.0.0 --port 8765

Run the client
python client/client.py --file data/students.txt --sort name --server ws://localhost:8765

Options
python client/client.py --file data/students.txt --search-id 3
python client/client.py --file data/students.txt --search-name "Alice"

# Sort by a column (id, name, age, grade)
python client/client.py --file data/students.txt --sort age

## 📦 `data/students.txt`
```csv
id,name,age,grade
1,Alice,20,A
2,Bob,21,B
3,Charlie,19,A
4,Diana,22,C
5,Eric,20,B

### Performance Results (Example Run with 5 records)
- Records processed: 5
- Load + Parse input: 0.0040 sec
- Sort: negligible (not shown in log)
- Transmit data: 0.0212 sec
- Save CSV: 0.0040 sec
- Memory usage: 70 MB
- Bottlenecks: None for small input; file I/O dominates for larger files.
