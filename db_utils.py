import sqlite3
import os

UPLOAD_DIR = "uploads"


def _get_db_path(db_id):
    for f in os.listdir(UPLOAD_DIR):
        if f.startswith(db_id):
            return os.path.join(UPLOAD_DIR, f)
    return None


def get_db_path(db_id):
    return _get_db_path(db_id)


def list_databases():
    dbs = []
    if not os.path.isdir(UPLOAD_DIR):
        return dbs
    for f in os.listdir(UPLOAD_DIR):
        if f.endswith(('.db', '.sqlite', '.sqlite3')):
            parts = f.split('_', 1)
            if len(parts) == 2:
                dbs.append({"id": parts[0], "file": parts[1]})
    return dbs


def _display_name(db_path):
    name = os.path.basename(db_path)
    parts = name.split("_", 1)
    return parts[1] if len(parts) == 2 else name


def get_tables(db_id):
    db_path = _get_db_path(db_id)
    if not db_path:
        return None, None
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tables, _display_name(db_path)


def get_table_info(db_id, table_name):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info([{}])".format(table_name))
    cols = cursor.fetchall()
    pk_cols = [col[1] for col in cols if col[5] > 0]
    pk = pk_cols[0] if pk_cols else "rowid"
    conn.close()
    return cols, pk


def get_row_count(db_id, table_name, search=None):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    if search:
        cols, _ = get_table_info(db_id, table_name)
        all_cols = [c[1] for c in cols]
        clauses = ["CAST([{}] AS TEXT) LIKE ?".format(c) for c in all_cols]
        query = "SELECT COUNT(*) FROM [{}] WHERE {}".format(table_name, " OR ".join(clauses))
        cursor.execute(query, ["%{}%".format(search)] * len(all_cols))
    else:
        cursor.execute("SELECT COUNT(*) FROM [{}]".format(table_name))
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_rows(db_id, table_name, page=1, per_page=100, search=None, sort_col=None, sort_dir="asc"):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cols, pk = get_table_info(db_id, table_name)
    offset = (page - 1) * per_page
    params = []
    where_clause = ""
    if search:
        all_cols = [c[1] for c in cols]
        clauses = ["CAST([{}] AS TEXT) LIKE ?".format(c) for c in all_cols]
        where_clause = " WHERE " + " OR ".join(clauses)
        params = ["%{}%".format(search)] * len(all_cols)
    order_clause = ""
    if sort_col:
        dir_sql = "ASC" if sort_dir.lower() == "asc" else "DESC"
        order_clause = " ORDER BY [{}] {}".format(sort_col, dir_sql)
    query = "SELECT * FROM [{}]{}{} LIMIT ? OFFSET ?".format(table_name, where_clause, order_clause)
    params.extend([per_page, offset])
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows, cols, pk


def get_row(db_id, table_name, pk_col, pk_val):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM [{}] WHERE [{}] = ?".format(table_name, pk_col), [pk_val])
    row = cursor.fetchone()
    conn.close()
    return row


def update_row(db_id, table_name, pk_col, pk_val, data):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    set_clause = ", ".join("[{}] = ?".format(k) for k in data.keys())
    values = list(data.values())
    values.append(pk_val)
    cursor.execute("UPDATE [{}] SET {} WHERE [{}] = ?".format(table_name, set_clause, pk_col), values)
    conn.commit()
    conn.close()


def delete_database(db_id):
    db_path = _get_db_path(db_id)
    if db_path:
        os.remove(db_path)
        return True
    return False


def delete_row(db_id, table_name, pk_col, pk_val):
    db_path = _get_db_path(db_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM [{}] WHERE [{}] = ?".format(table_name, pk_col), [pk_val])
    conn.commit()
    conn.close()
