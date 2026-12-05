"""Build a Reader-compatible SQLite index from original sample dialogue."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from manga_translator.mangat_rag import EmbeddingConnection


def build_index(destination, connection):
    destination = Path(destination).expanduser().resolve()
    if destination.exists():
        raise FileExistsError(f"Index already exists: {destination}")

    source = Path(__file__).with_name("vi-starter.json")
    examples = json.loads(source.read_text(encoding="utf-8"))
    vectors = connection.embed([f"Thoại: {text}" for _, _, _, text in examples])
    destination.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=".mangat-embedding-", dir=destination.parent) as temporary:
        staging = Path(temporary) / "starter.sqlite3"
        with closing(sqlite3.connect(staging)) as db:
            db.executescript("""
                CREATE TABLE dialogue_turns (
                    turn_id INTEGER PRIMARY KEY, text TEXT NOT NULL,
                    is_noise INTEGER NOT NULL, char_len INTEGER NOT NULL
                );
                CREATE TABLE vec_turn_map (
                    vec_rowid INTEGER PRIMARY KEY, turn_id INTEGER NOT NULL,
                    work_id TEXT NOT NULL, language TEXT NOT NULL,
                    pronoun_pair TEXT NOT NULL, tone TEXT NOT NULL
                );
                CREATE TABLE vec_turns_rowids (
                    rowid INTEGER PRIMARY KEY, chunk_id INTEGER NOT NULL, chunk_offset INTEGER NOT NULL
                );
                CREATE TABLE vec_turns_vector_chunks00 (vectors BLOB NOT NULL);
            """)
            db.execute("INSERT INTO vec_turns_vector_chunks00 VALUES (?)",
                       (vectors.astype("<f4", copy=False).tobytes(),))
            for index, (work, pronouns, tone, text) in enumerate(examples, start=1):
                db.execute("INSERT INTO dialogue_turns VALUES (?, ?, 0, ?)", (index, text, len(text)))
                db.execute("INSERT INTO vec_turn_map VALUES (?, ?, ?, 'vi', ?, ?)",
                           (index, index, work, pronouns, tone))
                db.execute("INSERT INTO vec_turns_rowids VALUES (?, 1, ?)", (index, index - 1))
            db.commit()
        os.link(staging, destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path for the generated SQLite index")
    options = parser.parse_args()
    connection = EmbeddingConnection.from_env(os.environ)
    if not connection.is_configured():
        parser.error("Configure a Qwen embedding connection before building the starter index.")
    try:
        build_index(options.output, connection)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Could not build the starter index ({type(error).__name__}).\n")
    print(f"Set MANGAT_RAG_DB to {options.output.expanduser().resolve()} before starting MangaT.")
