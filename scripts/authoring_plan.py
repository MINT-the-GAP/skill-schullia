"""Check public evidence recorded before drafting a new SchulLia task."""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .search_knowledge import open_index
    from .template_inventory import ROOT, stored_path
else:
    from search_knowledge import open_index
    from template_inventory import ROOT, stored_path


RESPONSE_TEMPLATES = {
    'drawing': 'ghrepo:mint-the-gap/lia-coordinate',
    'reasoning': 'ghrepo:mint-the-gap/lia-llm',
    'ocr-work': 'ghrepo:mint-the-gap/lia-canvas-ocr',
}
RESPONSES = RESPONSE_TEMPLATES.keys() | {'choice', 'other'}


def required_text(value):
    return isinstance(value, str) and bool(value.strip())


def check_evidence(db, corpus, item, catalog, *, template):
    if not isinstance(item, dict):
        raise ValueError('Quellenbelege müssen Objekte sein.')
    for field in ('source_id', 'path', 'revision', 'quote'):
        if not required_text(item.get(field)):
            raise ValueError(f'Quellenbeleg ohne {field}.')
    line = item.get('line')
    if type(line) is not int or line < 1:
        raise ValueError('Quellenbeleg benötigt eine gültige Originalzeile.')
    key = item['source_id'], item['path'], item['revision']
    document = db.execute(
        'SELECT document_id, local_relpath, encoding, usage_context, content_sha256 FROM documents '
        'WHERE source_id=? AND path=? AND revision_sha=?', key,
    ).fetchone()
    if document is None or not document['encoding']:
        raise ValueError(f'{item["path"]}: Revision fehlt als lesbarer Korpusbeleg.')
    task_id = None
    if template:
        review = catalog.get(item['source_id'])
        if item['path'] != 'README.md' or review is None or review['reviewed_revision'] != item['revision']:
            raise ValueError(f'{item["source_id"]}: aktuelle geprüfte Template-README erforderlich.')
        if not (ROOT / 'references' / review['reference']).is_file():
            raise ValueError(f'{item["source_id"]}: Detailreferenz fehlt.')
        if review['readme_sha256'] != document['content_sha256']:
            raise ValueError(f'{item["source_id"]}: README-Hash weicht vom geprüften Stand ab.')
    else:
        if item['source_id'] in catalog or re.search(
            r'(?i)(?:^|/)(?:readme|test|dummy|fixture|demo|import|docs)', item['path'],
        ):
            raise ValueError(f'{item["path"]}: Aufgabe aus der Sammlung statt Template-Dokumentation belegen.')
        task = db.execute(
            "SELECT task_id FROM tasks WHERE document_id=? AND usage_context='task-content' "
            'AND ? BETWEEN start_line AND end_line ORDER BY start_line DESC LIMIT 1',
            (document['document_id'], line),
        ).fetchone()
        if document['usage_context'] != 'task-content' or task is None:
            raise ValueError(f'{item["path"]}:{line}: Beleg muss in einer indexierten Originalaufgabe liegen.')
        task_id = task['task_id']
    raw = stored_path(corpus, document['local_relpath']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != document['content_sha256']:
        raise ValueError(f'{item["path"]}: Originaldatei weicht vom indexierten Stand ab.')
    original = raw.decode(document['encoding']).splitlines()
    if line > len(original) or item['quote'].strip() not in original[line - 1]:
        raise ValueError(f'{item["path"]}:{line}: belegter Ausschnitt stimmt nicht mit dem Original überein.')
    return item['source_id'] if template else task_id


def load_plan(path: Path, corpus: Path = ROOT / 'corpus') -> list[dict]:
    plan = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(plan, dict):
        raise ValueError('Der Autorenplan muss ein JSON-Objekt sein.')
    originals, templates, parts = (plan.get(key) for key in ('originals', 'templates', 'parts'))
    if not isinstance(originals, list) or not isinstance(templates, list) or not isinstance(parts, list) or not parts:
        raise ValueError('Der Autorenplan benötigt originals, templates und mindestens einen Teil.')
    catalog = json.loads((ROOT / 'references/template-catalog.json').read_text(encoding='utf-8'))
    reviews = {item['source_id']: item for item in catalog['templates']}
    with closing(open_index(corpus)) as db:
        distinct_tasks = {check_evidence(db, corpus, item, reviews, template=False) for item in originals}
        sources = {check_evidence(db, corpus, item, reviews, template=True) for item in templates}
    if len(distinct_tasks) < 3:
        raise ValueError('Mindestens drei verschiedene indexierte Originalaufgaben belegen.')

    for index, part in enumerate(parts, 1):
        try:
            if not isinstance(part, dict) or not all(required_text(part.get(field)) for field in ('action', 'transfer')):
                raise ValueError('Lernhandlung und konkrete Übernahme aus dem Original angeben.')
            reference = part.get('original')
            if type(reference) is not int or not 1 <= reference <= len(originals):
                raise ValueError('Original über seine 1-basierte Position in originals zuordnen.')
            response = part.get('response')
            if not isinstance(response, str) or response not in RESPONSES:
                raise ValueError('Dokumentierte Antwortform angeben.')
            if response == 'choice' and not required_text(part.get('reason')):
                raise ValueError('Auswahlformat anhand der Lernhandlung begründen.')
            if 'manual_review' in part and (
                response not in RESPONSE_TEMPLATES or not required_text(part['manual_review'])
            ):
                raise ValueError('Manuellen Prüfweg und seinen Grund konkret angeben.')
            used = part.get('templates')
            if not isinstance(used, list) or not all(isinstance(item, str) and item in sources for item in used):
                raise ValueError('Jedes gewählte Template mit einer Original-README belegen.')
            provider = RESPONSE_TEMPLATES.get(response)
            if provider and provider not in used and 'manual_review' not in part:
                raise ValueError(f'Für {response} fehlt der README-Beleg zu {provider}.')
        except ValueError as exc:
            raise ValueError(f'Teil {index}: {exc}') from exc
    return parts
