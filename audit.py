"""Try a SQL audit without installing a database server."""
import sqlite3

from desk import handbook


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.execute("""CREATE TABLE policy (
            id TEXT PRIMARY KEY, current INTEGER CHECK(current IN (0,1)),
            title TEXT NOT NULL, body TEXT NOT NULL
        )""")
        db.executemany("INSERT INTO policy VALUES (:id,:current,:title,:text)", handbook())
        for row in db.execute("SELECT current, count(*) FROM policy GROUP BY current"):
            print("current =", row[0], "records =", row[1])
        for row in db.execute("SELECT id, body FROM policy WHERE current=0"):
            print("Exclude", *row)
    finally:
        db.close()


if __name__ == "__main__":
    main()
