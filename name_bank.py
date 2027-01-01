"""Local, editable autocomplete names shared across photo projects."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import unicodedata


def clean_name(name):
    return unicodedata.normalize("NFC", " ".join(name.split()))


class NameBank:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def _connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=0.5)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS names "
                "(key TEXT PRIMARY KEY, label TEXT NOT NULL, active INTEGER NOT NULL)"
            )
            yield db

    def names(self):
        if not self.path.exists():
            return []
        with self._connect() as db:
            return [label for (label,) in db.execute(
                "SELECT label FROM names WHERE active = 1 ORDER BY key"
            )]

    def suggest(self, text):
        prefix = clean_name(text).casefold()
        if not prefix:
            return []
        return [name for name in self.names()
                if name.casefold().startswith(prefix) and name.casefold() != prefix][:6]

    def remember(self, names):
        labels = [label for name in names if (label := clean_name(name))]
        if labels:
            with self._connect() as db:
                db.executemany("INSERT OR IGNORE INTO names VALUES (?, ?, 1)",
                               ((name.casefold(), name) for name in labels))

    def update(self, label, previous=None):
        label = clean_name(label)
        if not label:
            raise ValueError("Enter a name.")
        with self._connect() as db:
            if previous and previous.casefold() != label.casefold():
                db.execute("UPDATE names SET active = 0 WHERE key = ?", (previous.casefold(),))
            db.execute("INSERT OR REPLACE INTO names VALUES (?, ?, 1)", (label.casefold(), label))
        return label

    def remove(self, label):
        with self._connect() as db:
            # Remember the removal so saving an older photo won't bring the typo back.
            db.execute("UPDATE names SET active = 0 WHERE key = ?", (label.casefold(),))
