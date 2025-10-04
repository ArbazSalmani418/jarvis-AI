import sqlite3
import os
import json
import csv
import sys

DB_PATH = os.path.join(os.path.dirname(__file__), "auth.db")


def fetch_users():
    if not os.path.exists(DB_PATH):
        print("No auth.db found. Start the auth server once to initialize the database.")
        return []
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("SELECT id, email, created_at FROM users ORDER BY id ASC")
        return [dict(row) for row in cur.fetchall()]


def main():
    users = fetch_users()
    if not users:
        print("No users found.")
        return

    # Pretty print table-like output
    print(f"Found {len(users)} user(s):")
    print("id\temail\tcreated_at")
    for u in users:
        print(f"{u['id']}\t{u['email']}\t{u['created_at']}")

    # Optional export
    if len(sys.argv) >= 2:
        out = sys.argv[1]
        if out.lower().endswith('.json'):
            with open(out, 'w', encoding='utf-8') as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
            print(f"Exported to {out}")
        elif out.lower().endswith('.csv'):
            with open(out, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=["id", "email", "created_at"])
                writer.writeheader()
                writer.writerows(users)
            print(f"Exported to {out}")
        else:
            print("Unknown export format. Use .json or .csv")


if __name__ == "__main__":
    main()


