#!/usr/bin/env python3
"""Small dependency-free regression tests for the LiaScript index parser."""

from __future__ import annotations

from pathlib import Path
import sys

import build_index as parser

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def test_header() -> None:
    text = """<!--
version: 0.0.1
import: https://example.test/one.md
import: https://example.test/two.md
link: https://example.test/
      style.css
tags: Trigonometrie, leicht, Angeben
comment: Kurze Beschreibung.
         Zweite eingerückte Zeile.
author: Ada; Grace
repository: https://example.test/course
icon: icon.svg
font: Noto Sans
dark: true
classroom: false
sharing: false
translateWithGoogle: false
-->
# Titel
"""
    header, end, warnings = parser.extract_header(text)
    assert end > 0 and not warnings
    assert header["imports"] == ["https://example.test/one.md", "https://example.test/two.md"]
    assert header["links"] == ["https://example.test/style.css"]
    assert header["tags"] == ["Trigonometrie", "leicht", "Angeben"]
    assert header["authors"] == ["Ada; Grace"]
    assert header["scalars"]["comment"] == "Kurze Beschreibung.\nZweite eingerückte Zeile."
    assert header["scalars"]["repository"] == "https://example.test/course"
    assert header["scalars"]["translatewithgoogle"] == "false"


def test_codex_frontmatter_is_not_a_liascript_header() -> None:
    text = """---
name: example-skill
description: Kein LiaScript-Dokumentkopf.
---
# Anweisung
"""
    header, end, warnings = parser.extract_header(text)
    assert header == {} and end == 0 and not warnings


def test_quizzes_and_operator_mismatch() -> None:
    definitions, aliases = parser.load_taxonomy(parser.DEFAULT_TAXONOMY)
    live = """# Aufgabe
**Fülle** die Lücken **aus**.
[[ 12 ]] und [[___]] und [[(rot)|blau]]
@canvas

## Auswahl
**Wähle** die richtige Antwort **aus**.
- [(X)] richtig
- [( )] falsch
- [[X]] Aussage A
- [[ ]] Aussage B
[->[(Antwort)|Beschriftung]]
"""
    document_id = "fixture"
    headings = parser.extract_headings(live)
    quizzes = parser.extract_quizzes(live, document_id, "task-content")
    macros = parser.extract_macros(live, document_id, "task-content", 0)
    declared = parser.declared_operators(["Angeben"], aliases)
    tasks, occurrences, warnings = parser.extract_tasks(
        live, document_id, headings, quizzes, macros, definitions, declared,
        ["Angeben"], "task-content",
    )
    types = {quiz["quiz_type"] for quiz in quizzes}
    assert {"text_input", "text_input_placeholder", "inline_selection", "single_choice", "multiple_choice", "drag_drop"}.issubset(types)
    assert len(tasks) == 2
    assert tasks[0]["operator_declared"] == ["angeben"]
    assert tasks[0]["operator_detected"] == ["auffuellen"]
    assert tasks[1]["operator_detected"] == ["auswaehlen"]
    assert any(warning.startswith("operator_mismatch") for warning in warnings)
    assert any(occurrence["operator_id"] == "auffuellen" for occurrence in occurrences)
    assert any(macro["name"] == "canvas" for macro in macros)


def test_header_zone_is_not_live() -> None:
    text = """<!--
@Demo
[[!]]
@end
-->
# Dokumentation
Kein Livequiz.
"""
    _, header_end, _ = parser.extract_header(text)
    body = "".join("\n" if char == "\n" else " " for char in text[:header_end]) + text[header_end:]
    assert not parser.extract_quizzes(body, "fixture", "task-content")
    macros = parser.extract_macros(text, "fixture", "task-content", header_end)
    assert macros and all(macro["usage_context"] == "definition" for macro in macros)


def test_hint_does_not_split_macro_quiz() -> None:
    definitions, _ = parser.load_taxonomy(parser.DEFAULT_TAXONOMY)
    text = r"""# Punkte
**Ziehe** den Punkt A an die vorgegebene Position.
@ErzeugePunkt(`B;A;1;2`,`<!-- -->`)
[[?]] Lies zuerst die Abszisse ab.
[[?]] @Explain
****************
**Zeichne** den Weg vom Ursprung nach rechts.
****************

**Lies** die Ordinate des festen Punktes ab.
@Punkt(`L;B;3;2;fix`)
[[ 2 ]]
[[?]] Gehe waagerecht zur Achse.
"""
    live = parser.mask_regex(text, parser.HTML_COMMENT_RE)
    quizzes = parser.extract_quizzes(live, "test", "task-content")
    macros = parser.extract_macros(text, "test", "task-content", 0)
    tasks, _, _ = parser.extract_tasks(
        live, "test", parser.extract_headings(live), quizzes, macros,
        definitions, [], [], "task-content",
    )
    assert len(tasks) == 2, [item["prompt"] for item in tasks]
    assert tasks[0]["task_type"] == "template_quiz"
    assert tasks[0]["quiz_types"] == ["hint"]
    assert tasks[0]["macros"] == ["ErzeugePunkt", "Explain"]
    assert tasks[1]["task_type"] == "text_input"
    assert tasks[1]["macros"] == ["Punkt"]
    assert len(quizzes) == 4  # Three hints, one authored answer, no expansion.


def test_only_the_fence_decorator_is_an_authored_call() -> None:
    text = """```text @LLMQuiz(coverage=1)
@ErzeugePunkt(`B;A;1;2`)
[[!]]
```

```text
@Reconstruction(`B;x;0.1`)
```
"""
    live = parser.FENCE_RE.sub(parser.mask_code_block, text)
    assert len(live) == len(text) and live.count("\n") == text.count("\n")
    assert [m["name"] for m in parser.extract_macros(live, "test", "task-content", 0)] == ["LLMQuiz"]
    assert parser.extract_quizzes(live, "test", "task-content") == []


def test_spreadsheet_quiz_fences_and_card_stacks() -> None:
    text = """# Lernformen
**Trage** die Folge in benachbarte Zellen ein.

```json @spreadsheet.quiz
{"sequence":[3,6,12],"note":"[[!]]"}
```

**Fülle** das Raster aus.

```json @spreadsheet.quiz.table(raster)
{"worksheets":[{"answers":{"B2":14}}]}
```

[[!]]
@spreadsheet.quiz.check(raster)

````markdown
```json @spreadsheet.quiz
{"sequence":[99]}
```

[[!]]
````

```` @BeginStapel(summen, Wiederholung)
@BeginKarte(zahl)

[[14]]

```text
[[999]]
```

@MitteKarte

[(X)] Eine richtige Antwort

@EndKarte

@EndStapel
````
"""
    live = parser.FENCE_RE.sub(parser.mask_code_block, text)
    assert len(live) == len(text) and live.count('\n') == text.count('\n')
    quizzes = parser.extract_quizzes(live, 'test', 'task-content')
    assert [quiz['quiz_type'] for quiz in quizzes] == ['generic_script', 'text_input', 'single_choice']
    macros = parser.extract_macros(live, 'test', 'task-content', 0)
    spreadsheet_calls = [macro['name'] for macro in macros if macro['name'].startswith('spreadsheet')]
    assert spreadsheet_calls == ['spreadsheet.quiz', 'spreadsheet.quiz.table', 'spreadsheet.quiz.check']
    assert [parser.macro_role(name) for name in spreadsheet_calls] == ['template_quiz', 'display', 'other']
    definitions, _ = parser.load_taxonomy(parser.DEFAULT_TAXONOMY)
    tasks, _, _ = parser.extract_tasks(
        live, 'test', parser.extract_headings(live), quizzes, macros,
        definitions, [], [], 'task-content',
    )
    assert tasks[0]['task_type'] == 'template_quiz', tasks
    assert tasks[1]['quiz_types'] == ['generic_script', 'single_choice', 'text_input'], tasks

def main() -> int:
    test_header()
    test_codex_frontmatter_is_not_a_liascript_header()
    test_quizzes_and_operator_mismatch()
    test_header_zone_is_not_live()
    test_hint_does_not_split_macro_quiz()
    test_only_the_fence_decorator_is_an_authored_call()
    test_spreadsheet_quiz_fences_and_card_stacks()
    print("Parser tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
