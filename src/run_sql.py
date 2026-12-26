"""Load the CSVs into SQLite (output/admissions.db), run every query in sql/, save the results as CSV."""
import csv, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(path=":memory:"):
    con = sqlite3.connect(path)
    for f in sorted((ROOT / "data").glob("*.csv")):
        rows = list(csv.reader(open(f)))
        cols = ", ".join(f"{c} {'INTEGER' if c in ('week', 'visits', 'spend') else 'TEXT'}" for c in rows[0])
        con.execute(f"DROP TABLE IF EXISTS {f.stem}")
        con.execute(f"CREATE TABLE {f.stem} ({cols})")
        con.executemany(f"INSERT INTO {f.stem} VALUES ({','.join('?' * len(rows[0]))})",
                        [[v or None for v in r] for r in rows[1:]])
    con.commit()
    return con


def query(con, name):
    cur = con.execute((ROOT / "sql" / name).read_text())
    return [c[0] for c in cur.description], cur.fetchall()


if __name__ == "__main__":
    con = load(ROOT / "output" / "admissions.db")
    (ROOT / "output" / "sql_results").mkdir(exist_ok=True)
    for f in sorted((ROOT / "sql").glob("*.sql")):
        head, rows = query(con, f.name)
        with open(ROOT / "output" / "sql_results" / f"{f.stem}.csv", "w", newline="") as out:
            csv.writer(out).writerows([head] + rows)
        print(f"\n{f.name}\n" + " | ".join(head))
        for r in rows:
            print(" | ".join(map(str, r)))
