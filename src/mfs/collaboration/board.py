"""SQLite message board extracted from the S014 controller.

The controller supplies trusted role names and elapsed time. Each directory
belongs to one round. The database is local to that controller.
"""

from __future__ import annotations

from collections import deque
from contextlib import closing, contextmanager
from hashlib import sha256
import math
import os
from pathlib import Path
import re
import sqlite3
import threading
import time
from uuid import uuid4

from . import access as c


_SETUP = object()
SNAPSHOT_BYTES = 64 * 1024
_SAFETY = ("deadline", "incident", "alert")
_IMPORTANT = (*_SAFETY, "failure", "invalidated", "veto")


def _seconds(value):
    if not math.isfinite(value) or value < 0:
        raise ValueError("use finite nonnegative seconds")
    return value


_queues = {}
_queue_lock = threading.Lock()


@contextmanager
def _connection(path, timeout=2, *, read_only=False):
    """Queue local writers FIFO. Readers use SQLite's own read transaction."""
    deadline = time.monotonic() + timeout
    ticket = None
    if not read_only:
        ticket = threading.Event()
        with _queue_lock:
            queue = _queues.setdefault(path, deque())
            queue.append(ticket)
            if len(queue) == 1:
                ticket.set()
    try:
        if ticket is not None and not ticket.wait(max(0, deadline - time.monotonic())):
            raise sqlite3.OperationalError("board transaction wait expired")
        for suffix in ("", "-journal", "-wal", "-shm"):
            file = path.with_name(path.name + suffix)
            if file.is_symlink() or file.resolve() != file:
                raise ValueError("unexpected link in board")
            try:
                if file.stat().st_nlink != 1:
                    raise ValueError("unexpected hard link in board")
            except FileNotFoundError:
                pass
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise sqlite3.OperationalError("board transaction wait expired")
        target = path.as_uri() + "?mode=ro" if read_only else path
        options = {"uri": True} if read_only else {}
        with closing(sqlite3.connect(target, timeout=remaining, **options)) as db:
            yield db
    finally:
        # Keep our place through commit or rollback. Never retry a transaction.
        if ticket is not None:
            with _queue_lock:
                queue.remove(ticket)
                if queue:
                    queue[0].set()
                else:
                    del _queues[path]


class Board:
    """The controller binds every operation to a role in this round.

    Each method uses a fresh SQLite connection. Never hold a transaction while
    sleeping, running a model or executing an experiment.
    """

    def __init__(self, path, *, isolated=True, profile=c.ACCESS_PROFILE):
        self.roles, self.researchers = c.roles(profile), c.researchers(profile)
        self.groups = c.teams(profile)
        self.full_access = c.access_profile(profile)
        directory = Path(os.path.abspath(path))
        if directory.resolve() != directory:
            raise ValueError("use a real board directory")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = directory / "board.sqlite3"
        # WAL lets each reader keep a consistent snapshot during short writes.
        with _connection(self.path, 5) as db:
            if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                raise RuntimeError("collaboration board WAL unavailable")
        with self._transaction() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    seq INTEGER PRIMARY KEY, id TEXT UNIQUE, author TEXT,
                    recipient TEXT, kind TEXT, time_ns INTEGER, text TEXT,
                    reply_to TEXT, digest TEXT, snapshot TEXT
                )""")
            db.execute("""
                CREATE TABLE IF NOT EXISTS receipts (
                    id TEXT, author TEXT, time_ns INTEGER, PRIMARY KEY(id, author)
                )""")
            db.execute("""
                CREATE TABLE IF NOT EXISTS activity (
                    author TEXT PRIMARY KEY, time_ns INTEGER
                )""")
            db.execute("""
                CREATE TABLE IF NOT EXISTS openings (
                    author TEXT PRIMARY KEY, message TEXT UNIQUE
                )""")
            db.execute("""
                CREATE TABLE IF NOT EXISTS collaboration (
                    id INTEGER PRIMARY KEY CHECK(id=1), message TEXT UNIQUE,
                    merged_at INTEGER
                )""")
            if isolated:
                # Persist the guard across supervisor restarts and other readers.
                db.executemany("INSERT OR IGNORE INTO openings(author) VALUES (?)",
                               [(author,) for author in self.researchers])

    def _member(self, author):
        if author not in (*self.roles, "controller"):
            raise ValueError("unknown board member")

    @contextmanager
    def _transaction(self, author=_SETUP, *, safety=False, timeout=None):
        if timeout is None:
            timeout = 5
        with _connection(self.path, timeout) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            if author is not _SETUP:
                self._member(author)
                if author == "data" and not safety and not self._interpretation(db):
                    raise PermissionError("record the independent interpretation first")
                db.execute("INSERT OR REPLACE INTO activity VALUES (?, ?)",
                           (author, time.time_ns()))
            yield db

    @contextmanager
    def _read_transaction(self, author=_SETUP, *, safety=False):
        touch = False
        with _connection(self.path, read_only=True) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            if author is not _SETUP:
                self._member(author)
                if author == "data" and not safety and not self._interpretation(db):
                    raise PermissionError("record the independent interpretation first")
                prior = db.execute("SELECT time_ns FROM activity WHERE author=?", (author,)).fetchone()
                touch = prior is None or time.time_ns() - prior["time_ns"] >= 15_000_000_000
            yield db
        # Activity is advisory, with a five-minute stale threshold. A busy
        # writer must never prevent an otherwise valid read from returning.
        if touch:
            try:
                with self._transaction(author, safety=safety, timeout=.05):
                    pass
            except sqlite3.OperationalError:
                pass

    @staticmethod
    def _interpretation(db):
        return db.execute(
            "SELECT id, text FROM messages WHERE kind IN ('interpretation', 'interpretation_update') "
            "ORDER BY seq DESC LIMIT 1"
        ).fetchone()

    @classmethod
    def _locked(cls, db, author):
        if author == "data":
            return not cls._interpretation(db)
        return bool(db.execute("SELECT 1 FROM openings WHERE author=? AND message IS NULL",
                               (author,)).fetchone())

    def locked(self, author):
        self._member(author)
        with self._read_transaction() as db:
            return self._locked(db, author)

    def opening(self, author, text):
        """Only the isolated supervisor records a thread's own initial hypothesis."""
        with self._transaction(author) as db:
            if author not in self.researchers or not self._locked(db, author):
                raise ValueError("unexpected opening")
            mid = self._insert(db, author, text, None, "hypothesis")
            db.execute("INSERT OR REPLACE INTO openings(author,message) VALUES (?,?)", (author, mid))
            return mid

    def openings(self):
        with self._read_transaction() as db:
            return dict(db.execute("SELECT author, message FROM openings WHERE message IS NOT NULL"))

    def _merged(self, db):
        return db.execute(
            "SELECT 1 FROM collaboration WHERE id=1").fetchone() is not None

    def merged(self):
        with _connection(self.path, read_only=True) as db:
            return self._merged(db)

    def merge_if_due(self, elapsed_seconds):
        """Apply the controller clock check. Retries reuse the committed notice."""
        if _seconds(elapsed_seconds) >= c.MERGE_SECONDS:
            return self.merge()
        return None

    def merge(self):
        """Controller only. One transaction opens history and announces the transition."""
        with self._transaction(timeout=.2) as db:
            prior = db.execute("SELECT message FROM collaboration WHERE id=1").fetchone()
            if prior:
                return prior["message"]
            count, review = (("both", "A to B and B to A") if self.groups == c.S13_TEAMS else
                             ("all three", "A to B, B to C and C to A"))
            message = self._insert(
                db, "controller",
                f"T+20: {count} teams now share research. Read board from after=0 "
                "for earlier public discussions and check global standings. Private "
                f"messages retain their recipients. Reds prioritize {review}.",
                None, "alert")
            db.execute("INSERT INTO collaboration VALUES (1, ?, ?)", (message, time.time_ns()))
            return message

    def _visibility(self, db, author, *, merged=None):
        """Apply the same compartment rule to page reads, direct IDs and alerts."""
        if merged is None:
            merged = self._merged(db)
        if merged or author == "controller":
            return "", {}
        group = c.team_for(author)
        allowed = [r for r in self.roles if c.team_for(r) == group or r in c.SHARED_ROLES]
        allowed.append("controller")
        names = {f"member{i}": role for i, role in enumerate(allowed)}
        clause = "m.author IN (" + ",".join(":" + key for key in names) + ")"
        if group is None:
            # Shared roles can receive operational requests, but never their
            # research payload. The original remains a private message.
            clause += " OR (m.recipient=:me AND m.kind IN ('incident','request','reply'))"
        return " AND (" + clause + ")", names

    @staticmethod
    def _operational_projection(author, row, merged):
        return (not merged and author in c.SHARED_ROLES
                and c.team_for(row["author"]) is not None)

    def _project(self, author, row, merged):
        result = dict(row)
        if self._operational_projection(author, row, merged) and "text" in result:
            result["text"] = ("Operational contact from " + row["author"] +
                              ". Check engineering status. Private research details open at T+20.")
            result["digest"] = None
        return result

    def _route(self, db, author, to, kind, snapshot):
        if self._merged(db) or author == "controller":
            return
        group, destination = c.team_for(author), c.team_for(to)
        if group is not None:
            if to is not None and destination != group:
                if to not in c.SHARED_ROLES or kind not in ("incident", "request", "reply") or snapshot is not None:
                    raise PermissionError("team collaboration opens at T+20")
        elif kind not in ("incident", "request", "reply", "deadline", "alert"):
            raise PermissionError("shared roles handle operational matters until T+20")

    def _visible(self, db, author, message_id):
        clause, params = self._visibility(db, author)
        row = db.execute("""
            SELECT * FROM messages m WHERE id=:id
              AND (recipient IS NULL OR author=:me OR recipient=:me)
            """ + clause, {"id": message_id, "me": author, **params}).fetchone()
        if self._locked(db, author) and (row is None or row["author"] != "controller"
                                        or (row["kind"] not in _SAFETY and not
                                            (self.full_access and row["kind"] == "completion" and row["recipient"] == author))):
            raise PermissionError("independent opening required")
        if row is None:
            raise LookupError("unknown message")
        return row

    def check_visible(self, author, message_id):
        """Validate a direct reference without exposing a private message body."""
        with self._read_transaction(author) as db:
            self._visible(db, author, message_id)

    @staticmethod
    def _insert(db, author, text, to, kind, reply_to=None, snapshot=None):
        if not isinstance(text, str) or not text.strip() or len(text) > 4096:
            raise ValueError("supply a brief nonempty message up to 4096 characters")
        digest = None
        if snapshot is not None:
            if not isinstance(snapshot, str) or len(snapshot.encode()) > SNAPSHOT_BYTES:
                raise ValueError("attach up to 64 KiB of UTF-8 text")
            digest = sha256(snapshot.encode()).hexdigest()
        mid = uuid4().hex
        db.execute("""
            INSERT INTO messages
                (id, author, recipient, kind, time_ns, text, reply_to, digest, snapshot)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (mid, author, to, kind, time.time_ns(), text, reply_to, digest, snapshot))
        return mid

    def interpret(self, text):
        """Keep the independent record and append corrections on mapping retries."""
        with self._transaction("data", safety=True) as db:
            prior = self._interpretation(db)
            if prior and prior["text"] == text:
                return prior["id"]
            if prior:
                return self._insert(db, "data", text, None, "interpretation_update", prior["id"])
            return self._insert(db, "data", text, None, "interpretation")

    def post(self, author, text, *, to=None, kind="activity", snapshot=None):
        if to is not None:
            self._member(to)
            if to == author:
                raise ValueError("address a peer")
        if (kind in ("interpretation", "interpretation_update", "hypothesis")
                or not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", kind)):
            raise ValueError("invalid or reserved message kind")
        announcement = author == "controller" and snapshot is None and (
            (kind == "veto" and to is None) or kind == "completion")
        with self._transaction(author, timeout=.05 if announcement else None) as db:
            self._route(db, author, to, kind, snapshot)
            if announcement:
                # The controller may restart after this commit but before
                # recording the notice ID. Keep the original and its receipts.
                prior = db.execute("""
                    SELECT id FROM messages WHERE author='controller' AND kind=?
                    AND recipient IS ? AND snapshot IS NULL AND text=? LIMIT 1
                """, (kind, to, text)).fetchone()
                if prior:
                    return prior["id"]
            return self._insert(db, author, text, to, kind, snapshot=snapshot)

    def reply(self, author, message_id, text, *, snapshot=None):
        """Replies go only to the original author, even for public posts."""
        with self._transaction(author) as db:
            original = self._visible(db, author, message_id)
            if original["author"] == author:
                raise ValueError("reply to a peer")
            self._route(db, author, original["author"], "reply", snapshot)
            return self._insert(db, author, text, original["author"], "reply",
                                message_id, snapshot)

    def ack(self, author, message_id):
        """Return the time of this recipient's first explicit acknowledgement."""
        with self._transaction(author, safety=True) as db:
            message = self._visible(db, author, message_id)
            if message["author"] == author:
                raise ValueError("senders cannot acknowledge their own messages")
            db.execute("INSERT OR IGNORE INTO receipts VALUES (?, ?, ?)",
                       (message_id, author, time.time_ns()))
            return db.execute("SELECT time_ns FROM receipts WHERE id=? AND author=?",
                              (message_id, author)).fetchone()[0]

    def read(self, author, *, pending=False, important=False, after=0, before=0, newest=False, limit=-1):
        """Visible metadata and short text only. Fetch versioned evidence separately."""
        query = """
            SELECT seq, id, author, recipient AS 'to', kind, time_ns, text,
                   reply_to, digest, 1 AS version
            FROM messages m
            WHERE (recipient IS NULL OR author=:me OR recipient=:me) AND seq>:after
        """
        if before:
            query += " AND seq<:before"
        if pending:
            query += """ AND author<>:me AND NOT EXISTS (
                SELECT 1 FROM receipts WHERE id=m.id AND author=:me)"""
        if important:
            important_kinds = (*_IMPORTANT, "proposal")
            query += f" AND (recipient=:me OR kind IN {important_kinds})"
        with self._read_transaction(author, safety=True) as db:
            locked = self._locked(db, author)
            merged = self._merged(db)
            if locked:
                query += f" AND author='controller' AND (kind IN {_SAFETY}" + (
                    " OR (kind='completion' AND recipient=:me)" if self.full_access else "") + ")"
            clause, params = self._visibility(db, author, merged=merged)
            order = " DESC" if newest else " ASC"
            rows = db.execute(query + clause + " ORDER BY seq" + order + " LIMIT :max",
                              {"me": author, "after": after, "before": before, "max": limit, **params})
            result = []
            for row in rows:
                acks = dict(db.execute("SELECT author, time_ns FROM receipts WHERE id=?",
                                       (row["id"],)))
                if locked:
                    acks = {author: acks[author]} if author in acks else {}
                elif not merged and author != "controller":
                    acks = {r: stamp for r, stamp in acks.items()
                            if c.team_for(r) == c.team_for(author) or r in c.SHARED_ROLES
                            or row["to"] is not None and r in (row["author"], row["to"])}
                acknowledged = bool(acks) if author == row["author"] else author in acks
                result.append(dict(self._project(author, row, merged), acknowledgements=acks,
                                   status="acknowledged" if acknowledged else "pending"))
            if locked and author == "data" and not result:
                raise PermissionError("record the independent interpretation first")
            return result

    def get(self, author, message_id):
        with self._read_transaction(author) as db:
            row = self._visible(db, author, message_id)
            snapshot = row["snapshot"]
            if snapshot is None or self._operational_projection(author, row, self._merged(db)):
                raise LookupError("no snapshot")
            if sha256(snapshot.encode()).hexdigest() != row["digest"]:
                raise ValueError("snapshot digest mismatch")
            return snapshot

    def wait(self, author, seconds=30):
        """Wait between experiments. An unacknowledged alert survives a restart."""
        deadline = time.monotonic() + _seconds(seconds)
        while True:
            batch = self.read(author, pending=True, important=True, limit=10)
            remaining = deadline - time.monotonic()
            if batch or remaining <= 0:
                return batch
            time.sleep(min(0.25, remaining))

    def _alert_rows(self, author, fields, kinds=None, *, timeout=2):
        self._member(author)
        filter_sql = " AND kind IN (" + ",".join(f":kind{i}" for i in range(len(kinds))) + ")" if kinds else ""
        important_kinds = (*_IMPORTANT, "proposal")
        route = f"(recipient=:me OR (recipient IS NULL AND kind IN {important_kinds}))"
        with _connection(self.path, timeout, read_only=True) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            merged = self._merged(db)
            clause, params = self._visibility(db, author, merged=merged)
            rows = db.execute(f"""
                SELECT {fields} FROM messages m WHERE author<>:me AND
                (:locked=0 OR (author='controller' AND (kind IN {_SAFETY}
                    {"OR (kind='completion' AND recipient=:me)" if self.full_access else ""}))) AND
                ({route})
                AND NOT EXISTS (SELECT 1 FROM receipts WHERE id=m.id AND author=:me)
                {clause} {filter_sql} ORDER BY seq""", {"me": author, "locked": self._locked(db, author),
                    **params, **{f"kind{i}": value for i, value in enumerate(kinds or ())}}).fetchall()
            return [self._project(author, row, merged) for row in rows] if fields != "id" else rows

    def alerts(self, author, *, kinds=None):
        """Read pending alert IDs without refreshing a sleeping role's activity."""
        return tuple(row["id"] for row in self._alert_rows(author, "id", kinds))

    def pending_alerts(self, author):
        """Optional reply notifications use a short, read-only board transaction."""
        fields = "seq, id, author, recipient AS 'to', kind, time_ns, text, reply_to, digest, 1 AS version"
        return [dict(row) for row in self._alert_rows(author, fields, timeout=.1)]

    def stale(self, author, seconds=300):
        """Last contact in epoch ns for overdue roles. None means never seen."""
        cutoff = time.time_ns() - _seconds(seconds) * 1e9
        with self._read_transaction(author) as db:
            if self._locked(db, author):
                raise PermissionError("independent opening required")
            seen = dict(db.execute("SELECT author, time_ns FROM activity"))
            roles = self.roles if self._merged(db) else tuple(
                r for r in self.roles if c.team_for(r) == c.team_for(author) or r in c.SHARED_ROLES)
            return {role: seen.get(role) for role in roles
                    if role != author and (role not in seen or seen[role] < cutoff)}
