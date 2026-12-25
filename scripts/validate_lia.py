#!/usr/bin/env python3
'''Static quality gate for generated SchulLia/LiaScript authoring output.'''

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from urllib.parse import urlsplit
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

if __package__:
    from .authoring_plan import load_plan
    from .explain_catalog import assessment, key as topic_key, load_topics
    from .authoring_macros import COORDINATE, NOTE_RE, QUIZ_RE, STATIC_COORDINATE
else:
    from authoring_plan import load_plan
    from explain_catalog import assessment, key as topic_key, load_topics
    from authoring_macros import COORDINATE, NOTE_RE, QUIZ_RE, STATIC_COORDINATE


# The closing check represents the visible response of a table with
# backtick-quoted drops. It is not a standalone template quiz in the index.
RESETTER_RECON = {'ResetterRekonstruktion', 'ResetterReconstruction'}
QUIZ_RE = re.compile(QUIZ_RE.pattern + r'|@(?:KachelgruppenCheck|' + '|'.join(sorted(RESETTER_RECON)) + r')\(')


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    line: int
    message: str


@dataclass(frozen=True)
class AssessmentUnit:
    task_number: int | None
    label: str | None
    line: int
    text: str
    inherited_instruction: str = ''


@dataclass(frozen=True)
class FlexChild:
    start: int
    end: int
    section_start: int


HEADER_RE = re.compile(r'\A<!--\s*\n(?P<body>.*?)\n-->', re.DOTALL)
META_RE = re.compile(r'^\s*(?P<key>[\w-]+)\s*:\s*(?P<value>.*?)\s*$', re.MULTILINE)
HEADING_RE = re.compile(r'^(#{1,6})[ \t]+\S')
HEADING_WITHOUT_SPACE_RE = re.compile(r'^#{1,6}(?!#)\S')
CHAINED_HEADING_RE = re.compile(r'^#{1,6}[ \t]+\S.*?[ \t]+#{1,6}[ \t]+\S')
RESOURCE_RE = re.compile(r'^\s*(?P<key>import|script|link)\s*:', re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r'\{\{[^{}]+\}\}|\b(?:TODO|TBD|PLATZHALTER|Aufgabenplatzhalter)\b', re.IGNORECASE)
ALGEBRITE_RE = re.compile(r'@Algebrite\.(?P<macro>check(?:_expression|2|_margin)?|equals)\((?P<args>[^\n]*)\)')
UNIT_RE = re.compile(
    r'(?<![\w])(?:km/h|kmh|m/s\^?2|m/s²|m/s|cm\^?2|cm²|m\^?2|m²|mm|cm|km|kg|mg|g|ml|mL|l|L|h|min|s|°C|K|J|W|N|Pa|V|A|Ω|mol)(?![\w])'
)
QUANTITY_RE = re.compile(
    r'(?:\d+(?:[.,]\d+)?|\.\d+)\s*(?:km/h|kmh|m/s\^?2|m/s²|m/s|cm\^?2|cm²|m\^?2|m²|mm|cm|km|kg|mg|g|ml|mL|l|L|h|min|s|°C|K|J|W|N|Pa|V|A|Ω|mol)(?![\w])'
)
PROVIDER_MARKERS = {
    'abcjs': ('liatemplates/abcjs', '/abcjs/'),
    'board_mode': ('lia-board-mode',),
    'annotation': ('lia-annotation',),
    'avr8js': ('liatemplates/avr8js', '/avr8js/'),
    'dynflex': ('lia-dynflex',),
    'electro': ('lia-electro',),
    'freeze': ('liascript-template-freeze', 'lia-freeze-v2'),
    'globalquiz': ('lia-globalquiz',),
    'mathpath': ('lia-mathpath',),
    'navigation': ('lia-navigation',),
    'resetter': ('lia-resetter',),
    'algebrite': ('lia-algebrite', '/algebrite/'),
    'canvas_ocr': ('lia-canvas-ocr',),
    'jsxgraph': ('jsxgraph',),
    'coordinate': ('lia-coordinate',),
    'pentomino': ('lia-pentominos',),
    'llm': ('lia-llm',),
    'orthography': ('lia-orthography',),
    'kachel': ('lia-kachel',),
    'marker': ('lia-marker',),
    'mathe': ('lia-mathe',),
    'speech': ('speech-recognition-quiz',),
    'timer': ('lia-timer',),
    'loot': ('lia-loot',),
}
COLLECTION_PROVIDERS = (
    'board_mode', 'dynflex', 'timer', 'algebrite', 'canvas_ocr', 'jsxgraph', 'coordinate',
    'annotation', 'marker', 'orthography', 'mathe', 'kachel', 'llm', 'resetter', 'freeze', 'mathpath',
)
HEADER_METADATA_KEYS = {
    'attribute', 'author', 'classroom', 'comment', 'dark', 'date', 'edit',
    'email', 'font', 'formula', 'icon', 'import', 'language', 'link', 'logo',
    'mode', 'narrator', 'persistent', 'repository', 'script', 'sharing',
    'tags', 'translatewithgoogle', 'translation', 'version',
}
ROOT = Path(__file__).resolve().parents[1]
OPERATOR_TAXONOMY = json.loads(
    (ROOT / 'references' / 'operator-taxonomy.json').read_text(encoding='utf-8')
)
OPERATOR_PATTERNS = {
    item['id']: tuple(re.compile(pattern, re.IGNORECASE) for pattern in item['prompt_patterns'])
    for item in OPERATOR_TAXONOMY['operators']
}
RADIO_RE = re.compile(r'\[\(\s*[Xx ]\s*\)\]')
RESPONSE_RE = re.compile(r'\[\[(?!\s*\?\s*\]\])[^\n]*?\]\]|\[->\[|' + RADIO_RE.pattern)
MANUAL_EXPLAIN_RE = re.compile(r'@Explain\([ \t]*[^\s()\n][^()\n]*\)')
EXPLAIN_RE = re.compile(r'^[ \t]*\[\[\?\]\][ \t]+@Explain[ \t]*$', re.MULTILINE)
DETAILS_RE = re.compile(r'^[ \t]*@ADetails\(([^)\n]+)\)[ \t]*$', re.MULTILINE)
PART_LABEL_RE = re.compile(
    r'(?m)^[ \t]*(?P<em>\*\*|__)(?P<math>\$)?(?P<label>[A-Za-z]|\d+)\)'
    r'(?(math)(?:\\;\\;)?\$)(?P=em)(?=[ \t]|$)'
)
SOLUTION_BLOCK_RE = re.compile(
    r'(?ms)^\*{8,}[ \t]*\r?\n(?P<body>.*?)^\*{8,}[ \t]*$'
)
DYNAMIC_TASK_RE = re.compile(
    r'\bMath\.random\s*\(|\bcrypto\.getRandomValues\s*\(|\bLIASCRIPT\s*:',
    re.IGNORECASE,
)
SHARED_SCOPE_RE = re.compile(
    r'\b(?:jeweils|in jeder Teilaufgabe|(?:alle[nr]?|beide[n]?|folgende[n]?) '
    r'(?:Teilaufgaben|Aufgaben|Eingaben|Werte|Terme|Summen|Punkte|Funktionen|Graphen))\b',
    re.IGNORECASE,
)
PROCESS_OPERATORS = {'berechnen', 'ermitteln', 'bestimmen', 'loesen'}
REASONING_OPERATORS = {'begründen', 'erklaeren', 'zeigen'}
ANALYSIS_OPERATORS = {'vergleichen', 'interpretieren', 'untersuchen'}
JUDGMENT_OPERATORS = {'beurteilen', 'bewerten', 'entscheiden'}
VISUAL_OPERATORS = {'beschreiben', 'darstellen', 'skizzieren', 'zeichnen', 'konstruieren'}
OPEN_OPERATORS = {'formulieren', 'erstellen'}


def add(issues: list[Issue], severity: str, code: str, line: int, message: str) -> None:
    issues.append(Issue(severity, code, max(line, 1), message))


def line_of(text: str, offset: int) -> int:
    return text.count('\n', 0, max(offset, 0)) + 1


def normalize_line_endings(text: str, issues: list[Issue]) -> str:
    '''Normalize for parsing while retaining a diagnostic for mixed endings.'''
    endings = re.findall(r'\r\n|\r|\n', text)
    if len(set(endings)) > 1:
        first = endings[0]
        offset = 0
        for ending in endings:
            position = text.find(ending, offset)
            if ending != first:
                add(
                    issues,
                    'error',
                    'line-ending.mixed',
                    line_of(text, position),
                    'LF, CRLF und einzelne CR-Zeilenenden dürfen nicht gemischt werden.',
                )
                break
            offset = position + len(ending)
    return text.replace('\r\n', '\n').replace('\r', '\n')


def fence_marker(line: str) -> re.Match | None:
    # A multiline macro argument can end with three backticks and a parenthesis.
    return re.match(r'^\s*(?!```\s*\))(`{3,}|~{3,})(.*)$', line)


def fence_diagnostics(text: str, issues: list[Issue]) -> None:
    '''Check LiaScript's documented backtick-fence form and exact closure.'''
    active: tuple[str, int, int] | None = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = fence_marker(line)
        if not marker:
            continue
        run, tail = marker.groups()
        char = run[0]
        if active is None:
            if char == '~':
                add(
                    issues,
                    'error',
                    'fence.marker',
                    number,
                    'LiaScript-Codeblöcke verwenden Backticks; Tilden-Fences sind nicht belegt.',
                )
            active = (char, len(run), number)
            continue
        open_char, open_length, _ = active
        if tail.strip() or char != open_char:
            continue
        if len(run) < open_length:
            continue
        if len(run) != open_length:
            add(
                issues,
                'error',
                'fence.length',
                number,
                'Öffnende und schließende Code-Fence müssen dieselbe Markerzahl verwenden.',
            )
        active = None
    if active is not None:
        _, _, start_line = active
        add(
            issues,
            'error',
            'fence.unclosed',
            start_line,
            'Code-Fence ist nicht geschlossen.',
        )


def table_cells(line: str) -> list[str] | None:
    '''Return cells for a pipe table row without treating escaped pipes as cuts.'''
    if '|' not in line:
        return None
    cells = re.split(r'(?<!\\)\|', line.strip())
    if cells and not cells[0].strip():
        cells = cells[1:]
    if cells and not cells[-1].strip():
        cells = cells[:-1]
    return [cell.strip() for cell in cells]


def is_table_separator(cells: list[str] | None) -> bool:
    return bool(cells) and all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells)


def is_response_line(line: str) -> bool:
    return bool(RESPONSE_RE.search(line))


def is_quiz_start(line: str) -> bool:
    stripped = line.strip()
    return bool(is_response_line(line) or QUIZ_RE.match(stripped)
                or re.match(r'^`{3,}text\s+@LLMQuiz(?:\.question)?\(', stripped))


def is_quiz_tail(line: str) -> bool:
    stripped = line.strip()
    return bool(
        is_quiz_start(line)
        or re.fullmatch(r'\*{8,}', stripped)
        or stripped == '</div>'
        or stripped.startswith((
            '[[?]]', '@Algebrite.', '@KachelgruppenCheck', '@SpeechRecognition',
            '@ResetterRekonstruktion', '@ResetterReconstruction',
        ))
    )


def german_key(value: str) -> str:
    translated = value.translate(str.maketrans({
        'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss',
        'Ä': 'ae', 'Ö': 'oe', 'Ü': 'ue',
    }))
    normalized = unicodedata.normalize('NFKD', translated)
    return ''.join(char for char in normalized if not unicodedata.combining(char)).casefold()


OPERATOR_ID_BY_KEY: dict[str, str] = {}
for operator_item in OPERATOR_TAXONOMY['operators']:
    operator_id = operator_item['id']
    for operator_name in (operator_id, operator_item['lemma'], *operator_item['aliases']):
        OPERATOR_ID_BY_KEY[german_key(operator_name)] = operator_id


def instruction_text(text: str) -> str:
    text = NOTE_RE.sub(lambda match: match['body'], text)
    without_comments = re.sub(r'<!--.*?-->', ' ', text, flags=re.DOTALL)
    lines: list[str] = []
    for _, line in authored_lines(without_comments):
        stripped = line.strip()
        if not stripped:
            continue
        if HEADING_RE.match(line) or stripped.startswith(('@', '[[', '```')):
            continue
        if re.search(r'\[\[[^\n]*\]\]', line):
            line = line.split('[[', 1)[0]
        lines.append(line)
    visible = ' '.join(lines)
    visible = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', visible)
    visible = re.sub(r'[*_`]', '', visible)
    return re.sub(r'\s+', ' ', visible).strip()


def instruction_region(text: str) -> str:
    boundaries: list[int] = []
    text = assessment_source(text)
    quiz_match = RESPONSE_RE.search(text)
    if quiz_match:
        boundaries.append(quiz_match.start())
    macro = QUIZ_RE.search(text)
    if macro:
        boundaries.append(macro.start())
    return text[:min(boundaries)] if boundaries else text


def detected_operator_ids(text: str) -> set[str]:
    prompt = instruction_text(instruction_region(text))
    return {
        operator_id
        for operator_id, patterns in OPERATOR_PATTERNS.items()
        if any(pattern.search(prompt) for pattern in patterns)
    }


def declared_operator_ids(text: str) -> tuple[set[str], list[str]]:
    declared: set[str] = set()
    unknown: list[str] = []
    for value in re.findall(r'\boperator\s*=\s*([\wäöüÄÖÜß-]+)', text, re.IGNORECASE):
        operator_id = OPERATOR_ID_BY_KEY.get(german_key(value))
        if operator_id:
            declared.add(operator_id)
        else:
            unknown.append(value)
    for details in re.findall(r'^\s*@ADetails\(([^)]*)\)\s*$', text, re.MULTILINE):
        for value in re.split(r'[;,]', details):
            operator_id = OPERATOR_ID_BY_KEY.get(german_key(value.strip()))
            if operator_id:
                declared.add(operator_id)
    return declared, unknown


FLEX_TAG_RE = re.compile(r'<(/?)(section|div)\b([^>]*)>', re.IGNORECASE)
HTML_CLASS_RE = re.compile(r"""(?<![\w-])class\s*=\s*(["'])(.*?)\1""", re.IGNORECASE)


def flex_children(visible: str) -> list[FlexChild]:
    """Collect direct, closed flex-child divs of authored DynFlex sections."""
    stack: list[tuple[str, int, set[str]]] = []
    children: list[FlexChild] = []
    for tag in FLEX_TAG_RE.finditer(visible):
        closing, name, attributes = tag.groups()
        name = name.lower()
        if not closing:
            classes = HTML_CLASS_RE.search(attributes)
            stack.append((name, tag.start(), set(classes[2].split()) if classes else set()))
        elif stack and stack[-1][0] == name:
            _, start, classes = stack.pop()
            if (name == 'div' and 'flex-child' in classes and stack
                    and stack[-1][0] == 'section' and 'dynFlex' in stack[-1][2]):
                children.append(FlexChild(start, tag.end(), stack[-1][1]))
    return children


def response_kind(part: str) -> tuple[str, ...]:
    visible = assessment_source(part)
    macros = tuple(sorted({match.group() for match in QUIZ_RE.finditer(visible)}))
    if macros:
        return macros
    if response_forms(visible)[0]:
        return ('choice',)
    if re.search(r'\[\[\s*_+\s*\]\]', visible):
        return ('free-text',)
    return ('input',)


def labelled_part_starts(visible: str) -> list[tuple[int, str]]:
    notes = list(NOTE_RE.finditer(visible))
    starts = [(m.start(), m['label']) for m in PART_LABEL_RE.finditer(visible)
              if not any(n.start() <= m.start() < n.end() for n in notes)]
    for note in notes:
        label = PART_LABEL_RE.match(note['body'].lstrip())
        if label:
            starts.append((note.start(), label['label']))
    return sorted(starts)


def assessment_units(block: str, start_line: int, task_number: int | None) -> list[AssessmentUnit]:
    visible = assessment_source(block)
    labels = labelled_part_starts(visible)
    if not labels:
        return [AssessmentUnit(task_number, None, start_line, block)] if has_quiz(block) else []

    units: list[AssessmentUnit] = []
    prefix = block[:labels[0][0]]
    if has_quiz(prefix):
        units.append(AssessmentUnit(task_number, None, start_line, prefix))
    children = flex_children(visible)
    first_child = next((child for child in children if child.start < labels[0][0] < child.end), None)
    if first_child and not has_quiz(prefix):
        before_section = visible[:first_child.section_start].strip()
        prefix = re.split(r'\n[ \t]*\n', before_section)[-1]
    shared_ids = detected_operator_ids(prefix) if not has_quiz(prefix) else set()
    explicitly_scoped = SHARED_SCOPE_RE.search(instruction_text(assessment_source(prefix)))

    parts = []
    for (offset, label), (end, _) in zip(labels, labels[1:] + [(len(block), '')]):
        child = next((child for child in children if child.start < offset < child.end), None)
        part = block[offset:end]
        if has_quiz(part):
            parts.append((offset, label, part, child))

    def in_shared_section(child: FlexChild | None) -> bool:
        return bool(first_child and child and child.section_start == first_child.section_start)

    kinds = Counter(response_kind(part) for _, _, part, child in parts if in_shared_section(child))
    for offset, label, part, child in parts:
        inherited = ''
        if shared_ids and not detected_operator_ids(part):
            if in_shared_section(child):
                declared, _ = declared_operator_ids(part)
                kind = response_kind(part)
                question = '?' in instruction_text(instruction_region(part))
                if (kinds[kind] >= 2 and kinds[kind] * 2 > kinds.total()
                        and not question and (not declared or declared & shared_ids)):
                    inherited = prefix
            elif not first_child and not child and explicitly_scoped:
                inherited = prefix
        units.append(AssessmentUnit(
            task_number, label, start_line + block[:offset].count('\n'), part, inherited,
        ))
    return units


def assessable_units(text: str, profile: str, header_end: int) -> list[AssessmentUnit]:
    blocks = task_blocks(text)
    if blocks:
        return [
            unit
            for task_number, start_line, block in blocks
            for unit in assessment_units(block, start_line, task_number)
        ]
    if profile == 'weekly':
        return []
    body = text[header_end:] if header_end else text
    exempt = re.search(
        r'(?m)^#{1,6}\s+(?:Letzte Station:\s*Selbsteinschätzung|Abgabe)\s*$',
        body,
        re.IGNORECASE,
    )
    if exempt:
        body = body[:exempt.start()]
    if not has_quiz(body):
        return []
    pages = list(re.finditer(r'(?m)^#{1,2}[ \t]+', assessment_source(body)))
    offsets = [0] + [page.start() for page in pages if page.start()] + [len(body)]
    return [
        unit
        for start, end in zip(offsets, offsets[1:])
        for unit in assessment_units(body[start:end], line_of(text, header_end + start), None)
    ]


def manual_solutions(text: str) -> list[str]:
    return [match.group('body').strip() for match in SOLUTION_BLOCK_RE.finditer(authored_source(text))]


def known_template_solution(text: str) -> bool:
    for match in re.finditer(r'@BerechneOCR\(\s*`([^`]*)`', text):
        task = match.group(1).strip()
        # README, "Resolve": conservative subset of one-variable polynomials.
        expression = re.sub(r'\s+', '', task)
        if expression.count('=') == 1 and len(set(re.findall('[a-zA-Z]', expression))) == 1:
            number = r'\d+(?:[.,]\d+)?'
            term = rf'(?:(?:{number}\*?)?[a-zA-Z](?:\^2)?|{number})'
            side = rf'[+-]?{term}(?:[+-]{term})*'
            options = text[match.end():].split('\n', 1)[0]
            if (re.search(r'\baufgabe\s*=\s*gleichung\b', options, re.I)
                    and all(re.fullmatch(side, arg) for arg in expression.split('='))):
                return True
        if re.fullmatch(
            r'\d+(?:[.,]\d+)?\s*(?:\+|-|\*|:|/|\\cdot|\\times)\s*\d+(?:[.,]\d+)?',
            task,
        ):
            return True
    llm = re.search(
        r'```text\s+@LLMQuiz\((?P<options>[^\n]*)\)\s*\r?\n(?P<body>.*?)^```\s*$',
        text,
        re.MULTILINE | re.DOTALL,
    )
    if llm and re.search(r'\bsolution\s*=\s*(?:1|true)\b', llm.group('options'), re.IGNORECASE):
        body = llm.group('body')
        if '<!-- lia-llm:solution -->' in body:
            body = body.split('<!-- lia-llm:solution -->', 1)[1]
        body = re.sub(r'<!--.*?-->', ' ', body, flags=re.DOTALL).strip()
        if body:
            return True
    if re.search(
        r'@orthography(?:text)?\(\s*`[^`]*`\s*,\s*`[^`]*`\s*,\s*`[^`]+`\s*\)',
        text,
        re.DOTALL,
    ):
        return True
    return False


def response_forms(text: str) -> tuple[bool, bool]:
    fields = [
        value
        for value in re.findall(r'\[\[([^\n]*?)\]\]', text)
        if value.strip() not in {'?', '!'}
    ]
    has_choice = bool(RADIO_RE.search(text)) or any('|' in value or re.search(r'\(\s*[xX ]?\s*\)', value) for value in fields)
    has_open = any('|' not in value and not re.search(r'\(\s*[xX ]?\s*\)', value) for value in fields)
    has_open = has_open or bool(QUIZ_RE.search(text)) or '[[!]]' in text
    return has_choice, has_open


def solution_is_insufficient(operator_ids: set[str], solution: str) -> bool:
    plain = re.sub(r'<!--.*?-->', ' ', solution, flags=re.DOTALL)
    plain = re.sub(r'\\(?:mathrm|text)\{([^{}]+)\}', r'\1', plain)
    words = re.findall(r'[A-Za-zÄÖÜäöüß]+', plain)
    equation_steps = plain.count('=') >= 1 and bool(
        re.search(r'(?:\+|-|\*|/|:|\\cdot|\\times|\\Rightarrow)', plain)
    )
    reasoning_link = bool(re.search(
        r'\b(?:weil|da|denn|daher|deshalb|dadurch|somit|folglich|während|hingegen|anhand|wenn|also)\b',
        plain,
        re.IGNORECASE,
    ))
    if operator_ids & PROCESS_OPERATORS:
        return not equation_steps and len(words) < 8
    if operator_ids & REASONING_OPERATORS:
        return not equation_steps and (len(words) < 8 or not reasoning_link)
    if operator_ids & (ANALYSIS_OPERATORS | JUDGMENT_OPERATORS):
        return len(words) < 8
    if operator_ids & (VISUAL_OPERATORS | OPEN_OPERATORS):
        return len(words) < 4
    return not plain.strip()


def unit_name(unit: AssessmentUnit) -> str:
    if unit.task_number is None:
        return f'Bewertbare Aufgabe, Teil {unit.label})' if unit.label else 'Bewertbare Aufgabe'
    if unit.label is None:
        return f'Aufgabe {unit.task_number}'
    return f'Aufgabe {unit.task_number}, Teil {unit.label})'


def contains_quantity(value: str) -> bool:
    cleaned = re.sub(r'\\(?:mathrm|text)\{([^{}]+)\}', r'\1', value)
    cleaned = re.sub(r'\\[,;:! ]', '', cleaned)
    return bool(QUANTITY_RE.search(cleaned))


def authored_lines(text: str) -> list[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    fence: tuple[str, int] | None = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = fence_marker(line)
        if marker:
            run, tail = marker.groups()
            if fence is None:
                fence = (run[0], len(run))
            elif not tail.strip() and run[0] == fence[0] and len(run) >= fence[1]:
                fence = None
            continue
        if fence is None:
            result.append((number, line))
    return result


def mask_fenced_bodies(text: str) -> str:
    '''Blank code-fence bodies while preserving source lines and offsets.'''
    output: list[str] = []
    fence: tuple[str, int] | None = None
    for line in text.splitlines(keepends=True):
        content = line.rstrip('\r\n')
        ending = line[len(content):]
        marker = fence_marker(content)
        if fence is None:
            output.append(line)
            if marker:
                run = marker.group(1)
                fence = (run[0], len(run))
            continue
        if marker:
            run, tail = marker.groups()
            if not tail.strip() and run[0] == fence[0] and len(run) >= fence[1]:
                output.append(line)
                fence = None
                continue
        output.append((' ' * len(content)) + ending)
    return ''.join(output)


def header_like_comment_lines(text: str, after_line: int) -> list[int]:
    starts: list[int] = []
    active = False
    start_line = 0
    body: list[str] = []
    for number, line in authored_lines(text):
        if number <= after_line:
            continue
        remainder = line
        while remainder:
            if not active:
                opening = remainder.find('<!--')
                if opening < 0:
                    break
                active = True
                start_line = number
                body = []
                remainder = remainder[opening + 4:]
            closing = remainder.find('-->')
            if closing < 0:
                body.append(remainder)
                break
            body.append(remainder[:closing])
            keys = {match.group('key').casefold()
                    for match in META_RE.finditer('\n'.join(body))}
            if keys & HEADER_METADATA_KEYS:
                starts.append(start_line)
            active = False
            body = []
            remainder = remainder[closing + 3:]
    return starts


def parse_header(text: str) -> tuple[dict[str, list[str]], list[tuple[str, int]], int]:
    match = HEADER_RE.search(text)
    if not match:
        return {}, [], 0
    metadata: dict[str, list[str]] = {}
    imports: list[tuple[str, int]] = []
    body = match.group('body')
    body_start = match.start('body')
    for item in META_RE.finditer(body):
        key = item.group('key').lower()
        value = item.group('value').strip()
        metadata.setdefault(key, []).append(value)
        if key == 'import':
            imports.append((value, line_of(text, body_start + item.start())))
    return metadata, imports, match.end()


def split_macro_args(raw: str) -> list[str]:
    args: list[str] = []
    current: list[str] = []
    quote: str | None = None
    depth = 0
    for char in raw:
        if quote:
            current.append(char)
            if char == quote:
                quote = None
            continue
        if char in ('`', chr(39), chr(34)):
            quote = char
            current.append(char)
        elif char in '([{':
            depth += 1
            current.append(char)
        elif char in ')]}':
            depth = max(0, depth - 1)
            current.append(char)
        elif char == ',' and depth == 0:
            args.append(''.join(current).strip())
            current = []
        else:
            current.append(char)
    args.append(''.join(current).strip())
    return args


def matches_provider(url, markers):
    try:
        path = '/' + urlsplit(url).path.lower().strip('/') + '/'
    except ValueError:
        return False
    return any('/' + marker.strip('/') + '/' in path for marker in markers)


def provider_index(imports: list[tuple[str, int]], provider: str) -> int | None:
    markers = PROVIDER_MARKERS[provider]
    for index, (url, _) in enumerate(imports):
        if matches_provider(url, markers):
            return index
    return None


def visible_lines(text: str) -> list[tuple[int, str]]:
    return [(number, line) for number, line in authored_lines(text)
            if not RESOURCE_RE.match(line)]


def task_blocks(text: str) -> list[tuple[int, int, str]]:
    pattern = r'^##\s+Aufgabe\s+(\d+)(?:\s*:\s*\S.*)?\s*$'
    visible = assessment_source(text)
    matches = list(re.finditer(pattern, visible, re.MULTILINE | re.IGNORECASE))
    blocks: list[tuple[int, int, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        boundary = re.search(r'(?m)^#{1,2}[ \t]+', visible[match.end():end])
        if boundary:
            end = match.end() + boundary.start()
        blocks.append((int(match.group(1)), line_of(text, match.start()), text[match.start():end]))
    return blocks


def blank_source(match: re.Match) -> str:
    return re.sub(r'[^\n]', ' ', match.group())


def authored_source(block: str) -> str:
    '''Hide code and comments without moving line numbers or offsets.'''
    source = mask_fenced_bodies(block)
    source = re.sub(r'<!--.*?-->|<script\b[^>]*>.*?</script>', blank_source, source, flags=re.S | re.I)
    # Backtick arguments of notes contain visible instructions. Other inline
    # code is not an authored quiz or an operator.
    spans = re.compile(NOTE_RE.pattern + r'|(?<!`)`[^`\n]+`(?!`)', re.S)
    return spans.sub(lambda m: m.group() if m['body'] is not None else blank_source(m), source)


def assessment_source(block: str) -> str:
    return SOLUTION_BLOCK_RE.sub(blank_source, authored_source(block))


def has_quiz(block: str) -> bool:
    visible = assessment_source(block)
    return bool(QUIZ_RE.search(visible) or RESPONSE_RE.search(visible))


def shell_parts(text: str) -> tuple[str, str] | None:
    first = re.search(r'^##\s+Aufgabe\s+\d+(?:\s*:\s*\S.*)?\s*$', text, re.MULTILINE | re.IGNORECASE)
    footer = re.search(r'^#\s+Abgabe\s*$', text, re.MULTILINE | re.IGNORECASE)
    if not first or not footer or footer.start() <= first.start():
        return None
    return text[:first.start()], text[footer.start():]


def course_shell_parts(text: str) -> tuple[str, str] | None:
    header = HEADER_RE.match(text)
    if not header:
        return None
    headings = [
        line.rstrip()
        for _, line in authored_lines(text)
        if HEADING_RE.match(line)
    ]
    if not headings:
        return None
    return text[:header.end()], '\n'.join(headings)


def validate_solution_fences(text: str, issues: list[Issue]) -> None:
    active: tuple[int, int] | None = None
    for number, line in authored_lines(text):
        match = re.fullmatch(r'\s*(\*{8,})\s*', line)
        if not match:
            continue
        length = len(match.group(1))
        if active is None:
            active = (length, number)
            continue
        open_length, _ = active
        if length != open_length:
            add(
                issues,
                'error',
                'solution.fence-mismatch',
                number,
                'Öffnender und schließender Lösungszaun müssen gleich lang sein.',
            )
        active = None
    if active is not None:
        _, start_line = active
        add(
            issues,
            'error',
            'solution.fence-unclosed',
            start_line,
            'Lösungsbereich ist nicht geschlossen.',
        )


def validate_tables_and_media(text: str, issues: list[Issue]) -> None:
    authored = authored_lines(text)
    for number, line in authored:
        if re.search(r'!\[\s*\]\([^)]*\)', line):
            add(
                issues,
                'error',
                'media.alt-missing',
                number,
                'Bilder benötigen einen nichtleeren Alternativtext.',
            )

    index = 0
    while index < len(authored):
        number, line = authored[index]
        cells = table_cells(line)
        if cells is None:
            index += 1
            continue
        group: list[tuple[int, list[str]]] = [(number, cells)]
        next_index = index + 1
        while next_index < len(authored):
            next_number, next_line = authored[next_index]
            next_cells = table_cells(next_line)
            if next_number != group[-1][0] + 1 or next_cells is None:
                break
            group.append((next_number, next_cells))
            next_index += 1
        separators = [row for row in group if is_table_separator(row[1])]
        if separators:
            expected = len(separators[0][1])
            for row_number, row_cells in group:
                if len(row_cells) != expected:
                    add(
                        issues,
                        'error',
                        'table.column-count',
                        row_number,
                        f'Tabellenzeile hat {len(row_cells)} statt {expected} Spalten.',
                    )
        index = next_index


def validate_header_structure(text: str, issues: list[Issue]) -> None:
    header = HEADER_RE.search(text)
    if not header:
        return
    stack: list[tuple[str, int]] = []
    for offset, line in enumerate(header.group('body').splitlines(), 1):
        number = line_of(text, header.start('body')) + offset - 1
        stripped = line.strip()
        if stripped == '@end':
            if not stack:
                add(issues, 'error', 'macro.block-close', number, '@end besitzt keinen offenen globalen Makroblock.')
            else:
                stack.pop()
            continue
        match = re.fullmatch(r'@([A-Za-z_][\w.-]*)', stripped)
        if match:
            stack.append((match.group(1), number))
    for name, number in stack:
        add(
            issues,
            'error',
            'macro.block-unclosed',
            number,
            f'Globaler Makroblock @{name} ist nicht mit @end geschlossen.',
        )


def validate_loot_blocks(text: str, issues: list[Issue]) -> None:
    opening = {
        'lootif': 'lootif',
        'Erdhaufen': 'earth',
        'Pflanze': 'plant',
        'Blume': 'plant',
        'NebelStart': 'fog',
    }
    closing = {
        'Endelootif': 'lootif', 'EndeLootif': 'lootif',
        'endlootif': 'lootif', 'EndLootIf': 'lootif',
        'EndeErdhaufen': 'earth',
        'EndePflanze': 'plant', 'EndeBlume': 'plant',
        'NebelEnd': 'fog',
    }
    stack: list[tuple[str, str, int]] = []
    for number, line in authored_lines(text):
        stripped = line.strip()
        if HEADING_RE.match(line) and stack:
            for name, _, start_line in stack:
                add(
                    issues,
                    'error',
                    'template.balance.loot',
                    start_line,
                    f'@{name}-Bereich überschreitet eine LiaScript-Foliengrenze.',
                )
            stack.clear()
        open_match = re.fullmatch(r'@(lootif|Erdhaufen|Pflanze|Blume)(?:\([^\n]*\))?|@NebelStart', stripped)
        if open_match and '.inline' not in stripped:
            name = open_match.group(1) or 'NebelStart'
            stack.append((name, opening[name], number))
            continue
        close_match = re.fullmatch(r'@(Endelootif|EndeLootif|endlootif|EndLootIf|EndeErdhaufen|EndePflanze|EndeBlume|NebelEnd)', stripped)
        if not close_match:
            continue
        name = close_match.group(1)
        kind = closing[name]
        if not stack or stack[-1][1] != kind:
            add(
                issues,
                'error',
                'template.balance.loot',
                number,
                f'@{name} schließt keinen passenden obersten Loot-Bereich.',
            )
        else:
            stack.pop()
    for name, _, number in stack:
        add(
            issues,
            'error',
            'template.balance.loot',
            number,
            f'@{name}-Bereich ist nicht geschlossen.',
        )


def validate_template_positions(text: str, issues: list[Issue]) -> None:
    lines = text.splitlines()
    authored_numbers = {number for number, _ in authored_lines(text)}

    def previous_nonblank(index: int) -> tuple[int, str] | None:
        cursor = index - 1
        while cursor >= 0:
            if cursor + 1 not in authored_numbers:
                cursor -= 1
                continue
            if lines[cursor].strip():
                return cursor + 1, lines[cursor]
            cursor -= 1
        return None

    for index, line in enumerate(lines):
        number = index + 1
        if number not in authored_numbers:
            continue
        stripped = line.strip()
        previous = previous_nonblank(index)

        if re.search(r'(?:^|\s)@canvas\b', stripped):
            before = stripped.split('@canvas', 1)[0].strip()
            answer = before or (previous[1] if previous else '')
            if not is_response_line(answer) or not stripped.endswith('@canvas'):
                add(
                    issues,
                    'error',
                    'template.position.canvas',
                    number,
                    '@canvas gehört direkt hinter das Antwortfeld oder unmittelbar auf den folgenden Block.',
                )

        if stripped.startswith('@KachelgruppenCheck'):
            direct_previous = lines[index - 1] if index else ''
            if index == 0 or not table_cells(direct_previous):
                add(
                    issues,
                    'error',
                    'template.position.kachel-check',
                    number,
                    '@KachelgruppenCheck muss ohne Leerzeile direkt nach der Tabelle stehen.',
                )

        if stripped.startswith('@resetter'):
            if previous is None or not is_quiz_tail(previous[1]):
                add(
                    issues,
                    'error',
                    'template.position.resetter',
                    number,
                    '@resetter ist keinem unmittelbar vorausgehenden unterstützten Quizblock zugeordnet.',
                )

        if stripped.startswith('@Algebrite.'):
            direct_previous = lines[index - 1] if index else ''
            if not is_response_line(direct_previous):
                add(
                    issues,
                    'error',
                    'template.position.algebrite',
                    number,
                    'Algebrite-Validator muss direkt unter dem zugehörigen Antwortfeld stehen.',
                )

        if stripped.startswith('@SpeechRecognition') and stripped != '@SpeechRecognition.support':
            direct_previous = lines[index - 1].strip() if index else ''
            if direct_previous != '[[!]]':
                add(
                    issues,
                    'error',
                    'template.position.speech',
                    number,
                    'SpeechRecognition muss direkt auf das generische Quiz [[!]] folgen.',
                )

        if stripped == '<!-- horizontal-quiz -->':
            next_line = lines[index + 1] if index + 1 < len(lines) else ''
            if not re.match(r'^\s*(?:\[\(|\[\[)', next_line):
                add(
                    issues,
                    'error',
                    'template.position.horizontal-quiz',
                    number,
                    'horizontal-quiz muss ohne Leerzeile direkt vor der Auswahl stehen.',
                )

        if stripped.startswith('<!--') and re.search(r'data-(?:solution|hint)-timer', stripped):
            next_line = lines[index + 1] if index + 1 < len(lines) else ''
            if not is_response_line(next_line):
                add(
                    issues,
                    'error',
                    'template.position.timer',
                    number,
                    'Timerattribute müssen ohne Leerzeile direkt vor dem zugehörigen Quiz stehen.',
                )

        if '@LLMQuiz' in line and not re.match(r'^\s*`{3,}text\s+@LLMQuiz(?:\.question)?\(', line):
            add(
                issues,
                'error',
                'template.position.llm',
                number,
                '@LLMQuiz muss an der öffnenden text-Code-Fence stehen.',
            )

        orthography = re.fullmatch(r'@(orthography|orthographytext)\((.*)\)', stripped)
        if orthography:
            args = split_macro_args(orthography.group(2))
            if len(args) != 3 or any(not re.fullmatch(r'`[^`]*`', arg, re.DOTALL) for arg in args):
                add(
                    issues,
                    'error',
                    'template.arguments.orthography',
                    number,
                    'Orthographie-Makros benötigen genau drei Backtick-Argumente.',
                )

        lock = re.fullmatch(r'@Schloss\(\s*([^,;]+)[,;][^)]*\)', stripped)
        if lock:
            target = german_key(lock.group(1).strip())
            if target == 'portal':
                valid = previous is not None and previous[1].strip().startswith(('@Portal(', '@Einwegportal(', '@Einbahnportal(', '@Schloss('))
            elif target in {'check', 'resolve', 'hint', 'pentominoquiz'}:
                valid = previous is not None and (is_quiz_tail(previous[1]) or previous[1].strip().startswith('@Schloss('))
            else:
                valid = True
            if not valid:
                add(
                    issues,
                    'error',
                    'template.position.loot-lock',
                    number,
                    '@Schloss ist dem zugehörigen Quiz beziehungsweise Portal nicht unmittelbar zugeordnet.',
                )


GAP_RE = re.compile(r'(?m)^[ \t]*<!-- explain-gap: ([^<>\n]+?) -->[ \t]*$')
RESET_RE = re.compile(r'(?m)^[ \t]*@resetter[ \t]*$')


def audit_assessment(unit, block, topics, issues, *, allow_missing_gap_hint=False):
    """Check observable conditions. A subject reviewer must still verify relevance."""
    answer = RESPONSE_RE.search(block) or QUIZ_RE.search(block)
    details = list(DETAILS_RE.finditer(block))
    line = unit.line
    if not details:
        add(issues, 'error', 'task.adetails', line, f'{unit_name(unit)}: @ADetails fehlt.')
    automatic = EXPLAIN_RE.search(block, answer.end()) if answer else None
    tags = set()
    for detail in details:
        # The visible, offset-preserving mask hides backtick arguments.
        raw = unit.text[detail.start(1):detail.end(1)]
        scored, current = assessment(raw)
        tags.update(current)
        at = line + block[:detail.start()].count('\n')
        if not scored:
            add(issues, 'error', 'assessment.points', at, 'Nachvollziehbare nichtnegative BE fehlen.')
        if not current:
            add(issues, 'error', 'assessment.tags', at, 'Fachliche Bewertungstags fehlen.')
        if topics is not None and automatic and not (current & topics):
            add(issues, 'error', 'explain.topic', at, 'Kein Bewertungstag trifft ein verlinktes Thema in Explain.md.')
    if 'tutorial' in tags:
        target = instruction_region(unit.text)
        # A separate reading instruction is not the assessed target.
        target = re.sub(r'\b(?:Lies|Öffne|Beachte|Nutze)\b[^.!?\n]*\b(?:Tutorial|Bedienhinweis)\b[^.!?\n]*[.!?]',
                        '', target, flags=re.I)
        if not re.search(r'\b(?:LiaScript|Kursbedienung|Bedienhinweis|Tutorial)\b', target, re.I):
            add(issues, 'error', 'explain.generic-topic', line, 'Tutorial setzt eine bewertete Bedienhandlung voraus.')
        elif (topics is not None and tags & topics == {'tutorial'}
              and tags - {'tutorial', 'kursbedienung', 'liascript', 'navigation', 'kursnavigation',
                          'inhaltsverzeichnis', 'bedienung', 'einstellungen', 'vollbild', 'schriftgroße'}):
            add(issues, 'warning', 'explain.tutorial-conflict', line,
                'Tutorial ist der einzige Treffer neben anderen Tags. Bedienziel und Fachbewertung getrennt prüfen.')
        elif topics is not None:
            add(issues, 'review', 'explain.tutorial-review', line,
                'Ist Kursbedienung selbst Prüfgegenstand? Ein Bedienhinweis oder eine Zusatzfrage genügt nicht.')
    gaps = list(GAP_RE.finditer(mask_fenced_bodies(unit.text)))
    justified = (topics is not None and '@Explain' not in block and len(details) == len(gaps) == 1
                 and gaps[0].start() > details[0].end() and topic_key(gaps[0][1]) in tags
                 and not (tags & topics) and answer and answer.end() < details[0].start())
    if justified:
        hints = re.findall(r'(?m)^[ \t]*\[\[\?\]\][ \t]+(.+)$', block[answer.end():details[0].start()])
        if (hints or not allow_missing_gap_hint) and not any(re.search(r'\w', hint) and not re.fullmatch(
                r'(?:Tipp|Hinweis|Hilfe|Sieh genau hin|Versuche es erneut|Denk nach|Lies die Aufgabe noch einmal)[.!? ]*', hint.strip(), re.I)
                   for hint in hints):
            add(issues, 'error', 'explain.gap-hint', line, 'Bei einer Kataloglücke ist ein konkreter Fachhinweis Pflicht.')
        hint_review = ' und Hilfeschritt' if hints or not allow_missing_gap_hint else ''
        add(issues, 'review', 'explain.gap', line,
            f'{gaps[0][1]}: Kataloglücke, BE, Tags, vollständige Lösung{hint_review} belegen.')
    else:
        if not automatic:
            add(issues, 'error', 'task.explain', line, f'{unit_name(unit)}: der adaptive Hinweis [[?]] @Explain fehlt.')
        if gaps:
            add(issues, 'error', 'explain.gap-invalid', line, 'Lücke nicht eindeutig, Thema vorhanden oder Katalog ungeprüft.')
    if topics is None or not answer:
        return
    solution = SOLUTION_BLOCK_RE.search(authored_source(unit.text))
    resets = list(RESET_RE.finditer(block))
    ends = [m.start() for m in (solution, *resets, *details) if m]
    if details and has_quiz(block[details[-1].end():]):
        add(issues, 'error', 'assessment.chain', line, 'Weitere Eingabe nach dem letzten Bewertungsblock ohne eigene Zuordnung.')
    if automatic and ends and automatic.start() > min(ends):
        add(issues, 'error', 'quiz.order', line, 'Hinweis gehört vor Lösung, Reset und Bewertung.')
    if len(resets) > 1 and len(details) == 1 and not has_quiz(block[resets[0].end():resets[-1].start()]):
        add(issues, 'error', 'reset.duplicate', line, 'Mehrere Resets ohne weiteres Quiz.')
    if resets and (resets[0].start() < answer.start() or (details and resets[-1].start() > details[-1].start())):
        add(issues, 'error', 'reset.order', line, 'Reset gehört zum vorangehenden Quiz vor @ADetails.')
    if not resets and RESPONSE_RE.search(block) and not QUIZ_RE.search(block):
        add(issues, 'review', 'reset.review', line, 'Einzelreset für diesen Übungstyp sinnvoll und unterstützt?')


CALL = re.compile(r'(?m)^[ \t]*@(\w+)\([ \t]*`([^`\n]*)`')
IDENTIFIER = re.compile(r'[\w.-]+')
RECON = RESETTER_RECON | {'Reconstruction', 'Rekonstruktion', 'ReconstructionWithOptions', 'RekonstruktionMitOptionen'}


def audit_boards(text, complete, issues):
    """Only reason about literal calls and stable IDs within one page."""
    source = mask_fenced_bodies(text)
    visible = assessment_source(text)
    boundaries = [0, *(m.start() for m in re.finditer(r'(?m)^#{1,2}[ \t]+', visible)), len(text)]
    for start, end in zip(boundaries, boundaries[1:]):
        calls, declared, resets = [], set(), set()
        for match in CALL.finditer(source, start, end):
            if not visible[match.start():match.start(1)].strip():
                continue
            name, spec = match.groups()
            line = line_of(text, match.start())
            parts = [arg.strip() for arg in spec.split(';')]
            if name in {'CoordinateSystem', 'Koordinatensystem', 'AxisLabel', 'AchsenBeschriftung'}:
                ident = re.search(r'(?:^|;)\s*id\s*=\s*([^;]+)', spec)
                if not ident:
                    continue
                board = ident[1].strip()
            elif name == 'Schar' and len(parts) >= 4:
                board = parts[3]
            elif name in RECON or name in {'DGS', 'Vollbildnotiz', 'FullscreenNote', 'CreatePoint',
                                          'ErzeugePunkt', 'CoordinateQuiz', 'KoordQuiz', 'GeometryQuiz',
                                          'GeometrieQuiz', 'Point', 'Punkt'}:
                board = parts[0]
            else:
                continue
            if not IDENTIFIER.fullmatch(board):
                continue
            if name in {'CoordinateSystem', 'Koordinatensystem'}:
                if board in declared:
                    add(issues, 'error', 'coordinate.duplicate-id', line, f'Board {board} mehrfach auf derselben Seite definiert.')
                declared.add(board)
            calls.append((name, board, line, parts, match))
        for name, board, line, parts, match in calls:
            if complete and board not in declared:
                add(issues, 'error' if declared else 'review', 'coordinate.unknown-id', line,
                    f'Board {board} auf dieser Seite nicht explizit definiert.')
            drawing = name in RECON or name in {'KoordQuiz','GeometrieQuiz','GeometryQuiz','CoordinateQuiz'}
            if name in {'CreatePoint', 'ErzeugePunkt'} and (
                    len(parts) < 4 or not all(parts[:4]) or not re.match(r'\s*,\s*`\s*<!--', source[match.end():end])):
                add(issues, 'error', 'coordinate.point', line, 'Punkt benötigt Board, Name, beide Zielwerte und Quizkommentar.')
            if drawing and not any(b == board and n in {'Vollbildnotiz', 'FullscreenNote'}
                                   and (note := NOTE_RE.match(source, m.start(1) - 1)) and note['body'].strip()
                                   for n, b, _, _, m in calls):
                add(issues, 'review', 'coordinate.fullscreen', line, f'Bleibt der Auftrag für {board} im Vollbild sichtbar?')
            if name in RECON:
                if not any(n in {'DGS', 'Schar'} and b == board for n,b,*_ in calls):
                    add(issues, 'review', 'coordinate.interaction', line,
                        'Welche Zeichenwerkzeuge oder Funktionen können Lernende hier bedienen?')
                if (len(parts) < 3 or not parts[1] or not parts[2]
                        or re.fullmatch(r'-\d+(?:[.,]\d+)?', parts[2])):
                    add(issues, 'error', 'coordinate.target', line, 'Zielterm und Toleranz der Rekonstruktion prüfen.')
                for n,b,_,_,m in calls:
                    if b == board and n == 'DGS':
                        tools = re.search(r'\btools\s*=\s*\[([^\]]*)\]', m[2])
                        if tools and not {'910','920','930'}.issubset(re.findall(r'\d+', tools[1])):
                            add(issues, 'review', 'coordinate.tools', line, 'Freihand, Radierer und Regression oder belegte Schar prüfen.')
            if drawing or name in {'CreatePoint', 'ErzeugePunkt'}:
                following = visible[match.end():end]
                reset = RESET_RE.search(following)
                owns_reset = reset is not None and not has_quiz(following[:reset.start()])
                if name in RESETTER_RECON and not owns_reset:
                    add(issues, 'error', 'reset.required', line,
                        'Der Resetter-Rekonstruktionsaufruf benötigt einen eigenen @resetter.')
                if owns_reset and name in RECON - RESETTER_RECON:
                    add(issues, 'error', 'reset.reconstruction', line,
                        'Einzelreset der Rekonstruktion ist nur für @ResetterRekonstruktion oder '
                        '@ResetterReconstruction belegt. Bei Coordinate-Varianten den Einzelreset weglassen.')
                if owns_reset:
                    if board in resets:
                        add(issues, 'error', 'reset.board', line, f'Mehrere zurücksetzbare Quizze teilen Board {board}.')
                    resets.add(board)


CHOICE_RE = re.compile(r'\[\[\s*[Xx ]\s*\]\]|' + RADIO_RE.pattern)


def validate_planned_responses(text: str, parts: list[dict]) -> list[Issue]:
    """Match the planned response to its actual task block, outside solutions and code."""
    issues: list[Issue] = []
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    visible = assessment_source(normalized)
    lines = visible.splitlines()
    raw_lines = mask_fenced_bodies(normalized).splitlines()
    for part in parts:
        span = part.get('lines')
        if (not isinstance(span, list) or len(span) != 2 or
                not all(type(line) is int for line in span) or not 1 <= span[0] <= span[1] <= len(lines)):
            add(issues, 'error', 'plan.lines', 1, 'Jeden geplanten Teil mit gültigem Zeilenbereich im Entwurf verbinden.')
            continue
        start, end = span
        block = '\n'.join(lines[start - 1:end])
        raw = '\n'.join(raw_lines[start - 1:end])
        response = part['response']
        choice = bool(CHOICE_RE.search(block)) or response_forms(block)[0]
        if response == 'choice':
            if not choice:
                add(issues, 'error', 'plan.choice', start, 'Die geplante Auswahl fehlt im Teil.')
            continue
        if choice:
            add(issues, 'error', 'plan.choice', start, 'Eine Auswahl ersetzt hier die geplante Antwortform.')
        if part.get('manual_review') or response == 'other':
            add(issues, 'review', 'plan.response', start, f'Konkrete Antwort und Prüfweg für diese Lernhandlung abgleichen: {part["action"]}')
            continue
        if response == 'reasoning':
            if (not re.search(r'(?m)^\s*`{3,}text\s+@LLMQuiz(?:\.question)?\(', block)
                    or not re.search(r'(?m)^\s*\[\[(?![?!])[^\]\n]+\]\]', block)):
                add(issues, 'error', 'plan.reasoning', start, 'Die freie Begründung benötigt das geplante LLMQuiz.')
        elif response == 'ocr-work':
            if not re.search(r'@BerechneOCR\(', block):
                add(issues, 'error', 'plan.ocr', start, 'Der geplante handschriftliche Rechenweg benötigt @BerechneOCR.')
        elif response == 'drawing':
            calls = [(match[1], match[2]) for match in CALL.finditer(raw)
                     if block[match.start():match.start(1)].strip()]
            drawings = {spec.split(';', 1)[0].strip() for name, spec in calls if name in RECON}
            pens = set()
            for name, spec in calls:
                if name == 'DGS':
                    tools = re.search(r'\btools\s*=\s*\[([^\]]*)\]', spec)
                    if not tools or not tools[1].strip() or '910' in re.findall(r'\d+', tools[1]):
                        pens.add(spec.split(';', 1)[0].strip())
            if not drawings & pens:
                add(issues, 'error', 'plan.drawing', start,
                    'Die geplante Zeichnung benötigt Freihandwerkzeug und Rekonstruktionsprüfung am selben Board.')
    return issues


def protected_language(text):
    """Only plain prose lines may change. Preserve all quiz, macro and markup lines."""
    _, _, end = parse_header(text)
    return [line if not re.fullmatch(r'[\w ,.!?„“»«–-]+', line) or not line.strip() else '<prose>'
            for line in text[end:].splitlines()]


def validate_collection_imports(imports: list[tuple[str, int]], issues: list[Issue]) -> None:
    template = (ROOT / 'assets/schullia-collection-template.md').read_text('utf8')
    expected_imports = parse_header(template)[1]
    positions = []
    for provider, (expected, _) in zip(COLLECTION_PROVIDERS, expected_imports, strict=True):
        index = provider_index(imports, provider)
        if index is None:
            add(issues, 'error', 'import.collection', 1, f'Sammlungskopf benötigt {provider}.')
            continue
        url, number = imports[index]
        positions.append(index)
        actual = urlsplit(url)
        path = actual.path.lower().split('/')
        owner_repo = urlsplit(expected).path.lower().split('/')[1:3]
        if (actual.scheme != 'https' or actual.hostname != 'raw.githubusercontent.com'
                or path[1:3] != owner_repo or len(path) < 5 or path[-1] != 'readme.md'):
            add(issues, 'error', 'import.collection-source', number,
                f'Sammlungskopf erwartet die öffentliche README von {"/".join(owner_repo)}.')
            if provider == 'coordinate' and path[-1] == 'readme.static.md':
                add(issues, 'error', 'import.collection', number,
                    'Der Sammlungskopf benötigt die interaktive Coordinate-README.')
    if positions != sorted(positions) or provider_index(imports, 'board_mode') not in (0, None):
        add(issues, 'error', 'import.order', 1, 'Die 16 Standardimporte müssen in Vorlagenreihenfolge stehen, Board-Mode zuerst.')



def audit_lia11(text: str, header_end: int, issues: list[Issue]) -> None:
    blocks = task_blocks(text)
    if not blocks:
        add(issues, 'error', 'weekly.series-tasks', 1, 'Die Reihe lia11 benötigt nummerierte Aufgabenfolien.')
        return
    intro = '\n'.join(authored_source(text).splitlines()[line_of(text, header_end):blocks[0][1] - 1])
    requirements = (
        (r'(?mi)^>[^\n]*Hier findest du die Wochenaufgaben', 'Begrüßung'),
        (r'(?mi)^>[^\n]*(?:abgegeben|einfrieren)[^\n]*LernSax', 'LernSax-Abgabehinweis'),
        (r'@Explain\([ \t]*Tutorial[ \t]*\)', 'Tutorial im Overlay'),
        (r'(?mi)^.*(?:swipe|wische)[^\n]*(?:Pfeil|weiter)', 'Navigationsanweisung'),
    )
    for pattern, description in requirements:
        if not re.search(pattern, intro):
            add(issues, 'error', 'weekly.series-intro', 1, f'Startfolie lia11: {description} fehlt.')
    for _, start_line, block in blocks:
        visible = assessment_source(block)
        labels = labelled_part_starts(visible)
        if len(labels) < 2:
            continue
        children = flex_children(visible)
        matched: set[FlexChild] = set()
        for offset, label in labels:
            line = start_line + block[:offset].count('\n')
            child = next((child for child in children if child.start < offset < child.end), None)
            if child is None or child in matched:
                add(issues, 'error', 'weekly.series-flex', line,
                    f'Teil {label}) braucht einen eigenen flex-child im DynFlex-Abschnitt.')
                continue
            matched.add(child)
            part = block[offset:child.end]
            if not (has_quiz(part) and detected_operator_ids(part)
                    and DETAILS_RE.search(assessment_source(part))
                    and (manual_solutions(part) or known_template_solution(part))):
                add(issues, 'error', 'weekly.series-part', line,
                    f'Teil {label}) braucht Arbeitsauftrag, Quiz, Lösung und Bewertung im eigenen flex-child.')


def validate(text: str, profile: str, reference_text: str | None = None, *, collection: bool = False,
             topics: set[str] | None = None, language_only: bool = False,
             weekly_series: str | None = None) -> list[Issue]:
    issues: list[Issue] = []
    text = normalize_line_endings(text, issues)
    fence_diagnostics(text, issues)
    metadata, imports, header_end = parse_header(text)
    complete_course = profile in {'course', 'weekly'}
    header_last_line = line_of(text, header_end) if header_end else 0
    authored = authored_lines(text)
    live_text = mask_fenced_bodies(text)
    body_authored = [(number, line) for number, line in authored
                     if number > header_last_line]
    validate_solution_fences(text, issues)
    validate_tables_and_media(text, issues)
    validate_header_structure(text, issues)
    validate_loot_blocks(text, issues)
    validate_template_positions(text, issues)

    if complete_course and re.match(r'\A---[ \t]*(?:\r?\n|$)', text):
        add(issues, 'error', 'header.yaml-frontmatter', 1, 'YAML-Frontmatter ersetzt keinen LiaScript-Hauptheader.')
    if complete_course and not header_end:
        add(issues, 'error', 'header.missing', 1, 'Der LiaScript-Hauptheader muss am Dateianfang stehen.')
    if complete_course and header_end:
        for field in ('author', 'version', 'language', 'comment', 'tags'):
            values = metadata.get(field, [])
            if not values or not any(value.strip() for value in values):
                add(issues, 'error', 'header.field', 1, f'Headerfeld {field}: fehlt oder ist leer.')
            if len(values) > 1:
                add(issues, 'error', 'header.duplicate', 1, f'Headerfeld {field}: ist mehrfach vorhanden.')
            if any(PLACEHOLDER_RE.search(value) for value in values):
                add(issues, 'error', 'header.placeholder', 1, f'Headerfeld {field}: enthält einen Platzhalter.')
        after_header = text[header_end:]
        if not re.match(r'\n\n#\s+\S', after_header):
            add(issues, 'error', 'spacing.header-title', line_of(text, header_end), 'Zwischen Hauptheader und H1 muss genau eine Leerzeile stehen.')

    extra_headers = header_like_comment_lines(text, header_last_line)
    if complete_course:
        for number in extra_headers:
            add(issues, 'error', 'header.multiple', number, 'Es ist nur ein LiaScript-Hauptheader am Dateianfang erlaubt.')
    elif profile == 'task':
        for number in extra_headers:
            add(issues, 'error', 'task.header', number, 'Ein Aufgabenausschnitt darf keinen eigenen LiaScript-Hauptkopf enthalten.')

    for number, line in body_authored:
        match = RESOURCE_RE.match(line)
        if not match:
            continue
        key = match.group('key').lower()
        if profile == 'task':
            add(issues, 'error', 'task.resource', number, f'Ein Aufgabenausschnitt darf keine {key}:-Ressource deklarieren.')
        elif complete_course:
            add(issues, 'error', 'header.resource-outside', number, f'{key}:-Ressourcen gehören in den LiaScript-Hauptheader.')

    for number, line in enumerate(text.splitlines(), 1):
        if line.rstrip() != line:
            add(issues, 'error', 'spacing.trailing', number, 'Zeile enthält nachgestellte Leerzeichen.')
        if PLACEHOLDER_RE.search(line):
            add(issues, 'error', 'placeholder', number, 'Nicht ausgefüllter Platzhalter.')
    previous_blank = 0
    for number, line in authored:
        if number <= header_last_line:
            continue
        if not line.strip():
            if previous_blank == number - 1:
                add(
                    issues,
                    'error',
                    'spacing.block-count',
                    number,
                    'Zwischen eigenständigen Blöcken ist genau eine Leerzeile zulässig.',
                )
            previous_blank = number
        else:
            previous_blank = 0
    lines = text.splitlines()
    for number, line in authored:
        if HEADING_WITHOUT_SPACE_RE.match(line):
            add(issues, 'error', 'heading.marker-spacing', number, 'Nach den Überschriftenzeichen muss ein Leerzeichen stehen.')
        if not HEADING_RE.match(line):
            continue
        masked = re.sub(r'`[^`]*`', '', line)
        if CHAINED_HEADING_RE.match(masked):
            add(issues, 'error', 'heading.chained', number, 'Eine Zeile darf nur eine Überschriftenebene eröffnen.')
        index = number - 1
        before_ok = index == 0 or (not lines[index - 1].strip() and (index < 2 or lines[index - 2].strip()))
        after_ok = index + 1 < len(lines) and not lines[index + 1].strip() and (index + 2 >= len(lines) or lines[index + 2].strip())
        if not before_ok:
            add(issues, 'error', 'spacing.before-heading', number, 'Vor einer Überschrift muss genau eine Leerzeile stehen.')
        if not after_ok:
            add(issues, 'error', 'spacing.after-heading', number, 'Nach einer Überschrift muss genau eine Leerzeile stehen.')

    static_coordinate = any(
        'lia-coordinate' in url.lower() and url.lower().endswith('/readme.static.md') for url, _ in imports
    )
    lia11 = profile == 'weekly' and weekly_series == 'lia11'
    if weekly_series is not None and not lia11:
        add(issues, 'error', 'weekly.series-profile', 1, 'Die Wochenaufgabenreihe lia11 benötigt das Profil weekly.')
    if collection and (profile != 'course' or reference_text is not None):
        add(issues, 'error', 'collection.profile', 1, 'Sammlungskopf nur für neue Einzelaufgaben im Profil course.')
    if collection and provider_index(imports, 'loot') is not None:
        add(issues, 'error', 'import.collection-loot', 1, 'Kein Loot im Basiskurs der Sammlung.')
    if collection or lia11:
        validate_collection_imports(imports, issues)
    if lia11:
        if provider_index(imports, 'navigation') is None:
            add(issues, 'error', 'import.weekly-series', 1, 'Die Reihe lia11 benötigt den direkten Import von lia-navigation.')
        audit_lia11(text, header_end, issues)

    urls = [url for url, _ in imports]
    for url in sorted(set(urls)):
        if urls.count(url) > 1:
            line = next(number for candidate, number in imports if candidate == url)
            add(issues, 'error', 'import.duplicate', line, f'Import ist doppelt vorhanden: {url}')
    for provider, markers in PROVIDER_MARKERS.items():
        matches = [(url, number) for url, number in imports if matches_provider(url, markers)]
        if len(matches) > 1:
            add(issues, 'error', 'import.provider-duplicate', matches[1][1], f'Template {provider} ist über mehrere direkte Imports eingebunden.')

    required: dict[str, tuple[str, ...]] = {
        'abcjs': ('@ABCJS.',),
        'avr8js': ('@AVR8js.',),
        'mathpath': ('@Explain', '@Lernpfad', '@tooltip('),
        'freeze': ('@ADetails', '@Abgabe', '@Auswertung', '@Exam'),
        'globalquiz': ('@global(', '@globalforced('),
        'resetter': ('@resetter', '@ResetterRekonstruktion(', '@ResetterReconstruction(', '@Resetter.version'),
        'algebrite': ('@Algebrite.',),
        'canvas_ocr': ('@BerechneOCR', '@canvas'),
        'jsxgraph': ('@JSX.',),
        'coordinate': ('@ResetterRekonstruktion(', '@ResetterReconstruction(') + tuple('@' + name + '(' for name in sorted(COORDINATE)),
        'electro': ('@Electro',),
        'pentomino': ('@Pentomino',),
        'llm': ('@LLM',),
        'orthography': ('@orthography', '@diktat', '@linenumbers'),
        'kachel': ('@Kachel',),
        'marker': ('@TextmarkerQuiz', '@markred(', '@markblue(', '@markgreen(', '@markyellow(', '@markpink(', '@markorange(', '@mark('),
        'mathe': ('@Strichliste', '@circleQuiz', '@rectQuiz', '@liaQuiz'),
        'speech': ('@SpeechRecognition',),
        'timer': ('data-solution-timer', 'data-hint-timer'),
        'loot': (
            '@Highscore', '@Ressourcen', '@achievements', '@lootif',
            '@Schatztruhe', '@Schluessel', '@Puzzleteil', '@Portal', '@Schloss',
            '@Taschenlampe', '@Shop', '@Atlaskarte', '@Perk', '@Axt', '@Nebel',
            '@NebelStart', '@NebelEnd', '@Kiste', '@Geschenk', '@Katze', '@Futter',
            '@Reservefolie',
        ),
    }
    active_calls = authored_source(text[header_end:])
    if complete_course and re.search(
        r'''(?i)<(?:section|div)\b[^>]*\bclass\s*=\s*["'][^"']*\b(?:dynFlex|flex-child)\b''',
        active_calls,
    ) and provider_index(imports, 'dynflex') is None:
        add(issues, 'error', 'import.missing', 1, 'Direkter Import für lia-DynFlex fehlt.')
    if complete_course and provider_index(imports, 'board_mode') is None:
        add(issues, 'error', 'import.complete-core', 1, 'Vollständige Kurse benötigen einen direkten lia-board-mode-Import.')
    if complete_course:
        for provider, macros in required.items():
            source = live_text if provider == 'timer' else active_calls
            if any(macro in source for macro in macros) and provider_index(imports, provider) is None:
                add(issues, 'error', 'import.missing', 1, f'Direkter Import für {provider} fehlt.')
        if '@Explain' in MANUAL_EXPLAIN_RE.sub('', active_calls) and provider_index(imports, 'freeze') is None:
            add(issues, 'error', 'import.explain-freeze', 1, '@Explain benötigt den direkten Freeze-Import für @ADetails.')
    if profile == 'weekly':
        for provider in ('freeze', 'mathpath'):
            if provider_index(imports, provider) is None:
                add(issues, 'error', 'import.weekly-core', 1, f'Wochenaufgabe benötigt den Standardimport {provider}.')

    canvas_used = any(macro in active_calls for macro in required['canvas_ocr'])
    coordinate_used = any(macro in active_calls for macro in required['coordinate'])
    pentomino_used = any(macro in active_calls for macro in required['pentomino'])
    electro_used = any(macro in active_calls for macro in required['electro'])
    if complete_course:
        dependency_rules = []
        if canvas_used:
            dependency_rules.append(('algebrite', 'lia-canvas-ocr benötigt Algebrite als direkten vorherigen Import.'))
        if static_coordinate:
            boards = re.findall(r'@(?:CoordinateSystem|Koordinatensystem)\(\s*`([^`]+)`', live_text)
            if (any('@' + name + '(' in active_calls for name in COORDINATE - STATIC_COORDINATE)
                    or any(not re.search(r'\b(?:static|statisch)\s*=\s*1\b', spec)
                           or re.search(r'\bmode\s*=\s*3d\b', spec, re.I) for spec in boards)):
                add(issues, 'error', 'import.coordinate-static', 1,
                    'README.static.md erlaubt nur statische 2D-Boards mit static=1 oder statisch=1.')
        elif coordinate_used:
            dependency_rules.append(('jsxgraph', 'lia-coordinate benötigt JSXGraph als direkten vorherigen Import.'))
        if pentomino_used:
            dependency_rules.extend((
                ('jsxgraph', 'lia-pentominos benötigt JSXGraph als direkten Import.'),
                ('coordinate', 'lia-pentominos benötigt lia-coordinate als direkten Import.'),
            ))
        if electro_used:
            dependency_rules.extend((
                ('jsxgraph', 'lia-electro benötigt JSXGraph als direkten Import.'),
                ('coordinate', 'lia-electro benötigt lia-coordinate als direkten Import.'),
            ))
        for provider, message in dependency_rules:
            if provider_index(imports, provider) is None:
                add(issues, 'error', 'import.dependency', 1, message)

        order_rules = (
            ('freeze', 'mathpath'),
            ('algebrite', 'canvas_ocr'),
            ('jsxgraph', 'coordinate'),
            ('coordinate', 'pentomino'),
            ('jsxgraph', 'electro'),
            ('coordinate', 'electro'),
        )
        for before, after in order_rules:
            before_index = provider_index(imports, before)
            after_index = provider_index(imports, after)
            if before_index is not None and after_index is not None and before_index > after_index:
                add(issues, 'error', 'import.order', imports[after_index][1], f'Import {before} muss vor {after} stehen.')

    visible_lines_for_hints = assessment_source(text).splitlines()
    for index, line in enumerate(lines):
        number = index + 1
        stripped = line.strip()
        if stripped.startswith('<!--') and 'data-' in stripped and '-->' in stripped:
            cursor = index + 1
            while cursor < len(lines) and not lines[cursor].strip():
                cursor += 1
            if cursor > index + 1 and cursor < len(lines) and is_quiz_start(lines[cursor]):
                add(
                    issues,
                    'error',
                    'spacing.quiz-comment',
                    index + 2,
                    'Zwischen Quizkommentar und zugehörigem Quiz darf keine Leerzeile stehen.',
                )
        if line.strip().startswith('[[?]]') and index > 0 and not lines[index - 1].strip():
            add(issues, 'error', 'spacing.quiz-hint', number, 'Zwischen Quizblock und Hinweis darf keine Leerzeile stehen.')
        hint_line = visible_lines_for_hints[index]
        if '@Explain' in MANUAL_EXPLAIN_RE.sub('', hint_line) and not EXPLAIN_RE.fullmatch(hint_line):
            add(issues, 'error', 'hint.explain-syntax', number, 'Automatisches @Explain muss als eigener Hinweis [[?]] @Explain stehen.')
        if line.strip().startswith('@resetter'):
            before_blank = index > 0 and not lines[index - 1].strip() and (index < 2 or lines[index - 2].strip())
            after_blank = index + 1 < len(lines) and not lines[index + 1].strip() and (index + 2 >= len(lines) or lines[index + 2].strip())
            if not before_blank or not after_blank:
                add(issues, 'error', 'spacing.resetter', number, '@resetter braucht davor und danach genau eine Leerzeile.')
        if line.strip().startswith('@ADetails'):
            before_blank = index > 0 and not lines[index - 1].strip() and (index < 2 or lines[index - 2].strip())
            if not before_blank:
                add(issues, 'error', 'spacing.adetails', number, 'Vor @ADetails muss genau eine Leerzeile stehen.')
        if line.strip().startswith('@Algebrite.') and index > 0 and not lines[index - 1].strip():
            add(issues, 'error', 'spacing.validator', number, 'Zwischen Antwortfeld und Algebrite-Prüfung darf keine Leerzeile stehen.')

    for match in ALGEBRITE_RE.finditer(live_text):
        number = line_of(text, match.start())
        macro = match.group('macro')
        args = split_macro_args(match.group('args'))
        expected = args[0] if args else ''
        complex_term = any(char in expected for char in '();')
        if complex_term and not (expected.startswith('`') and expected.endswith('`')):
            add(issues, 'error', 'algebrite.backticks', number, 'Terme mit Klammern oder Semikolon müssen im ersten Algebrite-Argument in Backticks stehen.')
        has_units = contains_quantity(expected)
        options = ','.join(args[1:]).replace(' ', '').lower()
        if has_units and macro in {'check', 'check_expression'} and 'units=1' not in options:
            add(issues, 'error', 'algebrite.units-disabled', number, f'@Algebrite.{macro} prüft Einheiten nur mit units=1.')
        if has_units and macro in {'check2', 'check_margin'} and 'units=0' in options:
            add(issues, 'error', 'algebrite.units-disabled', number, f'@Algebrite.{macro} darf bei einer Einheitenerwartung nicht units=0 setzen.')

    outside_unit = re.compile(r'\[\[[^\]\n]*\]\]\s*(' + UNIT_RE.pattern + r')')
    for match in outside_unit.finditer(live_text):
        add(issues, 'error', 'units.outside-answer', line_of(text, match.start()), 'Die Einheit steht außerhalb des Antwortfelds und wird deshalb nicht mitgeprüft.')

    if topics is not None:
        audit_boards(text, complete_course, issues)
        for manual in MANUAL_EXPLAIN_RE.finditer(active_calls):
            raw = text[header_end + manual.start():header_end + manual.end()]
            if topic_key(raw[len('@Explain('):-1].strip(' `')) not in topics:
                add(issues, 'error', 'explain.manual', line_of(text, header_end + manual.start()),
                    'Manuelles Explain-Thema ist nicht verlinkt.')
        if collection:
            for label in PART_LABEL_RE.finditer(assessment_source(text)):
                if not re.fullmatch(r'\s*\*\*\$[a-z]\)\\;\\;\$\*\*', label.group()):
                    add(issues, 'review', 'style.label', line_of(text, label.start()),
                        r'Abweichung vom bevorzugten **$a)\;\;$** mit Original oder Auftrag abgleichen.')
        if re.search(r'<script\b|<canvas\b|<iframe\b', live_text, re.I):
            add(issues, 'review', 'template.custom', 1, 'Eigenlösung mit vorhandenen Template-Kombinationen abgleichen.')
    units = assessable_units(text, profile, header_end)
    preserved = (language_only and profile == 'course' and reference_text is not None
                 and protected_language(text) == protected_language(reference_text)
                 and len(units) == 1 and units[0].task_number is None
                 and not DETAILS_RE.search(assessment_source(text)))
    if language_only and not preserved:
        add(issues, 'error', 'shell.interaction', 1,
            'Reine Sprachkorrektur nur bei unveränderter einzelner unbewerteter Bestandsinteraktion.')
    header_operators: set[str] = set()
    if len(units) == 1:
        for tag_value in metadata.get('tags', []):
            for tag in tag_value.split(','):
                operator_id = OPERATOR_ID_BY_KEY.get(german_key(tag.strip()))
                if operator_id:
                    header_operators.add(operator_id)
    for unit in units:
        name = unit_name(unit)
        operator_ids = detected_operator_ids(unit.inherited_instruction or unit.text)
        if not operator_ids:
            add(
                issues,
                'error',
                'operator.missing',
                unit.line,
                f'{name}: sichtbarer Arbeitsauftrag mit Imperativoperator fehlt.',
            )

        declared, unknown_declared = declared_operator_ids(unit.text)
        declared |= header_operators
        if unknown_declared:
            add(
                issues,
                'error',
                'operator.mismatch',
                unit.line,
                f'{name}: unbekannte oder nicht normalisierbare Operatorangabe {unknown_declared[0]!r}.',
            )
        elif declared and operator_ids and declared.isdisjoint(operator_ids):
            add(
                issues,
                'error',
                'operator.mismatch',
                unit.line,
                f'{name}: sichtbarer Operator und Operatorangabe widersprechen sich.',
            )

        has_choice, has_open = response_forms(assessment_source(unit.text))
        choice_only = has_choice and not has_open
        if choice_only and operator_ids & (
            {'berechnen', 'ermitteln', 'loesen'}
            | REASONING_OPERATORS
            | {'skizzieren', 'zeichnen', 'konstruieren'}
        ):
            add(
                issues,
                'error',
                'operator.mismatch',
                unit.line,
                f'{name}: der Operator verlangt eine eigenständige Leistung, das Quiz bietet aber nur eine Auswahl.',
            )

        solutions = manual_solutions(unit.text)
        template_solution = known_template_solution(unit.text)
        if DYNAMIC_TASK_RE.search(unit.text):
            add(
                issues,
                'warning',
                'solution.dynamic-review',
                unit.line,
                f'{name}: dynamische Laufzeitwerte und Lösung müssen manuell aus derselben Datenquelle geprüft werden.',
            )
            continue
        if template_solution and solutions:
            add(
                issues,
                'warning',
                'solution.redundant',
                unit.line,
                f'{name}: belegte Template-Lösung und manueller Lösungsblock sind möglicherweise redundant.',
            )
        if (preserved and not solutions and not template_solution and choice_only
                and re.search(r'\[\[\s*\([^]\n]+\)\s*\|[^]\n]+\]\]', assessment_source(unit.text))):
            add(issues, 'review', 'shell.inherited', unit.line,
                'Vorhandene native Auswahl ohne Lösungsblock unverändert. Nur Sprachänderung beauftragt?')
        elif not solutions and not template_solution:
            add(
                issues,
                'error',
                'solution.missing',
                unit.line,
                f'{name}: Musterlösung oder belegte gleichwertige Template-Lösung fehlt.',
            )
        elif solutions:
            combined_solution = '\n'.join(solutions)
            if solution_is_insufficient(operator_ids, combined_solution):
                add(
                    issues,
                    'error',
                    'solution.insufficient',
                    unit.line,
                    f'{name}: die Lösung ist für den sichtbaren Operator statisch erkennbar zu knapp.',
                )

    visible_units = [(unit, assessment_source(unit.text)) for unit in units]
    scored = {unit.task_number for unit, block in visible_units if DETAILS_RE.search(block)}
    for unit, block in visible_units:
        start_line = unit.line
        name = unit_name(unit)
        # Native, unscored standalone interactions and protected legacy courses
        # can lack scoring metadata. Numbered or scored parts cannot borrow it.
        if profile == 'task' or unit.task_number is not None or collection or unit.task_number in scored:
            audit_assessment(unit, block, topics, issues, allow_missing_gap_hint=lia11)
        unit_required = bool(re.search(
            r'\b(?:mit|inklusive|einschließlich)\s+(?:der\s+)?Einheit\b|\bgib[^.\n]{0,80}\bEinheit\b',
            block,
            re.IGNORECASE,
        ))
        if unit_required and has_quiz(block) and '@BerechneOCR' not in block:
            answer_fields = re.findall(r'\[\[([^\]\n]*)\]\]', block)
            if not any(contains_quantity(field) for field in answer_fields):
                add(issues, 'error', 'units.answer-missing', start_line, f'{name}: verlangte Einheit fehlt im Antwortfeld.')
            algebrite_calls = list(ALGEBRITE_RE.finditer(unit.text))
            if algebrite_calls:
                expected_values = [split_macro_args(call.group('args'))[0] for call in algebrite_calls]
                if not any(contains_quantity(value) for value in expected_values):
                    add(issues, 'error', 'units.validator-missing', start_line, f'{name}: verlangte Einheit fehlt im Validator-Sollwert.')
            solutions = manual_solutions(unit.text)
            if solutions and not any(contains_quantity(solution) for solution in solutions):
                add(issues, 'error', 'units.solution-missing', start_line, f'{name}: verlangte Einheit fehlt in der Musterrechnung.')

    terminology = (
        (r'\bStundenkilometer\b', 'km/h statt „Stundenkilometer“ verwenden.'),
        (r'\bkmh\b', 'Die Einheit wird km/h geschrieben.'),
        (r'\b[xy]-Achse\b', 'Waagerechte und senkrechte kartesische Achse als Abszissenachse bzw. Ordinatenachse bezeichnen.'),
        (r'\bFormel\s+umstellen\b', 'Präzisieren: eine Gleichung nach einer Variablen umstellen.'),
        (r'\bEnergie(?:verbrauch|erzeugung|verlust)\b', 'Energie wird umgesetzt, übertragen oder entwertet; Leistung wird erzeugt bzw. verbraucht.'),
        (r'\bGewicht\b(?!skraft)', 'Bei der physikalischen Kraft ist „Gewichtskraft“ der präzise Begriff.'),
    )
    for number, line in visible_lines(text):
        for pattern, message in terminology:
            if re.search(pattern, line, re.IGNORECASE):
                add(issues, 'warning', 'terminology', number, message)

    if profile == 'weekly':
        if not re.search(r'^#\s+Wochenaufgabe\s+.+\s+Klasse\s+.+\s+[–-]\s+.+$', text, re.MULTILINE):
            add(issues, 'error', 'weekly.title', 1, 'H1 muss dem Muster „Wochenaufgabe … Klasse … – Fach“ folgen.')
        if not any(value.lower() == 'presentation' for value in metadata.get('mode', [])):
            add(issues, 'error', 'weekly.mode', 1, 'Wochenaufgaben verwenden mode: Presentation.')
        if not any('wochenaufgabe' in value.lower() for value in metadata.get('tags', [])):
            add(issues, 'error', 'weekly.tags', 1, 'Im Header-Tagfeld fehlt Wochenaufgabe.')
        blocks = task_blocks(text)
        numbers = [number for number, _, _ in blocks]
        if not numbers:
            add(issues, 'error', 'weekly.tasks', 1, 'Es fehlen H2-Aufgabenblöcke „## Aufgabe N“.')
        elif numbers != list(range(1, len(numbers) + 1)):
            add(issues, 'error', 'weekly.sequence', blocks[0][1], 'Aufgabennummern müssen bei 1 beginnen und lückenlos fortlaufen.')
        self_assessment = re.search(r'^##\s+Letzte Station:\s*Selbsteinschätzung\s*$', text, re.MULTILINE)
        submission = re.search(r'^#\s+Abgabe\s*$', text, re.MULTILINE)
        abgabe = re.search(r'^@Abgabe\s*$', text, re.MULTILINE)
        auswertung = re.search(r'^@Auswertung\(F12;Tab;Time\)\s*$', text, re.MULTILINE)
        if not self_assessment:
            add(issues, 'error', 'weekly.self-assessment', 1, 'Abschnitt „Letzte Station: Selbsteinschätzung“ fehlt.')
        if not submission or not abgabe or not auswertung:
            add(issues, 'error', 'weekly.footer', 1, 'Footer muss # Abgabe, @Abgabe und @Auswertung(F12;Tab;Time) enthalten.')
        elif not (submission.start() < abgabe.start() < auswertung.start()):
            add(issues, 'error', 'weekly.footer-order', line_of(text, submission.start()), 'Abgabe-Footer steht nicht in der verbindlichen Reihenfolge.')
        if self_assessment and submission and self_assessment.start() > submission.start():
            add(issues, 'error', 'weekly.footer-order', line_of(text, submission.start()), 'Die Selbsteinschätzung muss vor dem Abgabe-Footer stehen.')
        if auswertung and text[auswertung.end():].strip():
            add(issues, 'error', 'weekly.footer-tail', line_of(text, auswertung.end()), 'Nach @Auswertung darf kein weiterer Inhalt folgen.')

    if profile == 'task':
        if header_end:
            add(issues, 'error', 'task.header', 1, 'Ein Aufgabenausschnitt darf keinen eigenen LiaScript-Hauptkopf enthalten.')
        if not task_blocks(text):
            add(issues, 'error', 'task.structure', 1, 'Aufgabenausschnitt benötigt mindestens eine Überschrift „## Aufgabe N: Titel“.')

    if reference_text is not None:
        extractor = shell_parts if profile == 'weekly' else (
            course_shell_parts if profile == 'course' else None
        )
        actual_shell = extractor(text) if extractor else None
        reference_shell = extractor(reference_text) if extractor else None
        if actual_shell is None or reference_shell is None:
            add(issues, 'error', 'shell.unavailable', 1, 'Kursrahmen konnte für den Referenzvergleich nicht bestimmt werden.')
        else:
            actual_prefix, actual_suffix = actual_shell
            reference_prefix, reference_suffix = reference_shell
            if actual_prefix.replace('\r\n', '\n') != reference_prefix.replace('\r\n', '\n'):
                add(issues, 'error', 'shell.header-changed', 1, 'Hauptkopf oder Einleitung weicht von der Referenz ab.')
            if actual_suffix.replace('\r\n', '\n') != reference_suffix.replace('\r\n', '\n'):
                if profile == 'weekly':
                    footer_line = line_of(text, text.find(actual_suffix))
                    add(issues, 'error', 'shell.footer-changed', footer_line, 'Selbsteinschätzung oder Footer weicht von der Referenz ab.')
                else:
                    add(issues, 'error', 'shell.structure-changed', 1, 'Überschriftenstruktur weicht von der Referenz ab.')

    return sorted(issues, key=lambda issue: (issue.line, issue.severity, issue.code))


def main() -> int:
    parser = argparse.ArgumentParser(description='Prüft erzeugte SchulLia-/LiaScript-Inhalte.')
    parser.add_argument('path', type=Path, nargs='?', help='Zu prüfende Markdown-Datei')
    parser.add_argument('--profile', choices=('course', 'weekly', 'task'))
    parser.add_argument('--authoring-plan', type=Path, help='Quellen und geplante Lernhandlungen vor oder nach dem Entwurf prüfen')
    parser.add_argument('--reference-shell', type=Path, help='Referenz für einen zu bewahrenden Kursrahmen')
    parser.add_argument('--collection', action='store_true', help='Standardkopf der Aufgabensammlung im Profil course prüfen')
    parser.add_argument('--language-only', action='store_true', help='Nur Prosa einer unbewerteten Referenzauswahl ändern')
    parser.add_argument('--weekly-series', choices=('lia11',),
                        help='Wochenaufgabenreihe im Profil weekly samt projektspezifischer Explain-Regel prüfen')
    parser.add_argument('--strict', action='store_true', help='Warnungen ebenfalls als Fehlschlag behandeln')
    parser.add_argument('--json', action='store_true', help='Maschinenlesbare Ausgabe')
    args = parser.parse_args()

    if args.path and not args.profile:
        parser.error('--profile ist für eine Markdown-Datei erforderlich.')
    if args.weekly_series and (not args.path or args.profile != 'weekly'):
        parser.error('--weekly-series benötigt eine Markdown-Datei im Profil weekly.')
    if not args.path and not args.authoring_plan:
        parser.error('Markdown-Datei oder --authoring-plan erforderlich.')
    parts = None
    if args.authoring_plan:
        try:
            parts = load_plan(args.authoring_plan)
        except (ValueError, OSError, sqlite3.Error) as exc:
            parser.error(str(exc))
    if not args.path:
        print(f'Autorenplan: {len(parts)} geplante Teile mit geprüften Quellen')
        return 0

    text = args.path.read_bytes().decode('utf-8-sig')
    reference_text = None
    if args.reference_shell:
        reference_text = args.reference_shell.read_bytes().decode('utf-8-sig')
    topics = None
    if re.search(r'@(?:Explain|ADetails)\b|explain-gap:', authored_source(text)) or args.collection or args.profile != 'course':
        try:
            topics, _ = load_topics()
        except ValueError as exc:
            parser.error(str(exc))
    issues = validate(text, args.profile, reference_text, collection=args.collection,
                      topics=topics, language_only=args.language_only, weekly_series=args.weekly_series)

    if parts is not None:
        issues.extend(validate_planned_responses(text, parts))
        issues.sort(key=lambda issue: (issue.line, issue.severity, issue.code))

    if args.json:
        print(json.dumps([asdict(issue) for issue in issues], ensure_ascii=False, indent=2))
    elif issues:
        for issue in issues:
            print(f'{args.path}:{issue.line}: {issue.severity.upper()} {issue.code}: {issue.message}')
        errors = sum(issue.severity == 'error' for issue in issues)
        warnings = sum(issue.severity == 'warning' for issue in issues)
        reviews = sum(issue.severity == 'review' for issue in issues)
        print(f'{errors} Fehler, {warnings} Warnungen, {reviews} manuelle Prüfungen')
    else:
        print(f'{args.path}: OK ({args.profile})')

    failed = any(issue.severity == 'error' or (args.strict and issue.severity == 'warning') for issue in issues)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
