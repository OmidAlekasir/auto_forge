import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path


class TaskState:
    def __init__(self, db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY, project_name TEXT, project_dir TEXT,
                prompt TEXT, status TEXT, updated_at TEXT, metadata TEXT)""")

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def create(self, task_id, name, project_dir, prompt):
        with self._connect() as db:
            db.execute("INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?)",
                (task_id, name, str(project_dir), prompt, "running",
                 datetime.now(UTC).isoformat(), "{}"))

    def update(self, task_id, status, metadata=None):
        with self._connect() as db:
            db.execute("UPDATE tasks SET status=?, updated_at=?, metadata=? WHERE task_id=?",
                (status, datetime.now(UTC).isoformat(),
                 json.dumps(metadata or {}), task_id))

    def get(self, task_id):
        with self._connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if not row:
            return None
        keys = ["task_id", "project_name", "project_dir", "prompt", "status", "updated_at", "metadata"]
        item = dict(zip(keys, row))
        item["metadata"] = json.loads(item["metadata"])
        return item
