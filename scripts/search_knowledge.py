#!/usr/bin/env python3
"""Search and inspect the local SchulLia knowledge index."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

if __package__:
    from .authoring_macros import macro_aliases, macro_role
else:
    from authoring_macros import macro_aliases, macro_role


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_CORPUS = SKILL_DIR / "corpus"
VALID_TYPES = {"document", "task", "quiz", "macro", "operator"}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def parse_json(value: str | None, default: Any) -> Any:
    return json.loads(value) if value else default


def fts_query(value: str) -> str:
    tokens = re.findall(r"[^\W_]+", value, flags=re.UNICODE)
    return " AND ".join('"' + token.replace('"', '""') + '"' for token in tokens)


def open_index(corpus: Path) -> sqlite3.Connection:
    index = corpus / "index.sqlite"
    if not index.exists():
        raise FileNotFoundError(index)
    connection = sqlite3.connect(str(index))
    connection.execute("PRAGMA query_only = ON")
    connection.row_factory = sqlite3.Row
    return connection


def table_counts(connection: sqlite3.Connection) -> dict[str, int]:
    return {
        table: int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
        for table in ("sources", "documents", "tasks", "quizzes", "macros", "operators", "operator_occurrences")
    }


def command_status(args: argparse.Namespace) -> int:
    corpus = args.corpus.resolve()
    report = load_json(corpus / "sync-report.json", {})
    state = load_json(corpus / "state.json", {})
    result: dict[str, Any] = {
        "corpus": str(corpus),
        "index_exists": (corpus / "index.sqlite").exists(),
        "last_sync": report.get("finished_at"),
        "sync_warnings": report.get("warnings", []),
        "sync_failures": report.get("failures", []),
        "source_states": {},
        "counts": {},
    }
    for source_state in state.get("sources", {}).values():
        key = source_state.get("state", "unknown")
        result["source_states"][key] = result["source_states"].get(key, 0) + 1
    if result["index_exists"]:
        with open_index(corpus) as connection:
            result["counts"] = table_counts(connection)
            result["fts_available"] = connection.execute(
                "SELECT value FROM meta WHERE key='fts_available'"
            ).fetchone()[0] == "1"
            result["parser_version"] = connection.execute(
                "SELECT value FROM meta WHERE key='parser_version'"
            ).fetchone()[0]
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(f"Corpus: {result['corpus']}")
        print(f"Last sync: {result['last_sync'] or 'never'}")
        print("Sources: " + (", ".join(f"{key}={value}" for key, value in sorted(result["source_states"].items())) or "none"))
        print("Index: " + (", ".join(f"{key}={value}" for key, value in result["counts"].items()) or "missing"))
        if result["sync_failures"]:
            print(f"Warning: {len(result['sync_failures'])} source sync failure(s)")
            for failure in result["sync_failures"][:5]:
                print(f"  {failure.get('source_id')}: {failure.get('error')}")
        if result["sync_warnings"]:
            print(f"Notice: {len(result['sync_warnings'])} synchronization warning(s)")
            for warning in result["sync_warnings"][:5]:
                print(f"  {warning.get('source_id')}: {warning.get('warning')}")
    return 0 if result["index_exists"] else 3


def document_for_item(connection: sqlite3.Connection, item_type: str, item_id: str) -> sqlite3.Row | None:
    if item_type == "document":
        return connection.execute("SELECT * FROM documents WHERE document_id=?", (item_id,)).fetchone()
    table_and_key = {
        "task": ("tasks", "task_id"),
        "quiz": ("quizzes", "quiz_id"),
        "macro": ("macros", "macro_id"),
    }.get(item_type)
    if not table_and_key:
        return None
    table, key = table_and_key
    row = connection.execute(f"SELECT document_id FROM {table} WHERE {key}=?", (item_id,)).fetchone()
    if not row:
        return None
    return connection.execute("SELECT * FROM documents WHERE document_id=?", (row[0],)).fetchone()


def hydrate(connection: sqlite3.Connection, item_type: str, item_id: str) -> dict[str, Any] | None:
    if item_type == "document":
        row = connection.execute(
            "SELECT document_id,source_id,path,title,document_kind,usage_context,revision_sha,"
            "content_state,local_relpath,raw_url,web_url,header_json,headings_json,parse_warnings_json "
            "FROM documents WHERE document_id=?", (item_id,)
        ).fetchone()
        if not row:
            return None
        result = dict(row)
        result["header"] = parse_json(result.pop("header_json"), {})
        result["headings"] = parse_json(result.pop("headings_json"), [])
        result["parse_warnings"] = parse_json(result.pop("parse_warnings_json"), [])
        return result
    if item_type == "task":
        row = connection.execute("SELECT * FROM tasks WHERE task_id=?", (item_id,)).fetchone()
        if not row:
            return None
        result = dict(row)
        for key in ("operator_declared_json", "operator_detected_json", "operators_json", "quiz_types_json", "macros_json", "tags_json"):
            result[key.removesuffix("_json")] = parse_json(result.pop(key), [])
        # Macro-generated quizzes have no authored native answer marker.
        # Keep quiz_types unmodified and report only the calls written by the author.
        result["macro_roles"] = {name: macro_role(name) for name in result["macros"]}
        return result
    if item_type == "quiz":
        row = connection.execute("SELECT * FROM quizzes WHERE quiz_id=?", (item_id,)).fetchone()
        return dict(row) if row else None
    if item_type == "macro":
        row = connection.execute("SELECT * FROM macros WHERE macro_id=?", (item_id,)).fetchone()
        if not row:
            return None
        role = macro_role(row["name"]) if row["usage_context"] == "task-content" else row["usage_context"]
        return {**dict(row), "role": role}
    if item_type == "operator":
        operator_id = item_id.removeprefix("operator:")
        row = connection.execute(
            "SELECT o.operator_id,o.lemma,o.aliases_json,o.defined,COUNT(x.occurrence_id) AS occurrences "
            "FROM operators o LEFT JOIN operator_occurrences x ON x.operator_id=o.operator_id "
            "WHERE o.operator_id=? GROUP BY o.operator_id,o.lemma,o.aliases_json,o.defined",
            (operator_id,),
        ).fetchone()
        if not row:
            return None
        result = dict(row)
        result["aliases"] = parse_json(result.pop("aliases_json"), [])
        result["defined"] = bool(result["defined"])
        return result
    return None


def compact_details(details: dict[str, Any]) -> dict[str, Any]:
    fields = ('context', 'local_relpath', 'start_line', 'end_line', 'name', 'role', 'usage_context',
              'operator_detected', 'operator_declared', 'macro_roles', 'quiz_types', 'quiz_type')
    return {key: details[key] for key in fields if key in details}


def provenance(connection: sqlite3.Connection, item_type: str, item_id: str, *, document=None) -> dict[str, Any] | None:
    if document is None:
        document = document_for_item(connection, item_type, item_id)
    if not document:
        return None
    source = connection.execute("SELECT * FROM sources WHERE source_id=?", (document["source_id"],)).fetchone()
    if not source:
        return None
    return {
        "source_id": source["source_id"],
        "collection": source["collection"],
        "state": source["state"],
        "owner": source["owner"],
        "repo": source["repo"],
        "configured_ref": source["configured_ref"],
        "resolved_revision": document["revision_sha"],
        "path": document["path"],
        "raw_url": document["raw_url"],
        "web_url": document["web_url"],
    }


def macro_context(connection, hit):
    """Do not borrow the operator from an adjacent task on a weekly page."""
    row = connection.execute(
        "SELECT operator_detected_json,operator_declared_json,quiz_types_json FROM tasks "
        "WHERE document_id=? AND ? BETWEEN start_line AND end_line ORDER BY end_line-start_line LIMIT 1",
        (hit["document_id"], hit["start_line"]),
    ).fetchone()
    if not row:
        return hit
    return {**hit, **{name.removesuffix("_json"): parse_json(row[name], []) for name in row.keys()}}


def passes_structured_filters(details: dict[str, Any] | None, args: argparse.Namespace) -> bool:
    if not details:
        return False
    if args.usage_context and details.get("usage_context") not in args.usage_context:
        return False
    if args.operator:
        values = details.get("operator_declared", []) + details.get("operator_detected", [])
        if details.get("operator_id"):
            values.append(details["operator_id"])
        if args.operator.casefold() not in {str(value).casefold() for value in values}:
            return False
    if args.quiz_type:
        values = list(details.get("quiz_types", []))
        if (details.get("role") == "template_quiz"
                or "template_quiz" in details.get("macro_roles", {}).values()):
            values.append("template_quiz")
        if details.get("quiz_type"):
            values.append(details["quiz_type"])
        if args.quiz_type.casefold() not in {str(value).casefold() for value in values}:
            return False
    return True


def search_rows(connection: sqlite3.Connection, args: argparse.Namespace) -> list[sqlite3.Row]:
    macro = getattr(args, "macro", None)
    examples = getattr(args, "examples", None)
    types = args.type or (["macro"] if macro else ["task"] if examples else sorted(VALID_TYPES))
    for item_type in types:
        if item_type not in VALID_TYPES:
            raise ValueError(f"Unknown item type: {item_type}")
    fts_available = connection.execute(
        "SELECT value FROM meta WHERE key='fts_available'"
    ).fetchone()[0] == "1"
    query = fts_query(args.query or "")
    parameters: list[Any] = []
    where: list[str] = []
    if args.query and fts_available and not args.literal and query:
        table = "search_fts"
        where.append("search_fts MATCH ?")
        parameters.append(query)
        score = "bm25(search_fts) AS score"
        snippet = "snippet(search_fts,5,'[',']',' … ',32) AS snippet"
    else:
        table = "search_items"
        score = "0.0 AS score"
        snippet = "substr(body,1,1200) AS snippet"
        if args.query:
            where.append("(title LIKE ? OR body LIKE ? OR metadata LIKE ?)")
            like = f"%{args.query}%"
            parameters.extend([like, like, like])
    if macro:
        names = macro_aliases(macro)
        marks = ",".join("?" for _ in names)
        where.append(f"item_id IN (SELECT macro_id FROM macros WHERE name IN ({marks}))")
        parameters.extend(names)
    if examples:
        sources = {"single": "ghrepo:mint-the-gap/aufgabensammlung",
                   "weekly": "ghrepo:mint-the-gap/wochenaufgabe"}
        if examples in sources:
            where.append("source_id=?")
            parameters.append(sources[examples])
        else:
            where.append("source_id IN (?,?)")
            parameters.extend(sources.values())
    if types == ["task"] and (args.quiz_type or "").casefold() == "template_quiz":
        # Before v4 the stored task type could be "hint" even for a quiz macro.
        version = connection.execute("SELECT value FROM meta WHERE key='parser_version'").fetchone()
        if version and version[0] in {"4", "5"}:
            where.append("item_id IN (SELECT task_id FROM tasks WHERE task_type IN ('template_quiz','mixed'))")
    placeholders = ",".join("?" for _ in types)
    where.append(f"item_type IN ({placeholders})")
    parameters.extend(types)
    if args.source:
        where.append("source_id LIKE ?")
        parameters.append(f"%{args.source}%")
    if args.path:
        where.append("path LIKE ?")
        parameters.append(f"%{args.path}%")
    if (getattr(args, "compact", False) and examples and not args.query and types == ["task"]):
        # Skip the full-text mirror (all documents, quiz and macro bodies)
        # when only the task list and original locations are requested.
        table = """(
            SELECT t.task_id item_id, 'task' item_type, d.source_id, d.path,
                   COALESCE(NULLIF(t.heading,''),d.title) title, t.prompt body
            FROM tasks t JOIN documents d ON d.document_id=t.document_id
        )"""
    sql = (
        f"SELECT item_id,item_type,source_id,path,title,{snippet},{score} FROM {table} "
        f"WHERE {' AND '.join(where)} ORDER BY score,item_type,title LIMIT ?"
    )
    parameters.append(min(max(args.limit * 20, 100), 2000))
    return list(connection.execute(sql, parameters))


def example_context(document, line: int, mode: str) -> tuple[int, int, str] | None:
    """Return original page boundaries, not the parser's imperative-to-imperative slice."""
    if document is None:
        return None
    path = document["path"]
    if document["usage_context"] != "task-content" or document["document_kind"] != "liascript":
        return None
    if "contains_dynamic_random_generation" in document["parse_warnings_json"]:
        return None
    source = document["source_id"]
    single = source == "ghrepo:mint-the-gap/aufgabensammlung" and re.fullmatch(
        r"(?:[^/]+/)+Aufgabe_(?!9999)\d{4}\.md", path)
    weekly = source == "ghrepo:mint-the-gap/wochenaufgabe" and re.fullmatch(
        r"(\d+)/[^/]+/Lia\1_\d+\.md", path)
    if not (single or weekly) or (mode == "single" and not single) or (mode == "weekly" and not weekly):
        return None
    if re.search(r"(?i)(?:^|/)(?:test|dummy|fixture|repetitorium|demo|import|docs)", path):
        return None
    lines = document["text"].splitlines()
    pages = [(i, s) for i, s in enumerate(lines, 1) if re.match(r"^#{1,2}\s+", s)]
    if not pages or single and len(pages) != 1:
        return None
    stations = [(i, s) for i, s in pages if re.match(r"^##\s+Aufgabe\s+\d+\b", s)]

    def usable(start: int) -> bool:
        stop = next((i - 1 for i, _ in pages if i > start), len(lines))
        page = "\n".join(lines[start:stop])
        page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
        return bool(page.strip()) and not re.search(
            r"(?i)\b(?:aufgabenplatzhalter|platzhalter|TODO|TBD)\b|\{\{[^{}]+\}\}", lines[start - 1] + "\n" + page)

    if weekly and mode == "weekly":
        if not stations or not all(usable(i) for i, _ in stations):
            return None
        if not any(s.startswith("## ") and "Selbsteinschätzung" in s for _, s in pages):
            return None
        footer = next((i for i, s in pages if s.strip() == "# Abgabe"), None)
        if not footer:
            return None
        tail = re.sub(r"<!--.*?-->", "", "\n".join(lines[footer:]), flags=re.S)
        if not re.search(r"@Abgabe\b.*@Auswertung\b", tail, re.S):
            return None
    if not line:
        line = stations[0][0] if stations else pages[0][0]
    start, title = next(((i, s) for i, s in reversed(pages) if i <= line), (0, ""))
    if not start or not usable(start) or (weekly and (start, title) not in stations):
        return None
    end = next((i - 1 for i, _ in pages if i > line), len(lines))
    return start, end, title


def example_key(title: str, details: dict[str, Any]) -> str:
    """Collapse number variants of the same station and interaction."""
    title = re.sub(r"\d+|\b[ivx]+\b", "", title.casefold())
    title = re.sub(r"\W+", " ", title).strip()
    roles = details.get("macro_roles", {})
    quizzes = sorted({macro_aliases(name)[0] for name, role in roles.items() if role == "template_quiz"})
    return repr((title, quizzes, details.get("quiz_types", [])))


def command_search(args: argparse.Namespace) -> int:
    corpus = args.corpus.resolve()
    try:
        connection = open_index(corpus)
    except FileNotFoundError:
        print("Knowledge index is missing. Run sync_sources.py and build_index.py.", file=sys.stderr)
        return 3
    with connection:
        try:
            candidates = search_rows(connection, args)
        except (sqlite3.OperationalError, ValueError) as exc:
            print(f"Search error: {exc}", file=sys.stderr)
            return 1
        results: list[dict[str, Any]] = []
        seen_paths, seen_series = set(), set()
        documents = {}
        for row in candidates:
            path_key = (row["source_id"], row["path"])
            if args.examples and path_key in seen_paths:
                continue
            details = hydrate(connection, row["item_type"], row["item_id"])
            if details and row["item_type"] == "macro" and (args.operator or (
                    args.quiz_type and args.quiz_type.casefold() != "template_quiz")):
                details = macro_context(connection, details)
            if not passes_structured_filters(details, args):
                continue
            document = None
            if args.examples:
                if details.get("usage_context") != "task-content":
                    continue
                if path_key not in documents:
                    if len(documents) >= 16:
                        documents.pop(next(iter(documents)))
                    documents[path_key] = document_for_item(connection, row["item_type"], row["item_id"])
                document = documents[path_key]
                context = example_context(document, details.get("start_line", 0), args.examples)
                if not context:
                    continue
                start, end, title = context
                series = example_key(title, details)
                if series in seen_series:
                    continue
                seen_paths.add(path_key)
                seen_series.add(series)
                details["context"] = {"start_line": start, "end_line": end, "heading": title,
                                      "local_relpath": document["local_relpath"]}
            item = {
                "item_id": row["item_id"],
                "item_type": row["item_type"],
                "source_id": row["source_id"],
                "path": row["path"],
                "title": row["title"],
                "snippet": re.sub(r"\s+", " ", row["snippet"] or "").strip(),
                "details": compact_details(details) if args.compact else details,
                "provenance": provenance(connection, row["item_type"], row["item_id"], document=document),
            }
            if args.compact:
                item["snippet"] = item["snippet"][:160]
            results.append(item)
            if len(results) >= args.limit:
                break
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    if not results:
        print("No matches.")
        return 0
    used = 0
    for number, result in enumerate(results, 1):
        provenance_value = result["provenance"] or {}
        lines = ""
        details = result["details"] or {}
        if details.get("start_line"):
            lines = f":{details['start_line']}-{details.get('end_line', details['start_line'])}"
        if details.get("context"):
            context = details["context"]
            lines += f"  [Original {context['start_line']}–{context['end_line']}]"
        header = f"{number}. [{result['item_type']}] {result['title']}"
        location = f"   {result.get('source_id') or '-'}  {result.get('path') or '-'}{lines}"
        snippet = f"   {result['snippet']}"
        url = f"   {provenance_value.get('web_url') or ''}" if provenance_value else ""
        block = "\n".join(part for part in (header, location, snippet, url) if part)
        if used + len(block) > args.max_chars:
            print("... output truncated by --max-chars")
            break
        print(block)
        used += len(block)
    return 0


def command_show(args: argparse.Namespace) -> int:
    corpus = args.corpus.resolve()
    try:
        connection = open_index(corpus)
    except FileNotFoundError:
        print("Knowledge index is missing.", file=sys.stderr)
        return 3
    with connection:
        item_type = args.type
        if not item_type:
            row = connection.execute("SELECT item_type FROM search_items WHERE item_id=?", (args.item_id,)).fetchone()
            if not row:
                print("Item not found.", file=sys.stderr)
                return 1
            item_type = row[0]
        details = hydrate(connection, item_type, args.item_id)
        if not details:
            print("Item not found.", file=sys.stderr)
            return 1
        result = {
            "item_id": args.item_id,
            "item_type": item_type,
            "details": details,
            "provenance": provenance(connection, item_type, args.item_id),
        }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    subparsers = parser.add_subparsers(dest="command", required=True)

    status = subparsers.add_parser("status", help="Show corpus freshness and counts")
    status.add_argument("--json", action="store_true")
    status.set_defaults(func=command_status)

    search = subparsers.add_parser("search", help="Search documents, tasks, quizzes, macros, and operators")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--type", action="append", choices=sorted(VALID_TYPES))
    search.add_argument("--source")
    search.add_argument("--path")
    search.add_argument("--examples", choices=("single", "weekly", "task"),
                        help="Select distinct public authoring examples with original page bounds")
    search.add_argument("--macro", help="Find a public macro call including supported aliases (type macro)")
    search.add_argument("--operator")
    search.add_argument("--quiz-type")
    search.add_argument("--usage-context", action="append")
    search.add_argument("--literal", action="store_true")
    search.add_argument("--limit", type=int, default=8)
    search.add_argument("--max-chars", type=int, default=12000)
    search.add_argument("--compact", action="store_true", help="Shortlist with locations, roles and provenance")
    search.add_argument("--json", action="store_true")
    search.set_defaults(func=command_search)

    show = subparsers.add_parser("show", help="Show one indexed item with provenance")
    show.add_argument("item_id")
    show.add_argument("--type", choices=sorted(VALID_TYPES))
    show.set_defaults(func=command_show)
    args = parser.parse_args(argv)
    if getattr(args, "macro", None) and args.type not in (None, ["macro"]):
        parser.error("--macro requires --type macro or no explicit type")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if hasattr(args, "limit"):
        args.limit = min(max(args.limit, 1), 50)
        args.max_chars = min(max(args.max_chars, 1000), 100000)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
