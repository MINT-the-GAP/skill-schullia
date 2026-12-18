"""Read the pinned MathPath catalog as data. Never load a remote course."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'ghrepo:mint-the-gap/lia-mathpath'


def key(value: str) -> str:
    return ''.join(ch for ch in unicodedata.normalize('NFD', value.strip().lower())
                   if not unicodedata.combining(ch))


def parse_topics(text: str) -> set[str]:
    return {key(m[1]) for m in re.finditer(
        r'(?m)^[ \t]*\|[ \t]*([^|\n]+?)\s*\|[ \t]*https?://[^|\s]+[ \t]*\|[ \t]*$', text
    ) if key(m[1])}


def load_topics(root: Path = ROOT) -> tuple[set[str], str]:
    """Fail closed on unavailable, unreviewed or modified snapshots."""
    try:
        index = (root / 'corpus/index.sqlite').resolve(strict=True)
        catalog = json.loads((root / 'references/template-catalog.json').read_text('utf8'))
        revision = next(source['reviewed_revision'] for source in catalog['templates']
                        if source['source_id'] == SOURCE)
        # SQLite rejects UNC hosts as URI authorities. Keep them in the path.
        uri = index.as_uri()
        if index.as_posix().startswith('//'):
            uri = 'file://' + uri[len('file:'):]
        db = sqlite3.connect(uri + '?mode=ro', uri=True)
        try:
            row = db.execute("SELECT local_relpath, content_sha256 FROM documents "
                             "WHERE source_id=? AND revision_sha=? AND path='Explain.md'",
                             (SOURCE, revision)).fetchone()
        finally:
            db.close()
        if not row:
            raise ValueError('Explain.md fehlt am geprüften MathPath-Stand.')
        source = (root / 'corpus'/row[0]).resolve(strict=True)
        source.relative_to((root / 'corpus/sources').resolve())
        raw = source.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row[1]:
            raise ValueError('Prüfsumme von Explain.md stimmt nicht.')
        topics = parse_topics(raw.decode('utf-8-sig').replace('\r\n', '\n'))
        if not topics:
            raise ValueError('Keine verlinkten Themen in Explain.md erkannt.')
        return topics, revision
    except (OSError, sqlite3.Error, KeyError, StopIteration, TypeError) as exc:
        raise ValueError('Geprüfter Explain-Katalog nicht lesbar. Erst Korpus und Inventar prüfen.') from exc


NUMBER = r'\d+(?:[.,]\d+)?'
SCORE = re.compile(rf'(?:(?:points?|be|punkte?)\s*[:=]\s*)?{NUMBER}(?:\s*\|\s*{NUMBER})*(?:\s*=\s*BE)?', re.I)


def assessment(raw: str) -> tuple[bool, set[str]]:
    """Read plain, keyed and grouped @ADetails. Keep extra subject tags."""
    points = False
    tags = set()
    for chunk in raw.strip().strip('`').split(';'):
        chunk = chunk.strip()
        if SCORE.fullmatch(chunk):
            points = True
            continue
        chunk = re.sub(r'^tags?\s*[:=]\s*', '', chunk, flags=re.I)
        for tag in chunk.split(','):
            if not points and SCORE.fullmatch(tag.strip()):
                points = True
            elif key(tag):
                tags.add(key(tag))
    return points, tags


if __name__ == '__main__':
    entries, revision = load_topics()
    print('lia-mathpath/Explain.md @', revision)
    print(', '.join(sorted(entries)))
