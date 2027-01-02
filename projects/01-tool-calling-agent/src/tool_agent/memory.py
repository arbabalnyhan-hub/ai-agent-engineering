"""Local SQLite-backed memory store for explicitly requested user memories."""
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


class MemoryStore:
    """Store and retrieve user-approved memories in a local SQLite database."""

    def __init__(self, database_path: str | Path | None = None) -> None:
        if database_path is None:
            configured = os.getenv("TOOL_AGENT_MEMORY_DB")
            database_path = (
                Path(configured)
                if configured
                else Path(__file__).resolve().parents[2] / ".data" / "memories.sqlite3"
            )
        self.database_path = Path(database_path).expanduser().resolve()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        """Open a connection and always close it after the transaction."""
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                    tags TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_memories_updated_at "
                "ON memories(updated_at)"
            )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "content": row["content"],
            "tags": json.loads(row["tags"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def remember(self, content: str, tags: list[str] | None = None) -> dict[str, Any]:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content must be a non-empty string.")
        clean_tags = [] if tags is None else tags
        if not isinstance(clean_tags, list) or any(
            not isinstance(tag, str) or not tag.strip() for tag in clean_tags
        ):
            raise ValueError("Tags must be a list of non-empty strings.")

        normalized_content = content.strip()
        now = self._now()
        with self._connection() as connection:
            # Serialize the lookup-and-write operation so concurrent calls from
            # this local SQLite database cannot create the same memory twice.
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT * FROM memories WHERE content = ? COLLATE NOCASE "
                "ORDER BY id ASC LIMIT 1",
                (normalized_content,),
            ).fetchone()

            if existing is not None:
                existing_tags = json.loads(existing["tags"])
                merged_tags = list(existing_tags)
                seen_tags = {tag.casefold() for tag in merged_tags}
                for tag in clean_tags:
                    tag = tag.strip()
                    if tag.casefold() not in seen_tags:
                        merged_tags.append(tag)
                        seen_tags.add(tag.casefold())

                if merged_tags != existing_tags:
                    connection.execute(
                        "UPDATE memories SET tags = ?, updated_at = ? WHERE id = ?",
                        (json.dumps(merged_tags), now, existing["id"]),
                    )
                row = connection.execute(
                    "SELECT * FROM memories WHERE id = ?", (existing["id"],)
                ).fetchone()
            else:
                cursor = connection.execute(
                    "INSERT INTO memories(content, tags, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?)",
                    (normalized_content, json.dumps(clean_tags), now, now),
                )
                row = connection.execute(
                    "SELECT * FROM memories WHERE id = ?", (cursor.lastrowid,)
                ).fetchone()
        return self._row_to_dict(row)

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query must be a non-empty string.")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError("Search limit must be an integer between 1 and 20.")
        pattern = f"%{query.strip()}%"
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM memories
                WHERE content LIKE ? COLLATE NOCASE OR tags LIKE ? COLLATE NOCASE
                ORDER BY updated_at DESC, id DESC
                LIMIT ?
                """,
                (pattern, pattern, limit),
            ).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def update(self, memory_id: int, content: str) -> dict[str, Any]:
        if isinstance(memory_id, bool) or not isinstance(memory_id, int) or memory_id < 1:
            raise ValueError("Memory ID must be a positive integer.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Updated memory content must be a non-empty string.")
        with self._connection() as connection:
            cursor = connection.execute(
                "UPDATE memories SET content = ?, updated_at = ? WHERE id = ?",
                (content.strip(), self._now(), memory_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"Memory ID {memory_id} was not found.")
            row = connection.execute(
                "SELECT * FROM memories WHERE id = ?", (memory_id,)
            ).fetchone()
        return self._row_to_dict(row)

    def forget(self, memory_id: int) -> bool:
        if isinstance(memory_id, bool) or not isinstance(memory_id, int) or memory_id < 1:
            raise ValueError("Memory ID must be a positive integer.")
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM memories WHERE id = ?", (memory_id,)
            )
            deleted = cursor.rowcount == 1
        return deleted

    def backup(self, destination: str | Path) -> Path:
        """Create a consistent SQLite backup at destination."""
        target = Path(destination).expanduser().resolve()
        if target == self.database_path:
            raise ValueError("Backup destination must differ from the live database.")
        target.parent.mkdir(parents=True, exist_ok=True)

        source_uri = f"file:{self.database_path.as_posix()}?mode=ro"
        source = sqlite3.connect(source_uri, uri=True, timeout=10)
        backup_connection = sqlite3.connect(target, timeout=10)
        try:
            source.backup(backup_connection)
            result = backup_connection.execute("PRAGMA integrity_check").fetchone()
            if result is None or result[0] != "ok":
                raise sqlite3.DatabaseError("Created backup failed SQLite integrity_check.")
        except Exception:
            backup_connection.close()
            source.close()
            if target.exists():
                target.unlink()
            raise
        else:
            backup_connection.close()
            source.close()
        return target

    def restore(self, backup_path: str | Path) -> Path:
        """Validate a backup and atomically replace the live database."""
        source_path = Path(backup_path).expanduser().resolve()
        if source_path == self.database_path:
            raise ValueError("Restore source must differ from the live database.")
        if not source_path.is_file():
            raise FileNotFoundError(f"Backup file was not found: {source_path}")

        staging_path = self.database_path.with_name(
            f".{self.database_path.name}.restore-staging"
        )
        if staging_path.exists():
            staging_path.unlink()

        source = sqlite3.connect(f"file:{source_path.as_posix()}?mode=ro", uri=True)
        staging = sqlite3.connect(staging_path)
        try:
            integrity = source.execute("PRAGMA integrity_check").fetchone()
            if integrity is None or integrity[0] != "ok":
                raise sqlite3.DatabaseError("Backup failed SQLite integrity_check.")
            columns = {
                row[1] for row in source.execute("PRAGMA table_info(memories)").fetchall()
            }
            required = {"id", "content", "tags", "created_at", "updated_at"}
            if not required.issubset(columns):
                raise sqlite3.DatabaseError("Backup does not contain a compatible memories table.")
            source.backup(staging)
            staged_integrity = staging.execute("PRAGMA integrity_check").fetchone()
            if staged_integrity is None or staged_integrity[0] != "ok":
                raise sqlite3.DatabaseError("Restored staging database failed integrity_check.")
        except Exception:
            source.close()
            staging.close()
            if staging_path.exists():
                staging_path.unlink()
            raise
        else:
            source.close()
            staging.close()

        os.replace(staging_path, self.database_path)
        return self.database_path
