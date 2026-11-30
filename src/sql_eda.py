"""Run the SQL queries in sql/eda_queries.sql against the cleaned data with DuckDB.

Writes every result table to reports/sql_results.md.
"""
import duckdb

from src.data import ROOT, load_clean

SQL_FILE = ROOT / "sql" / "eda_queries.sql"
OUT_FILE = ROOT / "reports" / "sql_results.md"


def parse_queries(text: str) -> dict[str, str]:
    queries, name, lines = {}, None, []
    for line in text.splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(lines)
            name, lines = line.split(":", 1)[1].strip(), []
        elif name:
            lines.append(line)
    if name:
        queries[name] = "\n".join(lines)
    return queries


def main():
    credit = load_clean()  # DuckDB can query a pandas DataFrame by its variable name
    con = duckdb.connect()
    con.register("credit", credit)
    parts = ["# SQL exploratory analysis\n"]
    for name, sql in parse_queries(SQL_FILE.read_text()).items():
        result = con.execute(sql).df()
        print(f"\n== {name} ==\n{result.to_string(index=False)}")
        parts.append(f"## {name}\n\n{result.to_markdown(index=False)}\n")
    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text("\n".join(parts))
    print(f"\nSaved to {OUT_FILE}")


if __name__ == "__main__":
    main()
