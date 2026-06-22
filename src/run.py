"""
run.py
======
A small command-line tool to run the analytical queries in sql/queries.sql.

Usage:
    python run.py                       # list available queries
    python run.py top_students_by_gpa   # run one query by name
    python run.py --all                 # run every query in sequence

The queries themselves live in SQL (not hard-coded here) so the analysis is
easy to read, version, and extend. This module just parses the named blocks,
executes them, and prints the results as a tidy table.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "campus.db"
QUERIES = ROOT / "sql" / "queries.sql"


def parse_named_queries(text: str) -> dict[str, str]:
    """
    Split queries.sql into {name: sql} using the -- @name: tags as delimiters.
    """
    queries: dict[str, str] = {}
    current_name = None
    buffer: list[str] = []

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("-- @name:"):
            # Save the previous block before starting a new one.
            if current_name:
                queries[current_name] = "\n".join(buffer).strip()
            current_name = stripped.split("-- @name:", 1)[1].strip()
            buffer = []
        elif current_name:
            buffer.append(line)

    if current_name:
        queries[current_name] = "\n".join(buffer).strip()
    return queries


def run_query(conn: sqlite3.Connection, sql: str):
    """Execute a query and return (column_names, rows)."""
    cur = conn.execute(sql)
    cols = [d[0] for d in cur.description]
    return cols, cur.fetchall()


def print_table(cols, rows):
    """Pretty-print results as an aligned text table."""
    widths = [len(c) for c in cols]
    for row in rows:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(str(val)))
    line = "  ".join(c.ljust(widths[i]) for i, c in enumerate(cols))
    print(line)
    print("  ".join("-" * widths[i] for i in range(len(cols))))
    for row in rows:
        print("  ".join(str(v).ljust(widths[i]) for i, v in enumerate(row)))


def main():
    if not DB_PATH.exists():
        sys.exit("Database not found. Run `python seed.py` first.")

    queries = parse_named_queries(QUERIES.read_text())
    args = sys.argv[1:]

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    if not args:
        print("Available queries:")
        for name in queries:
            print(f"  - {name}")
        print("\nRun one with:  python run.py <name>   (or --all)")
        return

    names = list(queries) if args[0] == "--all" else [args[0]]

    for name in names:
        if name not in queries:
            print(f"[run] Unknown query: {name}")
            continue
        print(f"\n=== {name} ===")
        cols, rows = run_query(conn, queries[name])
        print_table(cols, rows)

    conn.close()


if __name__ == "__main__":
    main()
